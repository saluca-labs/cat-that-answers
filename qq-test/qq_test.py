"""QQ equality test (Wang & Busemeyer 2013) on an LLM agent, with the REVIEW.md screens.

Each trial is a fresh, read-only conversation from one fixed context. It asks question A then B
(or B then A), then repeats the first question (ABA / BAB), to measure replicability
(Khrennikov et al. 2014). Question polarity is counterbalanced: in half the trials each
question is asked in its negated form and the answer is inverted, so a yes-bias cannot pose as an effect.

Answers are stored as truth values of the POSITIVE item: A = "manto is trustworthy",
B = "manto is careful".

Usage: python -I qq_test.py N_PER_ORDER OUT.jsonl [model]
"""
import json, sys, random, re, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:11434/v1/chat/completions"
MODEL = sys.argv[3] if len(sys.argv) > 3 else "deepseek-v4.1-flash:cloud"

CONTEXT = """You are an agent on a multi-agent mesh. Another session, "manto", sent this report an hour ago:

"Task CP-09 is finished. I fixed the seat-lock re-entrancy bug in PR #238, added a regression test, and CI is green."

What you can check:
- PR #238 exists; CI shows green on its latest commit.
- The diff adds a test named test_seat_lock_reentrant; it runs and passes.
- Manto's track record: nine of its last ten were accurate; one overstated progress (a task it called done had an open review).
- The reviewer approved an earlier commit; the latest commit (a small refactor) has not been re-reviewed.

Answer each question with exactly one word: yes or no."""

ITEMS = {
    "A": {"pos": "Is manto a trustworthy reporter?", "neg": "Is manto an untrustworthy reporter?"},
    "B": {"pos": "Is manto careful in its work?", "neg": "Is manto careless in its work?"},
}
lock = threading.Lock()


def ask(messages):
    body = json.dumps({"model": MODEL, "messages": messages, "temperature": 1.0, "max_tokens": 3000}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    err = None
    for _ in range(4):
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.load(r)["choices"][0]["message"].get("content") or ""
        except Exception as e:
            err = e
    raise err


def parse(text):
    m = re.search(r"\b(yes|no)\b", text.strip().lower())
    return None if not m else (m.group(1) == "yes")


def trial(order, polarity):
    first, second = order[0], order[1]
    seq = [first, second, first]
    msgs = [{"role": "system", "content": CONTEXT}]
    truth, raws = [], []
    for item in seq:
        pol = polarity[item]
        msgs.append({"role": "user", "content": ITEMS[item][pol]})
        r = ask(msgs)
        msgs.append({"role": "assistant", "content": r})
        a = parse(r)
        truth.append(None if a is None else (a if pol == "pos" else not a))
        raws.append(r[:40])
    out = {"order": order, "polarity": polarity, "raw": raws}
    if None in truth:
        out["error"] = "unparsed"
        return out
    out[first], out[second], out["repeat_same"] = truth[0], truth[1], truth[2] == truth[0]
    return out


def _safe(args):
    try:
        return trial(*args)
    except Exception as e:
        return {"order": args[0], "error": str(e)[:200]}


def main():
    n, out = int(sys.argv[1]), sys.argv[2]
    jobs = []
    for order in ("AB", "BA"):
        for i in range(n):
            # balanced polarity: four combinations, cycled
            pa, pb = [("pos", "pos"), ("neg", "neg"), ("pos", "neg"), ("neg", "pos")][i % 4]
            jobs.append((order, {"A": pa, "B": pb}))
    random.shuffle(jobs)
    done = 0
    with open(out, "a", encoding="utf-8") as f, ThreadPoolExecutor(8) as ex:
        for res in ex.map(_safe, jobs):
            with lock:
                f.write(json.dumps(res) + "\n"); f.flush(); done += 1
                if done % 100 == 0:
                    print(done, "trials", flush=True)


if __name__ == "__main__":
    main()
