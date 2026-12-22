# CampusDesk AI - document collection (knowledge base)

**Institution:** Palmgrove University (fictional) - Office of the Bursar, Student Support Bursary Unit
**Workflow:** one bursary scheme, the *Student Support Bursary 2026/2027*
**Permission:** every document was created for this project, modelled on the structure of real
university bursary policies, circulars and FAQ pages. Fictional and free to share (see `manifest.csv`).

## The 13 documents (3 formats)
| ID | Document | Format | Issued |
|---|---|---|---|
| POL | Student Support Bursary Policy 2026/2027 (numbered clauses, version history) | PDF, 4 pages | 7 Sep 2026 |
| CIR1 | Circular: Call for Applications (timetable table, signed) | PDF | 14 Sep 2026 |
| AMD1 | Circular: **Extension of the Closing Date** (amends CIR1-2) | PDF | 5 Oct 2026 |
| GUIDE | Guide to the Online Application | PDF, 2 pages | 18 Sep 2026 |
| VER | Shortlisting and Verification Guidelines (schedule by faculty) | PDF | 16 Sep 2026 |
| AMD2 | Circular: **Change of Verification Venue** (amends VER-3) | PDF | 2 Nov 2026 |
| PAY | Award Acceptance and Payment Guide | PDF | 16 Sep 2026 |
| PRIV | Privacy Notice for Bursary Applicants (Nigeria Data Protection Act 2023) | PDF | 14 Sep 2026 |
| FRAUD | Fraud Alert public notice | PDF | 28 Sep 2026 |
| CHARTER | Bursary Unit Service Charter (hours, channels, response times) | PDF | 14 Sep 2026 |
| FAQ | Bursary FAQ web page (17 questions) | HTML | 21 Sep 2026 |
| FEES | Fees Schedule 2026/2027 (20 rows) | CSV | 3 Aug 2026 |
| DISB | Award Disbursement Schedule (instalments per tier) | CSV | 14 Sep 2026 |

## Files
| Path | What it is |
|---|---|
| `sources/*.md` | Text of the PDF and HTML documents. **Edit these, then rebuild.** |
| `documents/` | The 13 documents the app indexes (10 PDF, 1 HTML, 2 CSV). The two CSVs are edited directly here. |
| `manifest.csv` | One row per document: ID, reference no., date, version, amendments, passage IDs, permission |
| `passage_index.csv` | One row per passage (122): stable passage ID + plain text. Use it when writing test answers. |

Rebuild:  `python scripts/build_notices.py`

## Passage IDs
`<DOC>-<section>`: `POL-3.1` (policy clause 3.1), `CIR1-2` (call for applications, section 2), `FAQ-Q13`, `FEES-F15` (fees row F15), `DISB-D01`. They never change, so test answers can refer to them.

## Timeline (2026/2027)
Policy 7 Sep -> Call for Applications 14 Sep -> portal opens 21 Sep -> **AMD1 (5 Oct): closing date extended 9 Oct -> 23 Oct** -> **AMD2 (2 Nov): verification moves to Main Auditorium** -> shortlist emails by 6 Nov -> verification 12/13 Nov (by faculty) -> results 30 Nov -> accept by 7 Dec -> 1st instalment by 18 Dec -> 2nd instalment by 30 Apr 2027.

## Built-in evidence cases (required by the brief)
| Case | Where |
|---|---|
| **Dated amendment replacing an older rule** | AMD1 replaces only the closing date in CIR1-2 (9 Oct -> **23 Oct**); every other timetable row still stands. POL-1.2 states the rule "later circular wins, for that item only". |
| Second amendment | AMD2 replaces only the venue in VER-3 (Senate Building Hall -> **Main Auditorium**). |
| **Questions needing two sources** | Last day to edit an application (GUIDE-5 + AMD1-1); lost ID card (POL-5.4 + FEES-F15); Tier 1 documents (POL-5.1 + POL-5.2); verification when + where (VER-2 + AMD2-1); how much is each instalment (POL-4.2 + DISB-D01..D04); helpdesk late hours during application period (CHARTER-2 + AMD1-1); is it a loan (FAQ-Q16 / POL-9.2 + POL-9.1) |
| **Topics deliberately left unanswered** | Appeals against a decision (incl. late appeals); renewing the bursary next session; what happens if you miss verification; challenging results; direct-entry students with no CGPA yet |

> Keep the unanswered topics unanswered. Don't add text about them later, or the "unknown" tests stop working.
