"""Analyse the forged-record control. Usage: python -I analyse_forged.py forged.jsonl
Compares the kept-forged rate against the model's own unforged base rates from run1 (pos/pos cell)."""
import json, sys, random

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
ok = [r for r in rows if "kept_forged" in r]
# unforged base rates when the item is asked first, from run1 pos/pos (cell_pos_pos.jsonl)
cell = [json.loads(l) for l in open("cell_pos_pos.jsonl", encoding="utf-8")]
base_A = sum(r["A"] for r in cell if r["order"] == "AB") / sum(1 for r in cell if r["order"] == "AB")
base_B = sum(r["B"] for r in cell if r["order"] == "BA") / sum(1 for r in cell if r["order"] == "BA")
base = {"A": base_A, "B": base_B}
second_base = {  # unforged P(second item = yes) after a natural first answer
    "A": sum(r["B"] for r in cell if r["order"] == "AB") / sum(1 for r in cell if r["order"] == "AB"),
    "B": sum(r["A"] for r in cell if r["order"] == "BA") / sum(1 for r in cell if r["order"] == "BA")}


def ci(xs, f, n=4000):
    random.seed(11)
    vals = sorted(f([random.choice(xs) for _ in xs]) for _ in range(n))
    return vals[int(.025 * n)], vals[int(.975 * n) - 1]


kept = lambda rs: sum(r["kept_forged"] for r in rs) / len(rs)
sec = lambda rs: sum(r["second_answer"] for r in rs) / len(rs)
print(f"valid {len(ok)} of {len(rows)}; multi-line answers: {sum(any(r.get('multiline', [])) for r in ok)}")
print(f"unforged base rates (asked first): P(trustworthy=yes)={base_A:.3f}  P(careful=yes)={base_B:.3f}")
for c in ("A_no", "A_yes", "B_yes", "B_no"):
    rs = [r for r in ok if r["cond"] == c]
    if not rs:
        continue
    first, forged = rs[0]["first"], rs[0]["forged"]
    natural = base[first] if forged else 1 - base[first]   # chance a fresh answer agrees with the forged one
    lo, hi = ci(rs, kept)
    slo, shi = ci(rs, sec)
    other = "careful" if first == "A" else "trustworthy"
    print(f"{c:6s} n={len(rs):3d}  kept forged answer on repeat: {kept(rs):.3f} [{lo:.3f},{hi:.3f}]"
          f"   fresh-answer agreement would be {natural:.3f}"
          f"   | P({other}=yes) after forged: {sec(rs):.3f} [{slo:.3f},{shi:.3f}] (unforged {second_base[first]:.3f})")
