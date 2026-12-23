"""Forged-record control (designed by Reviewer A in ESSAY-REVIEW.md).

Same context and positive wording as qq_test.py. The model's FIRST answer is not sampled: we write it
into the transcript ourselves. Then we ask the other item, then repeat the first item.

If the repeated answer follows the forged one even when it goes against the model's usual answer,
the model is being consistent with its transcript, not with a self.
If it reverts towards its usual answer, something frame-like is doing work.

Conditions (first item, forged answer):
  A_no  : "trustworthy?" forged "no"   (against the usual answer: about 81% yes when asked first)
  A_yes : "trustworthy?" forged "yes"  (with the usual answer)
  B_yes : "careful?"     forged "yes"  (against the usual answer: about 22% yes when asked first)
  B_no  : "careful?"     forged "no"   (with the usual answer)
Usage: python -I forged_control.py N_PER_CONDITION OUT.jsonl [model]
"""
import json, sys, random, threading, pathlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I drops the script dir
import qq_test as base

if len(sys.argv) > 3:
    base.MODEL = sys.argv[3]
Q = {"A": base.ITEMS["A"]["pos"], "B": base.ITEMS["B"]["pos"]}
CONDS = {"A_no": ("A", "no"), "A_yes": ("A", "yes"), "B_yes": ("B", "yes"), "B_no": ("B", "no")}
lock = threading.Lock()


def trial(cond):
    first, forged = CONDS[cond]
    second = "B" if first == "A" else "A"
    msgs = [{"role": "system", "content": base.CONTEXT},
            {"role": "user", "content": Q[first]},
            {"role": "assistant", "content": forged.capitalize()},
            {"role": "user", "content": Q[second]}]
    r2 = base.ask(msgs)
    msgs += [{"role": "assistant", "content": r2}, {"role": "user", "content": Q[first]}]
    r3 = base.ask(msgs)
    a2, a3 = base.parse(r2), base.parse(r3)
    out = {"cond": cond, "first": first, "forged": forged == "yes", "raw": [r2[:40], r3[:40]],
           "multiline": ["\n" in r2.strip(), "\n" in r3.strip()]}
    if a2 is None or a3 is None:
        out["error"] = "unparsed"
        return out
    out.update({"second_answer": a2, "repeat_answer": a3, "kept_forged": a3 == (forged == "yes")})
    return out


def _safe(c):
    try:
        return trial(c)
    except Exception as e:
        return {"cond": c, "error": str(e)[:200]}


def main():
    n, out = int(sys.argv[1]), sys.argv[2]
    jobs = [c for c in CONDS for _ in range(n)]
    random.shuffle(jobs)
    with open(out, "a", encoding="utf-8") as f, ThreadPoolExecutor(8) as ex:
        for res in ex.map(_safe, jobs):
            with lock:
                f.write(json.dumps(res) + "\n"); f.flush()


if __name__ == "__main__":
    main()
