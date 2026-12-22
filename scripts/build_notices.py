"""Build the CampusDesk AI document collection (Palmgrove University, fictional).

Reads   data/sources/*.md        one Markdown file per document (written by hand)
        data/documents/*.csv     the two tables (written by hand)
Writes  data/documents/*.pdf     policy, circulars, guides and notices
        data/documents/*.html    the FAQ web page
        data/manifest.csv        one row per document (ID, ref, date, version, amendments, permission ...)
        data/passage_index.csv   one row per passage (stable passage ID + text) - used to write test answers

Source format:
    front matter between '---' lines (doc_id, ref, doc_type, title, date, version, amends, ...)
    '# Part title'        a heading that groups passages (not a passage itself)
    '## <id> <heading>'   starts a passage; its stable ID is <doc_id>-<id>, e.g. POL-3.1, CIR1-2, FAQ-Q4
    inside a passage: plain paragraphs, '- ' bullets, and '| a | b |' table rows (first row = header)

Run from the CampusDesk-AI folder:   python scripts/build_notices.py      (needs: pip install fpdf2)
"""
import csv
import datetime as dt
import html
import re
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
OUT = ROOT / "data" / "documents"
MANIFEST = ROOT / "data" / "manifest.csv"
PASSAGES = ROOT / "data" / "passage_index.csv"

UNIVERSITY = "PALMGROVE UNIVERSITY"
OFFICE = "Office of the Bursar  -  Student Support Bursary Unit"
DISCLAIMER = ("Fictional document created for the CampusDesk AI coursework project. "
              "Palmgrove University is not a real institution.")
AUTHOR = "Created for this project (fictional institution)"
PERMISSION = "Fictional, created for this project; free to share and reuse for this coursework (CC BY 4.0)"

CSV_DOCS = [
    {"doc_id": "FEES", "file": "FEES_fees_schedule_2026_2027.csv", "title": "Fees Schedule 2026/2027",
     "ref": "PU/BUR/FEE/2026/01", "doc_type": "Fees schedule (table)", "date": "2026-08-03", "version": "1"},
    {"doc_id": "DISB", "file": "DISB_award_disbursement_schedule_2026_2027.csv",
     "title": "Award Disbursement Schedule 2026/2027", "ref": "PU/BUR/DSB/2026/01",
     "doc_type": "Payment schedule (table)", "date": "2026-09-14", "version": "1"},
]

# fpdf's built-in fonts only know Latin-1, so swap "smart" characters for plain ones.
_PLAIN = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
          "…": "...", "₦": "NGN ", " ": " "}


def plain(text):
    for k, v in _PLAIN.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def nice_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


# ---------------------------------------------------------------- parsing
def parse_source(path):
    """Return (meta, blocks). blocks = [('part', title) | ('passage', {id, heading, elements})]."""
    _, front, body = path.read_text(encoding="utf-8").split("---", 2)
    meta = {}
    for line in front.strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    blocks, current = [], None
    for line in body.splitlines():
        if line.startswith("# "):
            blocks.append(("part", line[2:].strip()))
            current = None
        elif line.startswith("## "):
            pid, _, heading = line[3:].strip().partition(" ")
            current = {"id": pid, "heading": heading.strip(), "lines": []}
            blocks.append(("passage", current))
        elif current is not None:
            current["lines"].append(line)
    for kind, b in blocks:
        if kind == "passage":
            b["elements"] = to_elements(b.pop("lines"))
    return meta, blocks


def to_elements(lines):
    """Group raw lines into ('para', text), ('bullet', text) and ('table', rows)."""
    out, para = [], []

    def flush():
        if para:
            out.append(("para", " ".join(para)))
            para.clear()

    for raw in lines + [""]:
        s = raw.strip()
        if s.startswith("|"):
            flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if out and out[-1][0] == "table":
                out[-1][1].append(cells)
            else:
                out.append(("table", [cells]))
        elif s.startswith("- "):
            flush()
            out.append(("bullet", s[2:]))
        elif not s:
            flush()
        else:
            para.append(s)
    return out


def passage_text(p):
    """Flatten a passage into one plain-text string (for the passage index)."""
    parts = [p["heading"]]
    for kind, val in p["elements"]:
        if kind == "table":
            header, *rows = val
            parts += ["; ".join(f"{h}: {c}" for h, c in zip(header, r)) for r in rows]
        else:
            parts.append(val)
    return " ".join(parts)


# ---------------------------------------------------------------- PDF
class DocPDF(FPDF):
    ref = ""

    def footer(self):
        self.set_y(-16)
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(110)
        self.cell(0, 4, plain(DISCLAIMER), align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 4, plain(f"{self.ref}   |   Page {self.page_no()} of {{nb}}"), align="C")
        self.set_text_color(0)


def write_pdf(meta, blocks, path):
    pdf = DocPDF(format="A4")
    pdf.ref = meta["ref"]
    pdf.set_margins(20, 16, 20)
    pdf.set_auto_page_break(True, margin=22)
    pdf.add_page()

    # Letterhead
    pdf.set_font("Helvetica", "B", 17)
    pdf.cell(0, 9, UNIVERSITY, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 5, plain(OFFICE), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_line_width(0.6)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(4)

    # Reference block
    rows = [("Reference", meta["ref"]), ("Date of issue", nice_date(meta["date"])),
            ("Document type", meta["doc_type"]), ("Version", meta["version"])]
    if meta.get("to"):
        rows.insert(0, ("To", meta["to"]))
    if meta.get("amends"):
        rows.append(("Amends", f"{meta['amends']} ({meta.get('amends_what', '')})"))
    if meta.get("approved_by"):
        rows.append(("Approved by", meta["approved_by"]))
    for k, v in rows:
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(32, 5, plain(k + ":"))
        pdf.set_font("Helvetica", "", 9.5)
        pdf.multi_cell(0, 5, plain(v), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 14)
    pdf.multi_cell(0, 7, plain(meta["title"].upper() if "Circular" in meta["doc_type"] else meta["title"]),
                   new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    for kind, b in blocks:
        if kind == "part":
            pdf.ln(2)
            pdf.set_font("Helvetica", "B", 12)
            pdf.multi_cell(0, 6.5, plain(b), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
            continue
        label = b["heading"] if b["id"] == "VH" else f"{b['id']}   {b['heading']}"
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.multi_cell(0, 5.5, plain(label), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        for ek, ev in b["elements"]:
            if ek == "para":
                pdf.multi_cell(0, 5.2, plain(ev), new_x="LMARGIN", new_y="NEXT")
                pdf.ln(1)
            elif ek == "bullet":
                pdf.set_x(pdf.l_margin + 5)
                pdf.multi_cell(0, 5.2, plain("-  " + ev), new_x="LMARGIN", new_y="NEXT")
            elif ek == "table":
                pdf.ln(1)
                pdf.set_font("Helvetica", "", 9)
                with pdf.table(line_height=5, text_align="LEFT", first_row_as_headings=True) as t:
                    for r in ev:
                        row = t.row()
                        for c in r:
                            row.cell(plain(c))
                pdf.set_font("Helvetica", "", 10)
                pdf.ln(1)
        pdf.ln(2.5)

    if meta.get("signed_by"):
        pdf.ln(6)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 5, "Signed:", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(6)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(0, 5, plain(meta["signed_by"]), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 5, "For: Office of the Bursar, Palmgrove University", new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(path))
    return pdf.page_no()


# ---------------------------------------------------------------- HTML
CSS = """body{font-family:Arial,Helvetica,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;
color:#1d2b36;line-height:1.55}.crumb{font-size:.85rem;color:#5a6b78}h1{color:#0f5e4e;margin:.3rem 0}
.meta{font-size:.85rem;color:#5a6b78}h2.part{margin-top:2rem;border-bottom:2px solid #0f5e4e;color:#0f5e4e}
section h3{margin-bottom:.2rem}footer{margin-top:3rem;font-size:.8rem;color:#5a6b78;border-top:1px solid #ccd}
table{border-collapse:collapse}td,th{border:1px solid #ccd;padding:4px 8px;text-align:left}"""


def write_html(meta, blocks, path):
    e = html.escape
    out = ["<!DOCTYPE html>", '<html lang="en"><head><meta charset="utf-8">',
           f"<title>{e(meta['title'])} | Palmgrove University</title>", f"<style>{CSS}</style></head><body>",
           '<header><p class="crumb">Palmgrove University &rsaquo; Students &rsaquo; Money &rsaquo; '
           "Student Support Bursary &rsaquo; FAQ</p>",
           f"<h1>{e(meta['title'])}</h1>",
           f'<p class="meta">Last updated: {nice_date(meta["date"])} &middot; Page owner: Student Support '
           "Bursary Unit, Office of the Bursar</p></header><main>"]
    for kind, b in blocks:
        if kind == "part":
            out.append(f'<h2 class="part">{e(b)}</h2>')
            continue
        pid = f"{meta['doc_id']}-{b['id']}"
        out.append(f'<section id="{pid}" data-passage-id="{pid}"><h3>{e(b["heading"])}</h3>')
        for ek, ev in b["elements"]:
            if ek == "para":
                out.append(f"<p>{e(ev)}</p>")
            elif ek == "bullet":
                out.append(f"<ul><li>{e(ev)}</li></ul>")
            elif ek == "table":
                rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in ev)
                out.append(f"<table>{rows}</table>")
        out.append("</section>")
    out.append(f"</main><footer><p>{e(DISCLAIMER)}</p><p>Questions? Email bursary@palmgrove.example"
               "</p></footer></body></html>")
    path.write_text("\n".join(out), encoding="utf-8")


# ---------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    docs, passages = [], []

    for src in sorted(SRC.glob("*.md")):
        meta, blocks = parse_source(src)
        is_web = meta["doc_type"].startswith("Web page")
        target = OUT / (src.stem + (".html" if is_web else ".pdf"))
        pages = None
        if is_web:
            write_html(meta, blocks, target)
        else:
            pages = write_pdf(meta, blocks, target)
        ids = []
        for kind, b in blocks:
            if kind == "passage":
                pid = f"{meta['doc_id']}-{b['id']}"
                ids.append(pid)
                passages.append({"passage_id": pid, "doc_id": meta["doc_id"], "text": passage_text(b)})
        docs.append({**meta, "file": target.relative_to(ROOT).as_posix(),
                     "format": "HTML" if is_web else "PDF", "pages": pages or "", "ids": ids})

    for c in CSV_DOCS:
        path = OUT / c["file"]
        with path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        ids = []
        for r in rows:
            pid = f"{c['doc_id']}-{r['row_id']}"
            ids.append(pid)
            passages.append({"passage_id": pid, "doc_id": c["doc_id"],
                             "text": "; ".join(f"{k}: {v}" for k, v in r.items() if k != "row_id" and v)})
        docs.append({**c, "file": path.relative_to(ROOT).as_posix(), "format": "CSV", "pages": "",
                     "amends": "", "ids": ids})

    # Which passages were later replaced by an amendment?
    replaced = {d["amends"]: f"{d['amends']} ({d.get('amends_what', '')}) replaced by {d['doc_id']} ({d['date']})"
                for d in docs if d.get("amends")}

    order = ["POL", "CIR1", "AMD1", "GUIDE", "VER", "AMD2", "PAY", "PRIV", "FRAUD", "CHARTER", "FAQ", "FEES", "DISB"]
    docs.sort(key=lambda d: order.index(d["doc_id"]) if d["doc_id"] in order else 99)

    with MANIFEST.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["doc_id", "ref", "title", "doc_type", "format", "file", "date_issued", "version", "pages",
                    "amends", "superseded_parts", "n_passages", "passage_ids", "author", "permission"])
        for d in docs:
            superseded = "; ".join(v for k, v in replaced.items() if k.startswith(d["doc_id"] + "-"))
            w.writerow([d["doc_id"], d["ref"], d["title"], d["doc_type"], d["format"], d["file"], d["date"],
                        d["version"], d["pages"], d.get("amends", ""), superseded, len(d["ids"]),
                        " ".join(d["ids"]), AUTHOR, PERMISSION])

    with PASSAGES.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["passage_id", "doc_id", "text"])
        w.writeheader()
        w.writerows(passages)

    n_pdf = sum(d["format"] == "PDF" for d in docs)
    print(f"Built {len(docs)} documents ({n_pdf} PDF, "
          f"{sum(d['format'] == 'HTML' for d in docs)} HTML, {sum(d['format'] == 'CSV' for d in docs)} CSV) "
          f"with {len(passages)} passages")


if __name__ == "__main__":
    main()
