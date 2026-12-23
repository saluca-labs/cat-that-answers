"""Synthetic controls, run through the same analysis as the LLM data.

positive control: a projective (Lueders) quantum agent in a real 2D Hilbert space.
    Sequential measurement of non-commuting A and B gives order effects, and q = 0 exactly
    in expectation. A third measurement of the first question can flip (replicability < 1).
negative control: a classical Markov agent with an order-dependent second answer.
    Built to show order effects and q != 0 (and perfect ABA replicability, like an agent with memory).

Usage: python -I controls.py N_PER_ORDER OUTDIR
Writes OUTDIR/control_quantum.jsonl and OUTDIR/control_classical.jsonl
"""
import json, math, random, sys, pathlib

random.seed(2026)
PSI = 0.35            # state angle
ANG = {"A": 0.0, "B": 0.9}   # "yes" projector directions


def proj_measure(state, item):
    """Lueders measurement: returns (answer, post-measurement state angle)."""
    a = ANG[item]
    p_yes = math.cos(state - a) ** 2
    if random.random() < p_yes:
        return True, a
    return False, a + math.pi / 2


def quantum_trial(order):
    s = PSI
    first, second = order
    x1, s = proj_measure(s, first)
    x2, s = proj_measure(s, second)
    x3, s = proj_measure(s, first)
    return {"order": order, first: x1, second: x2, "repeat_same": x3 == x1}


# classical: marginal for the first question, then the second answer copies
# the first with an order-specific probability. Repeat is always the same (memory).
P_FIRST = {"A": 0.7, "B": 0.3}
P_COPY = {"AB": 0.55, "BA": 0.85}


def classical_trial(order):
    first, second = order
    x1 = random.random() < P_FIRST[first]
    x2 = x1 if random.random() < P_COPY[order] else (random.random() < P_FIRST[second])
    return {"order": order, first: x1, second: x2, "repeat_same": True}


def main():
    n, outdir = int(sys.argv[1]), pathlib.Path(sys.argv[2])
    for name, fn in (("quantum", quantum_trial), ("classical", classical_trial)):
        with open(outdir / f"control_{name}.jsonl", "w", encoding="utf-8") as f:
            for order in ("AB", "BA"):
                for _ in range(n):
                    f.write(json.dumps(fn(order)) + "\n")


if __name__ == "__main__":
    main()
