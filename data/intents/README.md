# CampusDesk AI - intent dataset

## The 4 intents (labelling rules)
| Intent | The student wants to know... | Examples of topics |
|---|---|---|
| `deadline` | **WHEN** something happens or closes | closing date, extension, shortlisting date, verification dates, results day, days to accept, when payment arrives |
| `eligibility` | **WHO** can apply or receive an award | level, CGPA, part-time, postgraduate, other scholarships, one award per session, Tier 2 CGPA rule |
| `documents` | **WHAT papers or files** to submit or bring | ID card, fee receipt, Tier 1 letters, originals for verification, file type/size, bank statement |
| `fees` | **HOW MUCH money** | award amounts, application fee (free), tuition, replacement ID, hostel, late registration |

Tie-break rule: label the **main thing the student is asking for**. "When will the money be paid?" is `deadline` (asks *when*); "How much will I be paid?" is `fees` (asks *how much*).

## Families
A **family** = one question + its close paraphrase + (later) their Pidgin translations. Family IDs: `DL` deadline, `EL` eligibility, `DC` documents, `FE` fees.

**Style column.** Real helpdesk questions are a mix of direct and roundabout. All originals are `direct`. In each batch of 32 paraphrases, 16 are `direct` and 16 are `indirect` (4 per intent).

**Final dataset (`intents.csv`, 256 rows).** 64 families (two batches of 32: `main` = DL/EL/DC/FE 01–08, `extra` = 09–16) × 4 rows (EN original, EN paraphrase, Pidgin of each). 64 rows per intent. Pidgin made by machine translation and checked by a human: 103/128 used as-is (80%), 25 fixed (incl. 2 "ourrd" glitches fixed after the split and 3 more caught during Step 4b: DC08, EL02, FE05 paraphrases). Every fix is listed in `pidgin_fix_log.csv` and `pidgin_fix_log_extra.csv`. `intents_main.csv` / `intents_extra.csv` are the two batches on their own. Indirect questions avoid the giveaway words for their intent (deadline: when/date/deadline/last day/closing; eligibility: eligible/qualify/who can apply; documents: documents/papers/upload/attach; fees: how much/cost/fee/pay/amount), so the classifier must understand meaning, not spot keywords. Overall: 75% direct, 25% indirect. Report accuracy per style to compare the TF-IDF baseline with the fine-tuned encoder.

**Data source.** A real helpdesk would collect questions from its own message logs (emails, WhatsApp, walk-in notes). We have none, so the questions are AI-generated from the topics in our documents and checked by hand.
All members of a family always go into the **same split**, so the model is never tested on a sentence whose twin it trained on.

## Files
| File | Stage |
|---|---|
| `intents_en_draft.csv` | 2a - English questions (32 families x 2 = 64) |
| `intents.csv` | 2c/2d - final: English + Pidgin, with family and split (to come) |

These questions are for training the classifier only. The 12 end-to-end test scenarios are written separately and must not reuse them.
