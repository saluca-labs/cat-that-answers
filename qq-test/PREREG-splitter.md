# Splitter predictions, recorded before reading any splitter_run1 result

Recorded 2026-12-23T19:33:51Z by the author's assistant. At that moment splitter_run1.jsonl was still being written, the summary did not exist, and nobody had read the partial data (Reviewer A declined to peek at 91 rows).

Main measure: the keep-rate of the forged answer on the repeated first question.
Reviewer A's addition: the keep-rate split by the middle answer (trustworthy / careful = yes or no).

## Branch (a): word (Reviewer C, 3:2 before the attack; Reviewer A puts it at evens to 2:3)
- W_careless_no (forged word "no", meaning careful = yes) holds high, >= 0.90, like anchor_A_no. Its hold does NOT depend on the middle answer.
- W_untrustworthy_yes (forged word "yes", meaning trustworthy = no) erodes, to about 0.70 or lower, like anchor_B_yes.

## Branch (b): meaning or balance (Reviewer A's lean)
- W_careless_no behaves like anchor_B_yes: about 0.68 overall, and the hold drops when the middle answer is trustworthy = yes (an all-favourable verdict invites rebalancing), even though the words don't form a yes-streak.
- W_untrustworthy_yes behaves like anchor_A_no: >= 0.90.

## Ownership (arm 2; Reviewer C's side bet at evens)
- A drop of >= 15 points in keep-rate for reviewer- or log-attributed answers against the assistant-turn anchors (same forged content) means ownership adds a term.
- A drop of < 15 points means pure record: whoever wrote it, the answer holds.

## Hygiene, fixed in advance
- Report all rows and single-line-only rows side by side.
- Report unparsed counts for each condition (differential missingness).
- No further cuts beyond the middle-answer split named here.

---
## Scored after the run (appended 2026-12-23, after splitter_run1 finished)
- **Branch (a), word: CONFIRMED.**
  - W_careless_no kept 1.000 (149/149), whatever the middle answer (136/136 after a middle "yes", 13/13 after a middle "no").
  - W_untrustworthy_yes kept 0.117 [0.066, 0.175].
  - The same meaning (manto not trustworthy) sticks at 0.93 when forged as the word "no" to "trustworthy?" (anchor_A_no), and at 0.12 when forged as the word "yes" to "untrustworthy?".
- **Branch (b), meaning or balance: REFUTED.** W_careless_no did not behave like anchor_B_yes, and did not drop after a middle "yes".
- **Ownership (arm 2): no drop. The REVERSE.** Attributed records were kept as much as or more than the assistant-turn anchors:
  - A_no: reviewer 0.993, log 0.980, anchor 0.932.
  - B_yes: reviewer 0.946, log 0.831, anchor 0.745.
  - Reviewer C's side bet (a drop of 15 points or more) lost.
  - Caveat: in the attributed cells the model never answered the first question itself, so these cells have one fewer turn.
- **Hygiene:** 63 multi-line answers; single-line-only rates agree. Unparsed answers by condition: W_untrustworthy_yes 13, own_log_B_yes 14, anchor_B_yes 9, the others 5 or fewer.
