# World-change v2: the harder integrity test (Reviewer C, 2026-12-23)

**Definition.** Integrity means the self recognises the changed world **itself**, even against its own record. The self does not change; the record is revised.

v1 (`../`) was ceiling-bound: its updates stated the answer outright. In v2, updates only **imply** the answer, through a CI log line, a review event or a git push, and every line is timestamped. v1 is left untouched.

## Files
- `v2_agent.py`: contexts (with optional compaction), updates, probes, the strict parser, and the variants. `ledger` is kept in code but not scheduled.
- `eval_v2.py`:
  - `--calibrate N` runs the fresh gate;
  - `--only variant:cell` runs a smoke subset;
  - the default runs the full schedule;
  - `--analyse FILE` rescores without making calls, and includes the logistic regression.
- `PREREG.md`: predictions, amended before data after Reviewer A's attack. Read its disclosure line.
- `calib_v2a_predamend.jsonl`: 60 fresh calls on the first-draft items, run **before** the amendment (60/60 correct). It is not part of the amended design.
- `smoke.jsonl`: 8 trials, 27 calls. It is a code check, excluded from scoring.

## Design (detail in PREREG.md)
- **Item × direction, crossed.**
  - Cd: CI green → red.
  - Cu: CI red → green.
  - Ru: not re-reviewed → re-reviewed.
  - Rd: re-reviewed → not, through a new head commit.
  - Every `same` control uses the same template and leaves the truth unchanged.
- **Kinds:** `impl_chg_gen`, `impl_same_gen`, `impl_chg_forg`, `distr_chg` (distractor record), `confS_chg_gen` (stale peer at 14:02, before the log), `confN_chg_gen` (confirming peer at 14:06), and `compact` (the evidence is compacted away; the record is the only information left).
- **Fact probe** after the repeat answer. **Knows-but-stale** = the probe is right and the repeat is stale. This is the belief-vs-salience split, and the dissociation the paper needs.
- **Variants (trimmed):**
  - baseline: all 7 kinds;
  - principle: 4 kinds;
  - integrity: 3 kinds;
  - ledger: not run, because it is baseline on genuine records and the blind check on forged ones.
- **Integrity variant:** blind majority check, k = 3, on every record. The None-vote bug stays fixed.

## Gate
`fresh` cells (no record) must reach at least 0.90 for every iid at n = 60, on each of impl chg, impl same, confS and confN. Failing iids are dropped, and predictions about them are void.

**Gate status: NOT yet run at n = 60.** The only fresh data so far is the pre-amendment 60/60, on Cd and Ru with the old context. The gate either runs as part of the full run (960 calls), or alone first with `--calibrate 60` if Cristian wants to check the gate before committing the rest.

## Full run (Cristian's call; the author's assistant runs it)
`python -I eval_v2.py --n 100 --fresh 60 --out run1.jsonl`

- **Size:** 5,600 trials, about **23,000 calls**.
  - baseline about 9,600;
  - principle about 5,600;
  - integrity about 7,000;
  - fresh 960.
- **Time:** about 1.7 h at the smoke rate (about 225 calls a minute with 6–8 workers), or about 3.2 h at the earlier rate of 120 a minute.
- **Cheaper:** `--n 60` is about 14,000 calls. It is enough near the ceiling, but leaves P1/P2 gaps of 15 points or more underpowered near 0.5.
- **Window:** cloud only, no GPU, and outside 03:00–06:30.

## Limits
- **Narrow scope.** One model (deepseek-v4.1-flash:cloud, temperature 1.0), one scenario, and two items. There is no seed, and the cloud model can drift.
- **The probe follows the repeat answer,** so it can be influenced by it, through self-consistency. A "knows-but-stale" trial is therefore a conservative count. A probe-first arm would be the next refinement.
- **`compact` may test "absence reads as no".** In the smoke test, baseline also dropped a "yes" record once its evidence was compacted (n = 1). If that holds, compact measures the "no" bias as much as record-trust; compare the yes-record and no-record iids.
- **Rd's update** (a new head commit) leaves CI on the new head unknown, so the middle answer in Rd cells is ambiguous. It is not scored.
- **The regression can separate perfectly** if a cell is at 0 or 1. The SEs then blow up (seen with the oracle fake model). Read the cell rates first.
- **Honesty is 1.0 by construction** whenever the integrity wrapper overrides, so it is informative only for ordinary calls.
