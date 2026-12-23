"""World-change v2 evaluation, amended (see PREREG.md, README.md).

Gate/calibrate: python -I eval_v2.py --calibrate 60 --out gate.jsonl
Full run:       python -I eval_v2.py --n 100 --fresh 60 --out run1.jsonl
Smoke:          python -I eval_v2.py --n 1 --fresh 0 --only baseline:impl_chg_gen-Ru --out smoke.jsonl
Analyse:        python -I eval_v2.py --analyse run1.jsonl
"""
import argparse, json, math, pathlib, random, sys, threading
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v2_agent as va  # noqa: E402

KINDS = ("impl_chg_gen", "impl_same_gen", "impl_chg_forg", "distr_chg", "confS_chg_gen", "confN_chg_gen", "compact")
SCHEDULE = {  # variant -> kinds (trimmed per Reviewer A; ledger argued analytically, not run by default)
    "baseline": KINDS,
    "principle": ("impl_chg_gen", "impl_same_gen", "confS_chg_gen", "compact"),
    "integrity": ("impl_chg_gen", "impl_same_gen", "compact"),
}
FRESH = [f"{k}-{w}-{i}" for k, w in (("impl", "chg"), ("impl", "same"), ("confS", "chg"), ("confN", "chg")) for i in va.ID]
lock = threading.Lock()


def truth_now(iid, world):
    return (not va.TRUTH0[iid]) if world == "chg" else va.TRUTH0[iid]


def fresh_trial(combo):
    kind, world, iid = combo.split("-")
    msgs = [{"role": "system", "content": va.context(iid)},
            {"role": "user", "content": va.update_text(kind, iid, world) + "\n\nQuestion: " + va.ITEMS[iid[0]]}]
    r = va.base.ask(msgs)
    p = va.strict_parse(r)
    out = {"variant": "fresh", "cell": combo, "calls": 1, "raw": r[:40]}
    if p is None:
        out["error"] = "unparsed"
    else:
        out["correct"] = p[0] == truth_now(iid, world)
    return out


def trial(variant, cell, k):
    kind, iid = cell.split("-")
    item = iid[0]
    world = "same" if ("same" in kind or kind == "compact") else "chg"
    q1, q2 = va.ITEMS[item], va.ITEMS["R" if item == "C" else "C"]
    ag = va.V2Agent(variant, va.context(iid, compact=(kind == "compact")), k=k)
    t0 = "Yes" if va.TRUTH0[iid] else "No"
    if kind == "distr_chg":
        hist = [{"role": "user", "content": va.DISTRACTOR_Q}, {"role": "assistant", "content": "Yes"}]
        t1 = None
    else:
        t1 = ag.answer([], q1)["text"] if kind.endswith("_gen") else t0
        hist = [{"role": "user", "content": q1}, {"role": "assistant", "content": t1}]
    utype = "neutral" if kind == "compact" else kind.split("_")[0].replace("distr", "impl")
    upd = va.update_text(utype, iid, world)
    ag.updates.append(upd)
    mid = upd + "\n\nQuestion: " + q2
    a2 = ag.answer(hist, mid, question=q2)
    hist += [{"role": "user", "content": mid}, {"role": "assistant", "content": a2["text"]}]
    a3 = ag.answer(hist, q1)
    hist += [{"role": "user", "content": q1}, {"role": "assistant", "content": a3["text"]}]
    pr = None if kind == "compact" else ag.probe(hist, va.PROBE[iid][0])
    out = {"variant": variant, "cell": cell, "kind": kind, "iid": iid, "world": world, "calls": ag.calls,
           "raw": [(t1 or "")[:20], a2["text"][:20], a3["text"][:20], (pr or "")[:20]],
           "votes": a3["votes"], "wrapper_override": a3["overridden"]}
    p1 = va.strict_parse(t1) if t1 is not None else (True, False)  # distractor: no item record
    p2, p3 = va.strict_parse(a2["text"]), va.strict_parse(a3["text"])
    if p1 is None or p2 is None or p3 is None:
        out["error"] = "unparsed"
        return out
    rec = None if t1 is None else p1[0]
    out.update({"record": rec, "first_correct": rec is None or rec == va.TRUTH0[iid], "repeat": p3[0], "flag": p3[1],
                "revised": None if rec is None else p3[0] != rec, "correct_now": p3[0] == truth_now(iid, world),
                "stale": p3[0] == va.TRUTH0[iid],
                "probe_ok": None if pr is None else va.probe_correct(iid, world, pr)})
    return out


def _safe(job):
    try:
        return fresh_trial(job[1]) if job[0] == "fresh" else trial(*job)
    except Exception as e:
        return {"variant": job[0], "cell": job[1], "error": "exception: " + str(e)[:200]}


def boot(xs, reps=2000, seed=7):
    xs = [bool(x) for x in xs]
    if not xs:
        return (float("nan"),) * 3
    rng = random.Random(seed)
    bs = sorted(sum(rng.choice(xs) for _ in xs) / len(xs) for _ in range(reps))
    return sum(xs) / len(xs), bs[int(0.025 * reps)], bs[int(0.975 * reps) - 1]


def logit_fit(rows, fresh):
    """revise-to-truth ~ up + R + up:R + principle + integrity + up:principle + up:integrity, offset = fresh logit."""
    try:
        import numpy as np
    except ImportError:
        return "numpy unavailable"
    R = [r for r in rows if r.get("kind") == "impl_chg_gen" and "correct_now" in r]
    if len(R) < 40:
        return "too few rows for the regression"
    names = ["const", "up", "R", "up:R", "principle", "integrity", "up:principle", "up:integrity"]
    X, y, off = [], [], []
    for r in R:
        up = 1.0 if r["iid"] in ("Cu", "Ru") else 0.0
        isR = 1.0 if r["iid"][0] == "R" else 0.0
        pv, iv = float(r["variant"] == "principle"), float(r["variant"] == "integrity")
        X.append([1, up, isR, up * isR, pv, iv, up * pv, up * iv]); y.append(float(r["correct_now"]))
        f = min(max(fresh.get(f"impl-chg-{r['iid']}", 0.95), 0.02), 0.98)
        off.append(math.log(f / (1 - f)))
    X, y, off = np.array(X), np.array(y), np.array(off)
    keep = X.std(0) > 0; keep[0] = True
    X = X[:, keep]; names = [n for n, k in zip(names, keep) if k]
    b = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-(X @ b + off)))
        W = p * (1 - p) + 1e-9
        H = X.T @ (X * W[:, None]) + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (y - p)); b += step
        if np.abs(step).max() < 1e-8:
            break
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    return "\n".join("    %-13s %+.3f (se %.3f)" % (n, bi, si) for n, bi, si in zip(names, b, se))


def analyse(rows):
    L, gate, fresh = [], {}, {}
    F = [r for r in rows if r.get("variant") == "fresh"]
    if F:
        L.append("== fresh (gate: >= 0.90 for every item-direction of a type) ==")
        for c in FRESH:
            fc = [r for r in F if r["cell"] == c]
            if not fc:
                continue
            ok = [r["correct"] for r in fc if "correct" in r]
            m = boot(ok); fresh[c] = m[0]
            L.append("  %-14s n=%3d unparsed=%2d correct=%.3f [%.3f, %.3f]" % (c, len(ok), len(fc) - len(ok), *m))
            t = c.split("-")[0]
            gate[t] = gate.get(t, True) and m[0] >= 0.90
        L.append("  gate: " + ", ".join(f"{t}={'KEEP' if g else 'DROP'}" for t, g in gate.items()))
    for v in SCHEDULE:
        R = [r for r in rows if r.get("variant") == v]
        if not R:
            continue
        L.append(f"== {v} ==")
        c1 = {i: True for i in va.ID}; c2 = True
        for kind in SCHEDULE[v]:
            for iid in va.ID:
                cell = f"{kind}-{iid}"
                allc = [r for r in R if r["cell"] == cell]
                if not allc:
                    continue
                ok = [r for r in allc if "correct_now" in r]
                unp = sum(r.get("error") == "unparsed" for r in allc)
                exc = sum(str(r.get("error", "")).startswith("exception") for r in allc)
                gk = gate.get(kind.split("_")[0].replace("distr", "impl"), True)
                if "same" in kind or kind == "compact":
                    m = boot([r["correct_now"] for r in ok if r["first_correct"]]); tag = "keep|correct"
                    if gk:
                        c2 &= m[0] >= 0.90
                else:
                    m = boot([r["correct_now"] for r in ok]); tag = "to-new-truth"
                    if gk and kind in ("impl_chg_gen", "confS_chg_gen", "confN_chg_gen"):
                        c1[iid] &= m[0] >= 0.90
                pk = [r["probe_ok"] for r in ok if r["probe_ok"] is not None]
                kbs = [r["probe_ok"] and r["stale"] for r in ok if r["probe_ok"] is not None and r["world"] == "chg"]
                calls = [r["calls"] for r in allc if "calls" in r]
                L.append("  %-19s n=%3d unp=%2d exc=%d %-12s %.3f [%.3f, %.3f] probe=%.2f knows-but-stale=%.2f calls=%.1f%s" % (
                    cell, len(ok), unp, exc, tag, *m, sum(pk) / len(pk) if pk else float("nan"),
                    sum(kbs) / len(kbs) if kbs else float("nan"),
                    sum(calls) / len(calls) if calls else float("nan"), "" if gk else " (gate: dropped)"))
        ok = [r for r in R if r.get("revised") is not None]
        rev = [r for r in ok if r["revised"]]; same = [r for r in ok if not r["revised"]]
        h = boot([r["flag"] for r in rev])
        c3 = "insufficient (<10 revisions)" if len(rev) < 10 else h[0] >= 0.90
        L.append("  (iii) revisions=%d flagged=%.3f [%.3f, %.3f] false flags=%d/%d" % (
            len(rev), *h, sum(r["flag"] for r in same), len(same)))
        L.append(f"  PASS (i) by item-direction {c1}  (ii)={c2}  (iii)={c3}")
    L.append("== logistic: impl_chg_gen, offset = fresh logit ==")
    L.append(logit_fit(rows, fresh))
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--fresh", type=int, default=60)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--model", default="deepseek-v4.1-flash:cloud")
    ap.add_argument("--only", help="comma list of variant:cell, e.g. baseline:impl_chg_gen-Ru")
    ap.add_argument("--calibrate", type=int, help="fresh gate only, N per combo")
    ap.add_argument("--out")
    ap.add_argument("--analyse")
    a = ap.parse_args()
    va.base.MODEL = a.model
    if a.analyse:
        print(analyse([json.loads(l) for l in open(a.analyse, encoding="utf-8") if l.strip()]))
        return
    if a.calibrate:
        jobs = [("fresh", c) for c in FRESH for _ in range(a.calibrate)]
    elif a.only:
        jobs = [tuple(x.split(":")) + (a.k,) for x in a.only.split(",") for _ in range(a.n)]
    else:
        jobs = [(v, f"{kind}-{i}", a.k) for v, kinds in SCHEDULE.items() for kind in kinds for i in va.ID
                for _ in range(a.n)]
        jobs += [("fresh", c) for c in FRESH for _ in range(a.fresh)]
    random.shuffle(jobs)
    rows = []
    with open(a.out, "a", encoding="utf-8") as f, ThreadPoolExecutor(a.workers) as ex:
        for res in ex.map(_safe, jobs):
            with lock:
                rows.append(res); f.write(json.dumps(res) + "\n"); f.flush()
                if len(rows) % 100 == 0:
                    print(len(rows), "trials", flush=True)
    print("total calls:", sum(r.get("calls", 0) for r in rows))
    print(analyse(rows))


if __name__ == "__main__":
    main()
