#!/usr/bin/env python3
"""Diagrams for the Interview Guide (interview-guide/), drawn and checked with
the same Diagram helper as scripts/diagrams.py.

Kept in its own file so the interview pack can grow without touching the
main diagram list.

Usage:
  python3 scripts/diagrams_interview.py           # check layouts and write pages
  python3 scripts/diagrams_interview.py --check   # CI: fail on a bad layout or a stale page
"""
import sys

from diagrams import Diagram, figure, place, ROOT

PACK = "interview-guide/ai-engineer/"


def loop():
    d = Diagram("ig-loop", 760, 404, "A typical AI engineer interview loop",
                "A recruiter screen, then a technical screen, sometimes a take-home or work trial, then a final loop. "
                "The final loop picks 4 to 6 round types from: DSA coding, AI API coding, ML coding from scratch, "
                "LLM fundamentals, a RAG and agents deep dive, GenAI system design, evals cost and safety, "
                "a project deep dive, and a behavioral round.")
    top = [("screen", "Screen", "recruiter, 20-30 min"), ("tech", "Tech screen", "coding or ML"),
           ("take", "Take-home", "or work trial, some"), ("final", "Final loop", "4 to 6 interviews")]
    for i, (bid, t, s) in enumerate(top):
        d.box(bid, 20 + i * 187, 40, 160, 60, t, s, cls="dg-hl" if bid == "final" else "dg-box")
    d.arrow("screen", "tech"); d.arrow("tech", "take"); d.arrow("take", "final", hl=True)
    d.group(20, 140, 720, 248, "FINAL LOOP: 4 TO 6 OF THESE ROUND TYPES")
    rounds = [("dsa", "DSA coding", "arrays, graphs, LLD"), ("api", "AI API coding", "tool loop, RAG live"),
              ("mlc", "ML coding", "attention, BPE, KV cache"), ("fund", "LLM fundamentals", "the why, not the what"),
              ("rag", "RAG and agents", "deep dive, MCP"), ("sd", "System design", "GenAI product"),
              ("ev", "Evals, cost, safety", "how do you know"), ("proj", "Project deep dive", "your part, your choices"),
              ("beh", "Behavioral", "conflict, ownership")]
    for i, (bid, t, s) in enumerate(rounds):
        r, c = divmod(i, 3)
        d.box(bid, 40 + c * 233, 176 + r * 68, 214, 54, t, s, cls="dg-hl-2" if bid in ("rag", "sd") else "dg-box")
    return d, PACK + "index.html", "loop", ("after-p", 0), \
        "Companies skip or merge rounds. The two highlighted round types are the most specific to AI engineer roles."


def rag_debug():
    d = Diagram("ig-rag-debug", 760, 310, "Debugging a wrong RAG answer",
                "Start from a bad answer. Ask whether the right chunk was retrieved. If not, fix retrieval and ingestion. "
                "If yes, ask whether the chunk reached the prompt and was used. If not, fix the context: reranker, top-k, order, budget. "
                "If yes, fix generation: conflicting chunks, prompt, or model.")
    d.box("bad", 20, 30, 150, 60, "Wrong answer", "real failing case", cls="dg-hl-3")
    d.box("q1", 230, 30, 250, 60, "Right chunk retrieved?", "check recall at k")
    d.box("fix1", 540, 30, 200, 60, "Fix retrieval", "parse, chunk, hybrid", cls="dg-hl-2")
    d.box("q2", 230, 130, 250, 60, "Reached the prompt?", "rerank, top-k, budget")
    d.box("fix2", 540, 130, 200, 60, "Fix context", "rerank, order, dedupe", cls="dg-hl-2")
    d.box("fix3", 230, 230, 250, 60, "Fix generation", "conflicts, prompt, model", cls="dg-hl-2")
    d.arrow("bad", "q1")
    d.arrow("q1", "fix1", label="no")
    d.arrow("q1", "q2", "b", "t", label="yes")
    d.arrow("q2", "fix2", label="no")
    d.arrow("q2", "fix3", "b", "t", label="yes")
    return d, PACK + "rag.html", "debug", ("after-p", 0), \
        "Walk the pipeline backward. Every fix becomes a new case in the eval set."


def mcp():
    d = Diagram("ig-mcp", 760, 276, "MCP host, clients and servers",
                "The host is the AI app. It holds the model and one MCP client per server. Each client talks JSON-RPC to one server, "
                "over stdio for a local server or Streamable HTTP for a remote one. Each server wraps one outside system and exposes "
                "tools, resources and prompts.")
    d.group(20, 16, 300, 244, "HOST (THE AI APP)")
    d.box("model", 36, 108, 120, 60, "Model", "picks tools", cls="dg-hl")
    d.box("ca", 190, 56, 114, 60, "Client A", "one per server")
    d.box("cb", 190, 168, 114, 60, "Client B", "one per server")
    d.box("sa", 420, 56, 170, 60, "GitHub server", "tools, resources", cls="dg-hl-2")
    d.box("sb", 420, 168, 170, 60, "Database server", "tools, prompts", cls="dg-hl-2")
    d.box("xa", 630, 56, 114, 60, "GitHub API")
    d.box("xb", 630, 168, 114, 60, "Database")
    d.arrow("model", "ca", offa=-12); d.arrow("model", "cb", offa=12)
    d.arrow("ca", "sa", both=True, label="JSON-RPC")
    d.arrow("cb", "sb", both=True, label="stdio or HTTP")
    d.arrow("sa", "xa"); d.arrow("sb", "xb")
    return d, PACK + "agents-mcp.html", "mcp", ("after-p", 0), \
        "One client per server. The host owns the model, the user's consent and the security policy."


def grpo():
    d = Diagram("ig-grpo", 760, 344, "One GRPO step",
                "For one prompt, the policy samples a group of four answers. A checker gives rewards 1, 0, 1, 0. "
                "Each reward is compared with the group mean and standard deviation, giving advantages plus one, minus one, plus one, minus one. "
                "The policy is updated with a clipped ratio and a KL penalty, and the loop repeats.")
    d.box("prompt", 20, 130, 120, 60, "Prompt", "one question")
    d.box("pol", 176, 130, 130, 60, "Policy", "sample G = 4", cls="dg-hl")
    for i, (r, cls) in enumerate([(1, "dg-hl-2"), (0, "dg-hl-3"), (1, "dg-hl-2"), (0, "dg-hl-3")]):
        d.box(f"a{i}", 360, 16 + i * 64, 150, 52, f"Answer {i + 1}", f"reward {r}", cls=cls)
    d.box("adv", 560, 116, 184, 88, "Compare to group", ["mean 0.5, std 0.5", "A = +1, -1, +1, -1"])
    d.box("upd", 560, 268, 184, 60, "Update policy", "clipped ratio + KL")
    d.arrow("prompt", "pol")
    for i in range(4):
        d.arrow("pol", f"a{i}")
        d.arrow(f"a{i}", "adv", offb=(i - 1.5) * 12)
    d.arrow("adv", "upd", "b", "t")
    d.arrow("upd", "pol", "l", "b", hl=True, label="next step")
    return d, PACK + "post-training.html", "grpo", ("after-p", 0), \
        "No value model: the group itself is the baseline. If all four rewards are equal, every advantage is zero."


def eval_loop():
    d = Diagram("ig-eval-loop", 760, 264, "The eval loop",
                "Collect real inputs, read outputs and label failure types, pick a check for each type, change one thing, "
                "run the evals and gate the release, then ship and monitor. New production failures go back into the collected set.")
    row1 = [("collect", "Collect inputs", "logs, tickets, experts"), ("read", "Read outputs", "label failure types"),
            ("checks", "Pick checks", "code, judge, people")]
    row2 = [("monitor", "Ship and monitor", "traces, feedback"), ("gate", "Run evals, gate", "per slice, error bars"),
            ("change", "Change one thing", "prompt, model, index")]
    for i, (bid, t, s) in enumerate(row1):
        d.box(bid, 20 + i * 260, 40, 200, 60, t, s)
    for i, (bid, t, s) in enumerate(row2):
        d.box(bid, 20 + i * 260, 176, 200, 60, t, s, cls="dg-hl" if bid == "gate" else "dg-box")
    d.arrow("collect", "read"); d.arrow("read", "checks")
    d.arrow("checks", "change", "b", "t")
    d.arrow("change", "gate", "l", "r"); d.arrow("gate", "monitor", "l", "r")
    d.arrow("monitor", "collect", "t", "b", hl=True, label="new failures")
    return d, PACK + "evaluation.html", "loop", ("after-p", 0), \
        "Evaluation never finishes: production failures keep feeding the golden set."


def serving():
    d = Diagram("ig-serving", 760, 300, "Inside an LLM server",
                "Requests enter a scheduler that does continuous batching and admits requests while KV cache space is free. "
                "Prefill reads the whole prompt in one compute-bound pass, writes keys and values to the paged KV cache, and makes the first token. "
                "Decode then makes one token per step, memory bound, and streams tokens to the user. Shared prefixes reuse cached blocks.")
    d.box("req", 20, 40, 120, 60, "Requests", "prompts arrive")
    d.box("sched", 186, 35, 190, 70, "Scheduler", ["continuous batching", "admit if KV space"])
    d.box("prefill", 410, 40, 140, 60, "Prefill", "compute bound", cls="dg-hl")
    d.box("decode", 410, 196, 140, 60, "Decode", "memory bound", cls="dg-hl")
    d.box("kv", 596, 110, 160, 76, "Paged KV cache", ["fixed blocks", "shared prefixes"], cls="dg-hl-2")
    d.box("out", 186, 196, 190, 60, "Token stream", "TTFT, then TPOT")
    d.arrow("req", "sched"); d.arrow("sched", "prefill")
    d.arrow("prefill", "decode", "b", "t", label="first token")
    d.arrow("prefill", "kv", "r", "t", label="write K, V")
    d.arrow("decode", "kv", "r", "b", both=True, label="read + append")
    d.arrow("decode", "out", "l", "r", hl=True)
    return d, PACK + "inference-serving.html", "phases", ("after-p", 0), \
        "Prefill sets time to first token. Decode sets the time per output token."


def sysdesign():
    d = Diagram("ig-sysdesign", 760, 340, "Reference architecture for a GenAI product",
                "The user calls a gateway for login and rate limits. The orchestrator builds prompts, runs the agent loop and validates output. "
                "It calls retrieval with permission filters, scoped tools, and a model router with caching and fallbacks. "
                "Guardrails check input and output, and traces feed monitoring and evals.")
    d.box("user", 20, 140, 110, 60, "User", "app or chat")
    d.box("gw", 166, 140, 140, 60, "Gateway", "auth, limits")
    d.box("orch", 346, 128, 180, 84, "Orchestrator", ["prompt, agent loop", "validate output"], cls="dg-hl")
    d.box("ret", 584, 20, 160, 60, "Retrieval", "hybrid + ACL", cls="dg-hl-2")
    d.box("tools", 584, 140, 160, 60, "Tools", "scoped APIs")
    d.box("router", 584, 260, 160, 60, "Model router", "cache, fallback")
    d.box("guard", 346, 260, 180, 60, "Guardrails", "input, output checks")
    d.box("obs", 20, 260, 266, 60, "Traces and evals", "cost, latency, quality")
    d.arrow("user", "gw", both=True)
    d.arrow("gw", "orch", both=True)
    d.arrow("orch", "ret", "t", "l")
    d.arrow("orch", "tools")
    d.arrow("orch", "router", "r", "l", offa=24, pts=[(526, 194), (555, 194), (555, 290), (584, 290)])
    d.arrow("orch", "guard", "b", "t", both=True)
    d.arrow("guard", "obs", "l", "r", label="logs")
    return d, PACK + "system-design.html", "reference", ("after-p", 0), \
        "Permissions live in retrieval and tools, never in the prompt. Every step is traced so it can be evaluated."


def guard_layers():
    d = Diagram("ig-guard-layers", 760, 372, "Where guardrails sit around an LLM app",
                "User messages and retrieved web pages or files are both untrusted. They pass input checks: an injection scan, "
                "PII and length checks, and rate limits. The model then either answers, which goes through output checks "
                "(schema, policy, PII and links) before the user sees it, or asks for a tool call. Tool calls pass an action "
                "policy written in code, using the signed-in user's permissions, limits and human approval, before they "
                "reach tools and data.")
    d.box("user", 20, 56, 140, 60, "User message", "untrusted")
    d.box("docs", 20, 196, 140, 60, "Pages, files", "untrusted too")
    d.box("inp", 200, 40, 150, 232, "Input checks", ["injection scan", "PII, length", "rate limits"])
    d.box("model", 380, 126, 140, 60, "Model", "answer or tool call", cls="dg-hl")
    d.box("out", 560, 40, 180, 60, "Output checks", "schema, policy, links")
    d.box("act", 560, 212, 180, 60, "Action policy", "in code, per user", cls="dg-hl-2")
    d.box("tools", 560, 300, 180, 56, "Tools and data", "this user's data only")
    d.arrow("user", "inp"); d.arrow("docs", "inp")
    d.arrow("inp", "model")
    d.arrow("model", "out", "t", "l", pts=[(450, 126), (450, 70), (560, 70)])
    d.arrow("model", "act", "b", "l", pts=[(450, 186), (450, 242), (560, 242)], hl=True)
    d.arrow("act", "tools", "b", "t")
    d.note(650, 124, "then the reply")
    return d, PACK + "llmops-guardrails-security.html", "injection", ("after-p", 0), \
        "Prompt and classifier checks can be talked around. The action policy in code cannot, so it carries the most weight."


def leakage():
    d = Diagram("ig-leakage", 760, 300, "Split first, then fit everything on the training part",
                "All data is split first, by time or by group when rows are related. Only the training part is used to fit "
                "the scaler, the encoders, feature selection and the model. The validation part is used to tune settings "
                "and pick the threshold. The test part is scored once at the end.")
    d.box("all", 20, 120, 130, 60, "All data", "rows with labels")
    d.box("split", 190, 120, 160, 60, "Split first", "by time or group", cls="dg-hl")
    d.box("train", 400, 30, 160, 60, "Train part", "fit scaler, encoders")
    d.box("val", 400, 120, 160, 60, "Validation", "tune, pick threshold")
    d.box("test", 400, 210, 160, 60, "Test", "score once, at the end", cls="dg-hl-3")
    d.box("model", 600, 30, 140, 60, "Model", "fit on train only", cls="dg-hl-2")
    d.arrow("all", "split")
    d.arrow("split", "train", offb=0)
    d.arrow("split", "val")
    d.arrow("split", "test")
    d.arrow("train", "model")
    d.arrow("model", "val", "b", "r", label="score")
    return d, PACK + "classic-ml.html", "workflow", ("after-p", 1), \
        "Anything that learns from data (a scaler, an imputer, target encoding, feature selection) must see only the training part, or the validation score is too good to be true."


def dsa_picker():
    rows = [("top", "Top k, kth, merge sorted", "a stream, k much smaller than n", "heap", "Heap", "n log k"),
            ("win", "Longest run, last 60 seconds", "at most N per minute", "win2", "Sliding window", "deque, n"),
            ("ivl", "Overlapping, free time", "how many at once", "ivl2", "Sort, then sweep", "n log n"),
            ("lru", "get and put in O(1)", "evict the oldest", "lru2", "Hash map + list", "O(1) each"),
            ("dep", "Depends on, order the steps", "detect a cycle", "dep2", "Topological sort", "V + E"),
            ("bin", "As of time t, sorted", "smallest X that works", "bin2", "Binary search", "log n")]
    d = Diagram("ig-dsa-picker", 760, 452, "Pick the DSA pattern from the signal",
                "Six common signals and the pattern each one points to. Top k, kth largest or merging sorted lists: a heap. "
                "Longest run or a time window such as the last 60 seconds: a sliding window. Overlapping ranges: sort, then sweep. "
                "Get and put in constant time with eviction: a hash map plus a linked list. Dependencies between steps: "
                "topological sort. A value as of a time, or the smallest X that works: binary search.")
    for i, (a, t, sub, b, t2, sub2) in enumerate(rows):
        y = 20 + i * 72
        d.box(a, 20, y, 360, 56, t, sub)
        d.box(b, 500, y, 240, 56, t2, sub2, cls="dg-hl" if i in (0, 3) else "dg-box")
        d.arrow(a, b)
    return d, PACK + "dsa-patterns.html", "picker", ("after-p", 0), \
        "Hear the phrase, name the structure, say the cost. The two highlighted patterns are the most reported for AI companies."


def star():
    d = Diagram("ig-star", 760, 290, "A STAR story and where the time goes",
                "Situation and Task take about 10% of the time each, Action about 60% and Result about 20%. "
                "End with a one-line lesson. After about two minutes, stop: the follow-up questions carry most of the score.")
    parts = [("s", 20, 120, "Situation", "10%: context"), ("t", 160, 120, "Task", "10%: the goal"),
             ("a", 300, 250, "Action", "60%: what I did and why"), ("r", 570, 170, "Result", "20%: the number")]
    for bid, x, w, t, sub in parts:
        d.box(bid, x, 40, w, 64, t, sub, cls="dg-hl" if bid == "a" else "dg-box")
    d.arrow("s", "t"); d.arrow("t", "a"); d.arrow("a", "r")
    d.box("l", 570, 176, 170, 60, "Lesson", "what I do now")
    d.box("f", 300, 176, 250, 60, "Stop, then follow-ups", "\u201cWhat did you do?\u201d")
    d.arrow("r", "l", "b", "t")
    d.arrow("l", "f", "l", "r", hl=True)
    return d, PACK + "behavioral.html", "star", ("after-p", 1), \
        "Spend most of the story on your own actions, then stop and let the interviewer dig."


def deep_dive():
    d = Diagram("ig-deep-dive", 760, 300, "The project deep dive hour",
                "A short walkthrough of 5 to 7 minutes: why and the result, the architecture, your part, and the hard decision. "
                "Then 30 to 45 minutes of follow-ups on constraints, the hardest part, team and time, impact, how you know it works, "
                "what you would remove, and what you would redo.")
    steps = [("why", "Why + result", "1 min"), ("arch", "Architecture", "2 min, one diagram"),
             ("mine", "Your part", "1 min, team, time"), ("dec", "Hard decision", "2 min, options, cost")]
    for i, (bid, t, sub) in enumerate(steps):
        d.box(bid, 20 + i * 186, 40, 162, 64, t, sub)
    for a, b in zip(steps, steps[1:]):
        d.arrow(a[0], b[0])
    d.box("fu", 20, 176, 720, 76, "Follow-ups, 30 to 45 minutes: where the round is decided",
          "constraints, hardest part, team, impact, proof, what to remove, what to redo", cls="dg-hl")
    d.arrow("dec", "fu", "b", "t", hl=True)
    return d, PACK + "project-deep-dive.html", "walkthrough", ("after-p", 0), \
        "The walkthrough is short on purpose: the follow-ups decide the round."


DIAGRAMS = [loop, rag_debug, mcp, grpo, eval_loop, serving, sysdesign, guard_layers, leakage, dsa_picker, star, deep_dive]


def main():
    check = "--check" in sys.argv
    bad, stale = 0, []
    for fn in DIAGRAMS:
        d, page, section, how, caption = fn()
        errs = d.check()
        for e in errs:
            print(f"LAYOUT {d.name}: {e}")
        bad += len(errs)
        path = ROOT / page
        text = path.read_text(encoding="utf-8")
        new = place(text, d.name, section, how, figure(d.name, d.svg(), caption))
        if new != text:
            stale.append(page)
            if not check and not errs:
                path.write_text(new, encoding="utf-8")
    if check:
        for s in stale:
            print("stale diagram in", s)
    print(f"{len(DIAGRAMS)} interview diagrams, {bad} layout problem(s), {len(stale)} page(s) {'stale' if check else 'updated'}")
    return 1 if bad or (check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())
