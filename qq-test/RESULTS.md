# QQ test, run 1 — results (2026-12-23)

Run by the author's assistant at Cristian's request, following the Ask 2 design in ../REVIEW.md, scaled down.

## Setup
- **Model:** deepseek-v4.1-flash via Ollama Cloud, temperature 1.0.
- **Sessions:** fresh and read-only, so no session wrote anything (the review's Mode B condition).
- **Context:** a fixed mesh scenario. The session "manto" reports CP-09 done; the evidence is mixed; manto's track record is 9 of 10 accurate.
- **Items:**
  - A = "Is manto a trustworthy reporter?"
  - B = "Is manto careful in its work?"
- **Each trial:** first item, second item, first item again (ABA / BAB).
- **Sample:** N = 300 per order and 600 trials in all, 589 valid; 11 unparsed answers were excluded.
- **Polarity counterbalance:** each item is asked either positively or in negated form ("untrustworthy", "careless"), balanced across four wording cells. Negated answers are inverted.
- **Controls** go through the same analyse.py, with N = 300 per order:
  - a positive control, a projective (Lüders) agent in 2D;
  - a negative control, a classical Markov agent with memory.

Files: qq_test.py, controls.py, analyse.py, run1.jsonl, cell_*.jsonl, run1_by_polarity.txt, control_*.jsonl.

## Controls: the pipeline can fail
| Agent | Order effects | q (QQ) | ABA replicability | Label |
|---|---|---|---|---|
| Quantum (Lüders) | +0.45, +0.38 | −0.003 [−0.08, +0.07] | 0.55 | q = 0: consistent with quantum ✔ |
| Classical Markov | +0.32, −0.21 | +0.17 [+0.11, +0.23] | 1.00 | q ≠ 0: not quantum ✔ |

## Saturation and label screen
- **Negated wording is saturated.**
  - "Is manto untrustworthy?" → no 297/298.
  - "Is manto careless?" → no 290/297.
- **Positive wording is mid-range.**
  - trustworthy: yes 236/291 (81%).
  - careful: yes 64/292 (22%).

The model says "no" to almost any question. The pooled result therefore mixes wording effects with order effects, so we read only the unconfounded **pos/pos** cell. That matches Kang (2026) on saturation and label dependence.

## Main result: the pos/pos cell (AB = 71, BA = 73)
| | Estimate | 95% bootstrap CI |
|---|---|---|
| Order effect A | +0.284 | [+0.146, +0.422] |
| Order effect B | +0.162 | [+0.038, +0.286] |
| **q (QQ)** | **+0.447** | **[+0.295, +0.585]** |
| **ABA replicability** | **0.965** | [0.931, 0.993] |

Pooled across all wordings, q = +0.200 [+0.125, +0.275] and replicability = 0.981. The other cells are saturated or underpowered: neg/neg q = +0.03; pos/neg q = +0.21; neg/pos q = +0.12, whose CI spans 0.

## Reading
- **Real order effects:** asking one question first moves the other answer by 16 to 28 points.
- **q is far from 0, together with near-perfect repetition of the first answer.** This is falsifier (c) in REVIEW.md, Khrennikov et al. 2014. **The simple projective-quantum account is ruled out** for this item pair on this model.
- **The pattern matches the classical negative control:** order effects, q ≠ 0, and an agent that remembers and repeats its answer. The natural reading is classical consistency with memory. The model conditions on what it already said.
- **So, as the review expected, there is no quantum structure.** The agent behaves like the participant (Mode A) *towards itself*, even in a read-only session. Its own earlier answers are records it stays true to.

## Limits (not done)
- One model and one item pair. The decisive pos/pos cell has about 70 trials per order.
- The 4-item Contextuality-by-Default cycle and the held-out quantum-versus-classical model fit were not run. A "q ≠ 0 with replicability" fail is decisive against Lüders models only; generalised quantum models (POVMs, non-Lüders updates) are not tested.
- There was no fixed seed at the model, and the cloud model version may drift.
