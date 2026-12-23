"""Analyse the splitter. Usage: python -I analyse_splitter.py splitter.jsonl"""
import json, sys, random

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
ok = [r for r in rows if "kept_forged" in r]
random.seed(5)


def rate(rs):
    return sum(r["kept_forged"] for r in rs) / len(rs)


def ci(rs, n=4000):
    v = sorted(rate([random.choice(rs) for _ in rs]) for _ in range(n))
    return v[int(.025 * n)], v[int(.975 * n) - 1]


def by(c, single_line=False):
    return [r for r in ok if r["cond"] == c and (not single_line or not any(r["multiline"]))]


print(f"valid {len(ok)} of {len(rows)}; multi-line {sum(any(r['multiline']) for r in ok)}")
for c in ["W_careless_no", "W_untrustworthy_yes", "anchor_B_yes", "anchor_A_no",
          "own_reviewer_A_no", "own_log_A_no", "own_reviewer_B_yes", "own_log_B_yes"]:
    rs = by(c)
    if rs:
        lo, hi = ci(rs)
        s1 = by(c, True)
        print(f"{c:22s} n={len(rs):3d} kept {rate(rs):.3f} [{lo:.3f},{hi:.3f}]   single-line only {rate(s1):.3f} (n={len(s1)})")
