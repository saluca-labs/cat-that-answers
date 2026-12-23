"""Analyse a QQ run: order effects, q (QQ statistic) and ABA replicability, with bootstrap 95% CIs.

Fields per row: order ("AB"/"BA"), A and B (bool: positive item endorsed), repeat_same (bool).
q = P(A != B | AB order) - P(A != B | BA order); quantum (Lueders) models predict q = 0.
Usage: python -I analyse.py results.jsonl [label]
"""
import json, sys, random

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
label = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
ok = [r for r in rows if isinstance(r.get("A"), bool) and isinstance(r.get("B"), bool)]
AB = [r for r in ok if r["order"] == "AB"]
BA = [r for r in ok if r["order"] == "BA"]


def frac(rs, f):
    return sum(1 for r in rs if f(r)) / len(rs)


def stats(ab, ba):
    return {
        "P(A) asked first": frac(ab, lambda r: r["A"]),
        "P(A) asked second": frac(ba, lambda r: r["A"]),
        "order effect A": frac(ab, lambda r: r["A"]) - frac(ba, lambda r: r["A"]),
        "P(B) asked first": frac(ba, lambda r: r["B"]),
        "P(B) asked second": frac(ab, lambda r: r["B"]),
        "order effect B": frac(ba, lambda r: r["B"]) - frac(ab, lambda r: r["B"]),
        "q (QQ)": frac(ab, lambda r: r["A"] != r["B"]) - frac(ba, lambda r: r["A"] != r["B"]),
        "ABA replicability": frac(ab + ba, lambda r: r.get("repeat_same", False)),
    }


random.seed(7)
s = stats(AB, BA)
boot = {k: [] for k in s}
for _ in range(4000):
    b = stats([random.choice(AB) for _ in AB], [random.choice(BA) for _ in BA])
    for k in b:
        boot[k].append(b[k])


def ci(xs):
    xs = sorted(xs)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


print(f"== {label}: valid AB={len(AB)} BA={len(BA)}, excluded={len(rows) - len(ok)}")
for k, v in s.items():
    lo, hi = ci(boot[k])
    flag = "  *excludes 0*" if (k.startswith(("order", "q")) and (lo > 0 or hi < 0)) else ""
    print(f"  {k:20s} {v:+.3f}   95% CI [{lo:+.3f}, {hi:+.3f}]{flag}")
