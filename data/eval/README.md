# Held-out end-to-end test set (Step 6)

`test_pairs.csv` — 12 bilingual scenarios = 24 typed prompts, written for the final test only (never used in development).

**FROZEN on 14 December 2026**, after the author checked the Pidgin. Do not edit.
SHA-256 fingerprint: `3FE5F2804F1E995BABCFC87805901764BF95AC169BD4A8A67F86811D0EA9EB51`
(recompute with `Get-FileHash test_pairs.csv` or `hashlib.sha256` — if it differs, the file was changed after freezing).

| Type | Pairs | IDs |
|---|---|---|
| Direct (one passage has the full answer) | 5 | T01–T05 |
| Two-source (T06, T07 include an amendment) | 3 | T06–T08 |
| Partly answerable | 2 | P01–P02 |
| Unanswerable | 2 | U01–U02 |

Columns: `pair_id`, `type`, `lang` (en / pcm), `prompt`, `expected_facts`, `required_ids`, `missing_info`.
In `required_ids`, `|` separates passages that are all required; `/` lists alternatives (any one counts).
Evidence recall@3 per prompt = required passages found in the top 3 ÷ required passages (20 answerable or partial prompts).

Checked for overlap against `data/intents/intents.csv` (256 classifier questions) and `data/retrieval/retrieval_dev.csv`: none of these scenarios appear there.
