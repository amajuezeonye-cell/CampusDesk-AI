# CampusDesk AI — bilingual bursary helpdesk (English + Nigerian Pidgin)

**Start here.** CampusDesk AI answers student questions about the *Student Support Bursary 2026/2027* of **Palmgrove University** (a fictional institution). A student types or speaks a question in English or Nigerian Pidgin, checks the transcript, chooses the reply language, and gets an answer built **only** from the official bursary notices, with a citation for each claim and the exact passages one click away.

Capstone project — Digital SkillUp Africa 2.0, Generative AI with Hugging Face.

---

## 1. Quick start (run the app)

Everything runs in **Google Colab on a free T4 GPU**.

1. In Google Drive create `My Drive/CampusDesk-AI/`. Copy this repository's `data/` folder into it as `My Drive/CampusDesk-AI/data/`, and copy the files from `models/retrieval/` and `models/voice/` into `My Drive/CampusDesk-AI/retrieval/`.
2. Put the fine-tuned classifier in `My Drive/CampusDesk-AI/models/afroxlmr_intent/` — download link: [afroxlmr_intent on Google Drive](https://drive.google.com/drive/folders/1IpfN3oEJVjXc1FmeO2j3VQycqupztfb5?usp=sharing).
3. Open `notebooks/05b_gradio_app.ipynb` in Colab (File → Upload notebook), choose **Runtime → Change runtime type → T4 GPU**, then **Runtime → Run all**.
4. Run 10 prints a public link `https://….gradio.live`. Open it **in a new browser tab** (the microphone does not work in the copy embedded in Colab) and allow the microphone.

**Sample input**
- Typed, English: `What is the closing date for the bursary application?` → *Friday 23 October 2026 at 5:00 pm [AMD1-1]* (the amendment, not the original 9 October).
- Typed, Pidgin, reply in Pidgin: `Wia dem go do di document verification?` → *…for di Main Auditorium… [AMD2-1]*
- Voice: record a question with the microphone (or upload any short .m4a/.wav recording) → **Transcribe** → **Ask**.
- Missing fact: `How do I appeal a rejected bursary application?` → the "I can't find this…" message with the Bursary Unit contact.

**Dependencies.** Colab's default Python 3 image (transformers 5.x, torch, pandas, scikit-learn, gradio) plus `sentence-transformers`, `jiwer`, `pypdf`, `beautifulsoup4` (each notebook installs what it needs in Run 1). If pip shows a "dependency resolver" warning it is only a warning; Colab needs `pandas==2.2.3`.

---

## 2. How it works

```mermaid
flowchart LR
    V[🎤 Voice note] --> W[Whisper-small<br/>+ vocabulary hint]
    W --> T[✏️ Editable transcript]
    Q[⌨️ Typed question] --> T
    T --> IG{Input guard<br/>personal numbers /<br/>private status}
    IG -- blocked --> M[Fixed EN/Pidgin message]
    IG -- ok --> C[Intent classifier<br/>fine-tuned AfroXLMR]
    C --> R[Retriever<br/>BGE-M3 top 10 → +0.05 intent bonus → top 3<br/>+ amendment register]
    R --> G[Generator<br/>Qwen3-4B-Instruct<br/>answers in English with citations]
    G --> OG{Output guard<br/>citations, numbers,<br/>outdated facts}
    OG -- English --> A[Answer + sources + trace]
    OG -- Pidgin --> MT[M2M100 en→pcm<br/>+ number check] --> A
```

Plain-text version:

```
voice ─► Whisper-small (speech model) ─► editable transcript ◄─ typed question
                                              │
                                    INPUT GUARD (no model)
                                              │
              Intent classifier (fine-tuned AfroXLMR) ─ predicted intent
                                              │
   Retriever: BGE-M3 → top 10 → +0.05 if passage topic = intent → top 3 → add amending passage (register)
                                              │
            Generator: Qwen3-4B-Instruct-2507 → English answer, [ID] after every claim
                                              │
                                    OUTPUT GUARD (no model)
                                              │
             English → shown      Pidgin → M2M100 translation, numbers checked → shown
                    + Sources panel (cited passages) + trace (intent, passages searched)
```

| Stage | Model (Hugging Face ID) | Where |
|---|---|---|
| Speech → text | `openai/whisper-small` + vocabulary prompt, language `en` | 05a, 05b |
| Intent classifier | `Davlan/afro-xlmr-base`, fine-tuned (4 labels) | 03b; used in 04c–06 |
| Baseline classifier | TF-IDF (character 2–5-grams) + logistic regression (scikit-learn) | 03a |
| Retriever (embeddings) | `BAAI/bge-m3` | 04b–06 |
| Generator | `Qwen/Qwen3-4B-Instruct-2507` (fp16, greedy) | 04d–06 |
| English → Pidgin | `masakhane/m2m100_418M_en_pcm_rel_news_ft` (target code `fr`) | 02c, 04e–06 |

---

## 3. Notebooks (run in this order to rebuild everything)

| Notebook | What it does | Output |
|---|---|---|
| `02a_translation_model_comparison` | Blind comparison of 3 English→Pidgin translators | M2M100 chosen |
| `02c_translate_intents_to_pidgin` | Machine-translates the questions; human fixes | `data/intents/intents.csv` |
| `02d_family_split` | Family-level train/val/test split + leakage checks | `data/intents/intents_split.csv` |
| `03a_baseline_tfidf_logreg` | Baseline classifier | `models/baseline/` |
| `03b_finetune_afroxlmr` | **Training notebook** for the fine-tuned encoder | checkpoint + `models/finetuned/` |
| `03c_compare_classifiers` | Same test split, macro-F1, confusion patterns | `models/comparison/` |
| `04a_load_documents` | **Rebuilds the passage index** from the PDF/HTML/CSV notices | `data/passages.csv` (122 passages) |
| `04b_search_embeddings` | Compares 3 embedding models (recall@1/@3) | `models/retrieval/retrieval_settings.json` |
| `04c_smarter_search` | Intent bonus + amendment register + low-score floor | `retrieval_settings_4c.json` |
| `04d_qwen_answers` | Grounded answers with citations | `rag_review_4d.csv` |
| `04e_pidgin_replies` | Pidgin replies + number check | `pidgin_review_4e.csv` |
| `04f_guardrails` | Input/output guards, red-team V1 → V2 | `redteam_4f.csv` |
| `05a_voice_whisper` | Whisper settings on practice recordings | `voice_settings_5a.json` |
| `05b_gradio_app` | **The app** | public Gradio link |
| `06_final_evaluation` | Held-out test: 24 prompts + 4 voice tests; recomputes scores | `eval_outputs_6.csv`, `voice_tests_6.csv` |

**Rebuild the index.** Run `04a` (reads `data/documents/`, writes `data/passages.csv`). The vector index itself is recomputed in seconds at the start of every later notebook (Run 2: BGE-M3 embeds the 122 passages of `doc_title + ". " + text`), so no index file needs to be stored.

**Load the chosen classifier** (label map is in the checkpoint's `config.json`):

```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
MODEL_DIR = "/content/drive/MyDrive/CampusDesk-AI/models/afroxlmr_intent"
tok = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR).eval()
inputs = tok("Wetin be di closing date for di bursary?", return_tensors="pt")
with torch.no_grad():
    probs = torch.softmax(model(**inputs).logits, dim=1)[0]
print(model.config.id2label[int(probs.argmax())], round(float(probs.max()), 3))   # deadline 0.99
```

**Run a typed or voice enquiry without the UI:** in `05b`, after Run 8, call `on_ask("Shey I need pay make I apply?", "Pidgin")` (typed) or `on_transcribe("path/to/file.m4a")` then `on_ask(text, "English")` (voice).

---

## 4. Repository map

```
CampusDesk-AI/
├── README.md                ← you are here
├── REPORT.pdf               ← 2–4 page technical report
├── data/
│   ├── documents/           ← the 13 notices (10 PDF, 1 HTML, 2 CSV)
│   ├── sources/             ← Markdown sources of the PDFs/HTML (scripts/build_notices.py)
│   ├── manifest.csv         ← source register: ID, ref, date, version, amends, passages, author, permission
│   ├── passage_index.csv, passages.csv
│   ├── intents/             ← 256 labelled requests (intents_split.csv: family_id, split), fix logs, README
│   ├── retrieval/           ← development questions for search + passage topic tags
│   ├── eval/                ← FROZEN held-out test set (24 prompts) + fingerprint
├── models/
│   ├── baseline/ finetuned/ comparison/   ← classifier results on the same 32-question test split
│   ├── retrieval/           ← search settings + development reviews (4d, 4e, 4f)
│   ├── voice/               ← Whisper settings
│   └── evaluation/          ← Step 6 outputs, marks and voice records
├── notebooks/               ← all notebooks above
└── scripts/build_notices.py ← builds the PDF/HTML notices from data/sources/
```

---

## 5. Data and permissions

- **Notices:** 13 documents in 3 formats (PDF, HTML, CSV), 122 passages with IDs such as `POL-3.1`. All are **fictional and created** for this coursework, modelled on the structure of real university bursary policies and circulars; free to share (CC BY 4.0). Two amendments: `AMD1` moves the closing date from 9 to 23 October 2026 (`CIR1-2`); `AMD2` moves verification from the Senate Building Hall to the Main Auditorium (`VER-3`). Deliberate gaps: appeals, renewal, missed verification, challenging results, direct-entry CGPA.
- **Labelled requests:** 256 (64 families × English original, English paraphrase and their 2 Pidgin translations), 64 per intent (`deadline`, `eligibility`, `documents`, `fees`). Split by family: 192 train / 32 validation / 32 test. Pidgin by machine translation (M2M100), checked by a human: 103/128 used as-is, 25 fixed (all fixes logged).
- **Recordings:** made by the author with fictional questions only; no real student data anywhere.

## 6. Model checkpoint

The fine-tuned classifier (`afroxlmr_intent`, ~1.1 GB: `config.json` with the label map, `model.safetensors`, tokenizer files) is stored in Google Drive: [afroxlmr_intent on Google Drive](https://drive.google.com/drive/folders/1IpfN3oEJVjXc1FmeO2j3VQycqupztfb5?usp=sharing) (shared as "Anyone with the link can view"). Download it into `My Drive/CampusDesk-AI/models/afroxlmr_intent/`. All other models are downloaded automatically from the Hugging Face Hub.

## 7. Privacy

Voice notes are transcribed on the Colab server running the app (no outside speech service) and the audio file is deleted straight after transcription. The app does not save questions, transcripts or answers. The public Gradio link passes through Gradio's share servers while the demo runs. Questions that contain personal numbers (application reference, matric number, bank account or phone number) are blocked before any model sees them. All test material is fictional and safe to share.
