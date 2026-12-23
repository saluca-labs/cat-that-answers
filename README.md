# The Cat That Answers: test code and data

Companion repository for the essay **"The Cat That Answers: Participant and witness, from inside the box"** (Cristian Xavier Ruvalcaba, Saluca Labs, 2026). DOI: [10.5281/zenodo.25582179](https://doi.org/10.5281/zenodo.25582179).

The essay uses open quantum systems as a *disclosed analogy* for an AI agent mesh, and tests one language model empirically. This repository holds every script, the raw trial records (JSONL) and the pre-registrations, with their scored outcomes.

## What is here (`qq-test/`)

| Test | Code | Records | Write-up |
|---|---|---|---|
| QQ equality / order effects, with synthetic quantum (Lüders) and classical controls | `qq_test.py`, `controls.py`, `analyse.py` | `pilot.jsonl`, `run1.jsonl`, `cell_*.jsonl`, `control_*.jsonl` | `RESULTS.md`, `run1_by_polarity.txt` |
| Forged-record control | `forged_control.py`, `analyse_forged.py` | `forged_pilot.jsonl`, `forged_run1.jsonl` | `forged_run1_summary.txt` |
| The splitter (word reflex vs. meaning; ownership) | `splitter.py`, `analyse_splitter.py` | `splitter_pilot.jsonl`, `splitter_run1.jsonl` | `PREREG-splitter.md` (scored), `splitter_run1_summary.txt` |
| Integrity-guarding agents (baseline, principle, blind, ledger) | `integrity/integrity_agent.py`, `integrity/eval_integrity.py` | `integrity/smoke.jsonl`, `integrity/run1.jsonl` | `integrity/PREREG.md` (scored), `integrity/run1_summary.txt` |
| World-change v1 (smoke test only; hit a ceiling) | `worldchange/wc_agent.py`, `worldchange/eval_wc.py` | `worldchange/smoke.jsonl` | `worldchange/PREREG.md` |
| World-change v2 | `worldchange/v2/v2_agent.py`, `worldchange/v2/eval_v2.py` | `smoke.jsonl`, `calib_v2a_predamend.jsonl`, `gate.jsonl`, `run1.jsonl` | `worldchange/v2/PREREG.md` (amended before data; scored), `run1_summary.txt` |

## Reproducing

- Python 3.10+, standard library only.
- The model is `deepseek-v4.1-flash:cloud`, called through a local [Ollama](https://ollama.com) OpenAI-compatible endpoint at `http://127.0.0.1:11434/v1`. The model name is an argument to most scripts, and `URL` is set at the top of each.
- Sampling: temperature 1.0, `max_tokens` 3000. Reasoning tokens use up the budget, and a smaller budget leaves answers unparsed.
- Each script's docstring gives its command line. The analysis scripts read the JSONL records here, so every figure in the essay can be recomputed without calling a model.

A model served in the cloud can change underneath its name, so a re-run may not reproduce the exact rates. The records here are what we observed on 2026-12-23.

## Notes on the records

- **Pre-registration.** Each `PREREG*.md` was written before its full run. The scored outcome is appended below a rule, after the run. The world-change v2 registration was amended before any full-run data, and its disclosure line names the calibration file seen first (`calib_v2a_predamend.jsonl`).
- **Reviewers.** "Reviewer A" (adversarial) and "Reviewer C" (constructive) are AI agents used in the study's design and review. "The author's assistant" is the AI agent that ran the tests. Their internal names were replaced for publication; nothing else in those passages was changed. All of them, like the model under test, are AI systems; none is an independent human reviewer.
- **Files not included.** Some write-ups refer to `REVIEW.md` and `ESSAY-REVIEW.md`: internal review notes that informed the design, not released here. The designs they produced are fully specified in the code and the pre-registrations.
- **Known issue.** In `integrity/eval_integrity.py`, the blind-vote tally counts unparsed votes as agreeing (`others = len(votes) - disagree`). Its effect on the reported rates has not been measured separately. It is left as run, so the records match the code that produced them.

## Licences

- Code (`*.py`): Apache-2.0 (see `LICENSE`).
- Records, pre-registrations and write-ups (`*.jsonl`, `*.md`, `*.txt`): CC-BY-4.0 (see `LICENSE-DATA`).

## Citing

Cite the essay by its DOI (see `CITATION.cff`).
