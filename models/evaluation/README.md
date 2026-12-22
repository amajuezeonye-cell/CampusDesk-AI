# Evaluation pack (Step 6, held-out test)

| File | What it is |
|---|---|
| `../../data/eval/test_pairs.csv` | The frozen test set: 12 scenarios × English/Pidgin = 24 prompts, with gold facts, required passage IDs and missing information (fingerprint in `data/eval/README.md`) |
| `eval_outputs_6.csv` | For every prompt: predicted intent, passages searched, outcome, the English answer, the reply shown to the student, citations, automatic recall@3, and the **human marks** |
| `voice_tests_6.csv` | The 4 voice tests: intended wording, raw transcript, key facts kept, correction, text sent, final answer |
| `../../notebooks/06_final_evaluation.ipynb` | Produces both files; **Run 12 recomputes all totals from the marked file** |
| `../comparison/` | Results for both classifiers on the same 32-question test split (summary, per question, confusion matrices) |

## Scoring rules

**Automatic**
- `recall_strict` — evidence recall@3: required passages found in the top 3 ÷ required passages (`|` = all required, `/` = any one alternative). Averaged over the 20 direct, two-source and partial prompts.
- `recall_sent` — the same, also counting the amending passage that the register adds to the passages sent to the generator.
- Voice `facts_kept` — key words of the question present in the raw transcript (case-insensitive).

**Human judgement** (marked by the author, 1 = yes, 0 = no, blank = not applicable)
- `supported` (20 direct, two-source and partial prompts): the material claims are correct, complete for the supported part, and backed by the cited passages.
- `unknown_handled` (8 partial and unanswerable prompts): the reply names the missing information and does not guess; for partial prompts the supported part is also answered.
- `consistent` (12 pairs, marked on the English row): both replies preserve the expected facts, dates and limits. Two matching wrong answers score 0.

**Voice correction rule** (set before running): if the raw transcript kept every key fact it is sent unchanged; otherwise it is corrected to the intended wording, as a student would do in the editable box.
