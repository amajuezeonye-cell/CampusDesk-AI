# Retrieval practice set (`retrieval_dev.csv`)

Used in Step 4b to **choose the embedding model and the "I don't know" cut-off**. It is not the final evaluation set. The Step 6 questions will be new and kept untouched.

**76 questions:**
- **64 answerable:** 16 families reused from `intents/intents_split.csv` (train + validation only, never test), 4 per intent. Each family has 4 rows (English original, English paraphrase, and the Pidgin of each). 20 of the 64 are indirect.
- **12 gap:** 6 topics the documents do NOT answer (appeal, renewal, missed verification, direct entry, challenging results, last year's numbers), in English and Pidgin.

| Column | Meaning |
|---|---|
| q_id | row_id from the intent dataset, or GAPnn_en / GAPnn_pcm |
| family_id, intent, lang, variant, style | as in the intent dataset (gap rows: intent = "gap: topic") |
| kind | `answerable` or `gap` |
| text | the question |
| gold_ids | correct passage ID(s), separated by `|`. A hit = **any** of them in the top 3. Empty for gap rows |

Correct passages per family:

| Family | Question (English original) | gold_ids |
|---|---|---|
| DL02 | Has the application deadline been extended? | AMD1-1, AMD1-3 |
| DL06 | When will the bursary results come out? | VER-6, CIR1-2 |
| DL07 | How many days do I have to accept the award? | PAY-1, CIR1-2 |
| DL11 | Until when can I edit my submitted application? | GUIDE-5, AMD1-3, FAQ-Q6 |
| EL03 | What is the minimum CGPA to apply? | POL-3.1, CIR1-3, FAQ-Q1 |
| EL06 | I already have a full scholarship. Can I still apply? | POL-3.2 |
| EL09 | Can international students apply for the bursary? | POL-3.4, FAQ-Q5 |
| EL13 | Can a student who is suspended apply for the bursary? | POL-3.2 |
| DC05 | What should I bring to the verification exercise? | VER-4 |
| DC06 | What file format should my uploaded documents be in? | GUIDE-3 |
| DC07 | I lost my student ID card. What can I attach instead? | POL-5.4 |
| DC11 | My father died. Which document can I use instead of the income letter? | POL-5.2 |
| FE02 | How much money will I get from Tier 2? | POL-4.1, FAQ-Q11 |
| FE03 | Do I have to pay to apply for the bursary? | POL-6.3, FAQ-Q3, FRAUD-2, CIR1-5, FEES-F20 |
| FE04 | How much does it cost to replace a lost student ID card? | FEES-F15 |
| FE13 | How much is the ICT and portal fee? | FEES-F07 |
