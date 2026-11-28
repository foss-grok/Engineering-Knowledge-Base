"""Diagrams for the AI Engineer pages. See scripts/diagram_core.py."""
import math
import random

from diagram_core import Diagram, sequence, text_w  # noqa: F401

DIAGRAMS = []

AI = "AI Engineer/learn/"
FA = AI + "Foundations-and-Architecture/"


def function_calling():
    d = sequence("function-calling", "One round of function calling",
                 "1. Your runtime sends the system prompt, the tool list and the user message to the model. The model reads it and "
                 "decides it needs data. 2. The model answers with a tool call: get_order with order_id A17. 3. Your runtime checks "
                 "the call and runs get_order. The result says delivered, amount 499. 4. The runtime sends everything so far plus "
                 "the result. The model reads the result. 5. The model sends a plain answer: Your order A17 was delivered. "
                 "A plain answer means the loop stops.",
                 [("rt", "Your runtime", "your code"), ("m", "Model", "the LLM")],
                 [("msg", "rt", "m", "1. system prompt + tool list + user message"),
                  ("act", "m", "reads it, decides it needs data", "l"),
                  ("msg", "m", "rt", "2. call get_order({\"order_id\": \"A17\"})"),
                  ("act", "rt", "3. check the call, run get_order(\"A17\")", "r"),
                  ("act", "rt", "result: {\"status\": \"delivered\", \"amount\": 499}", "r"),
                  ("msg", "rt", "m", "4. everything so far + the result"),
                  ("act", "m", "reads the result", "l"),
                  ("msg", "m", "rt", "5. \"Your order A17 was delivered.\"", {"hl": True}),
                  ("act", "rt", "a plain answer, so the loop stops", "r")],
                 W=760, gaps=[150, 610])
    return d, AI + "Agents-and-Protocols/ai-engineering-agents.html", "function-calling", ("pre-has", "your runtime"), \
        "The model never runs the tool. It only asks. Your code runs it and sends the result back."


def decoding_loop():
    d = Diagram("decode-loop", 800, 410, "How a model generates text, one token at a time",
                "The prompt tokens go into the model. The model gives one score, a logit, for every token in the vocabulary, "
                "for example 128,000 numbers. The decoder applies penalties, then temperature, then a filter such as top-k, top-p "
                "or min-p, then an optional grammar mask. It picks one token, the most likely or a random draw. If it is a stop "
                "token or max_tokens is reached, generation is done. If not, the token is appended to the input and the model runs again.")
    d.box("p", 16, 24, 150, 56, "Prompt tokens")
    d.box("m", 236, 24, 130, 56, "Model", cls="dg-hl")
    d.box("lg", 586, 16, 200, 72, "Logits", ["one score per token,", "e.g. 128,000 numbers"])
    d.arrow("p", "m")
    d.arrow("m", "lg")
    d.box("g", 16, 140, 180, 56, "Grammar mask", "optional", cls="dg-box-2")
    d.box("f", 226, 140, 160, 56, "Filter", "top-k, top-p, min-p")
    d.box("t", 416, 140, 160, 56, "Temperature", "divide by T")
    d.box("pen", 606, 140, 160, 56, "Penalties", "repeats, frequency")
    d.arrow("lg", "pen", "b", "t")
    d.arrow("pen", "t", "l", "r")
    d.arrow("t", "f", "l", "r")
    d.arrow("f", "g", "l", "r")
    d.box("pick", 16, 264, 180, 56, "Pick ONE token", "most likely, or a draw", cls="dg-hl-2")
    d.box("q", 270, 264, 260, 56, "Stop token or max_tokens?")
    d.box("done", 330, 360, 140, 40, "Done", cls="dg-hl")
    d.arrow("g", "pick", "b", "t")
    d.arrow("pick", "q")
    d.arrow("q", "done", "b", "t", label="yes")
    d.arrow("q", "m", pts=[(530, 292), (790, 292), (790, 6), (301, 6), (301, 24)], label="no: append it, run again", lpos=(660, 292))
    return d, FA + "ai-engineering-decoding-sampling.html", "loop", ("pre-has", "one score (logit) per vocabulary token"), \
        "Every setting in this guide changes the decoder step. The model itself is the same for all of them."


def decoding_order():
    d = Diagram("decode-order", 880, 208, "The order of the decoding steps",
                "Logits, then 1 penalties for repetition, frequency and presence, then 2 the grammar mask if you asked for "
                "structured output, then 3 temperature, divide by T, then 4 top-k, 5 top-p and 6 min-p, each removing tokens, "
                "then 7 softmax over what is left and one random draw, or argmax if greedy.")
    top = [("lg", "Logits", "raw scores", "dg-box"), ("s1", "1. Penalties", "repeat, frequency, presence", "dg-box"),
           ("s2", "2. Grammar mask", "only for structured output", "dg-box-2"), ("s3", "3. Temperature", "divide by T", "dg-box")]
    bot = [("s7", "7. Softmax + draw", "or argmax if greedy", "dg-hl"), ("s6", "6. min-p", "removes tokens", "dg-box"),
           ("s5", "5. top-p", "removes tokens", "dg-box"), ("s4", "4. top-k", "removes tokens", "dg-box")]
    for k, (b, t, s, c) in enumerate(top):
        d.box(b, 16 + 216 * k, 16, 200, 56, t, s, cls=c)
    for k, (b, t, s, c) in enumerate(bot):
        d.box(b, 16 + 216 * k, 136, 200, 56, t, s, cls=c)
    for a, b in (("lg", "s1"), ("s1", "s2"), ("s2", "s3")):
        d.arrow(a, b)
    d.arrow("s3", "s4", "b", "t")
    for a, b in (("s4", "s5"), ("s5", "s6"), ("s6", "s7")):
        d.arrow(a, b, "l", "r")
    return d, FA + "ai-engineering-decoding-sampling.html", "order", ("pre-has", "grammar mask, if you asked"), \
        "Order matters: temperature changes the scores before top-p decides which tokens to keep."


def transformer():
    d = Diagram("transformer", 760, 684, "The original encoder-decoder transformer",
                "Left: the input sequence goes through token embedding plus position encoding, then the encoder, repeated N times. "
                "Each encoder layer has multi-head self-attention, add and norm, feed-forward, add and norm. Right: the output "
                "sequence, shifted right, goes through token embedding plus position encoding, then the decoder, repeated N times. "
                "Each decoder layer has masked multi-head self-attention, add and norm, cross-attention, add and norm, "
                "feed-forward, add and norm. Cross-attention takes queries from the decoder and keys and values from the encoder "
                "output. The decoder output goes through a linear layer and softmax to give probabilities for the next token.")
    d.box("ein", 84, 16, 236, 40, "Input sequence", cls="dg-box-2")
    d.box("eemb", 84, 76, 236, 40, "Embedding + position")
    d.group(24, 140, 312, 268, "ENCODER, x N")
    enc = [("e1", "Multi-head self-attention", "dg-hl"), ("e2", "Add & Norm", "dg-box"),
           ("e3", "Feed-forward", "dg-hl-2"), ("e4", "Add & Norm", "dg-box")]
    for k, (b, t, c) in enumerate(enc):
        d.box(b, 84, 176 + 56 * k, 236, 40, t, cls=c)
    d.box("din", 440, 16, 236, 40, "Output, shifted right", cls="dg-box-2")
    d.box("demb", 440, 76, 236, 40, "Embedding + position")
    d.group(424, 140, 312, 400, "DECODER, x N", align="right")
    d.box("d1", 440, 176, 236, 40, "Masked self-attention", cls="dg-hl")
    d.box("d2", 440, 232, 236, 40, "Add & Norm")
    d.box("d3", 440, 288, 236, 68, "Cross-attention", ["Q from the decoder,", "K and V from the encoder"], cls="dg-hl")
    d.box("d4", 440, 372, 236, 40, "Add & Norm")
    d.box("d5", 440, 428, 236, 40, "Feed-forward", cls="dg-hl-2")
    d.box("d6", 440, 484, 236, 40, "Add & Norm")
    d.box("lin", 440, 568, 236, 40, "Linear + softmax")
    d.box("out", 440, 628, 236, 40, "Next-token probabilities", cls="dg-hl")
    chain = ["ein", "eemb", "e1", "e2", "e3", "e4"]
    for a, b in zip(chain, chain[1:]):
        d.arrow(a, b, "b", "t")
    chain = ["din", "demb", "d1", "d2", "d3", "d4", "d5", "d6", "lin", "out"]
    for a, b in zip(chain, chain[1:]):
        d.arrow(a, b, "b", "t")
    d.arrow("e4", "d3", "r", "l", hl=True, label="K, V", lpos=(380, 340))
    return d, FA + "ai-engineering-llms.html", "sec10", ("pre-has", "OUTPUT SEQUENCE (shifted right)"), \
        "The encoder reads the whole input at once. The decoder writes one token at a time and looks back at the encoder through cross-attention."


def causal_seq():
    d = Diagram("decoder-only-seq", 760, 150, "Prompt and response as one sequence",
                "In a decoder-only model, the prompt tokens and the response tokens form one long sequence. "
                "All tokens attend causally, left to right, over the whole thing: each token sees itself and the tokens before it.")
    d.note(190, 26, "prompt tokens", cls="dg-n")
    d.note(530, 26, "response tokens", cls="dg-n")
    cells = [(f"p{k}", 85, w, (), "dg-box") for k, w in enumerate(["What", "is", "2 + 2", "?"])]
    cells += [(f"r{k}", 85, w, (), "dg-hl") for k, w in enumerate(["It", "is", "4", "."])]
    d.strip("seq", 40, 40, cells, 44)
    d.arrow("s0", "s1", pts=[(40, 116), (720, 116)], label="each token sees only itself and the tokens before it")
    return d, FA + "ai-engineering-llms.html", "sec11", ("pre-has", "all attend causally"), \
        "There is no separate source and target. It is one sequence and one causal mask."


def forest():
    d = Diagram("random-forest", 850, 316, "How a random forest makes a prediction",
                "The training rows are sampled T times, with replacement. Each sample trains its own tree: deep, not pruned, "
                "and using a random subset of features at every split. The trees vote, or their outputs are averaged, "
                "to give the prediction.")
    d.box("rows", 16, 120, 140, 56, "Training rows")
    names = [("1", "Sample 1", "Tree 1"), ("2", "Sample 2", "Tree 2"), ("d", "...", "..."), ("t", "Sample T", "Tree T")]
    for k, (i, s, t) in enumerate(names):
        c = "dg-box-2" if i == "d" else "dg-box"
        d.box(f"s{i}", 210, 16 + 68 * k, 120, 50, s, cls=c)
        d.box(f"t{i}", 390, 16 + 68 * k, 110, 50, t, cls="dg-box-2" if i == "d" else "dg-hl-2")
        d.arrow("rows", f"s{i}", "r", "l")
        d.arrow(f"s{i}", f"t{i}")
        d.arrow(f"t{i}", "vote", "r", "l")
    d.box("vote", 570, 120, 120, 56, "Vote", "or average", cls="dg-hl")
    d.box("pred", 724, 120, 110, 56, "Prediction")
    d.arrow("vote", "pred")
    d.note(420, 300, "Each tree: deep, no pruning, a random subset of features at every split.")
    return d, FA + "ai-engineering-trees-ensembles.html", "forest", ("pre-has", "sample 1"), \
        "Each tree sees different rows and features, so their mistakes differ, and the vote cancels many of them out."


def _axes(d, x0, y0, x1, y1, xl, yl):
    d.arrow("ax0", "ax1", pts=[(x0, y0), (x1, y0)])
    d.arrow("ay0", "ay1", pts=[(x0, y0), (x0, y1)])
    d.note(x1, y0 + 40, xl, anchor="end")
    d.note(x0 + 10, y1 + 6, yl, anchor="start", cls="dg-n")


def overfit():
    d = Diagram("overfit-curve", 840, 300, "Training error and validation error as the model grows",
                "As model complexity grows, training error keeps falling. Validation error falls at first, reaches its lowest "
                "point, then rises again. The left side is underfitting, the lowest point is just right, and the right side "
                "is overfitting.")
    x0, y0 = 70, 240
    _axes(d, x0, y0, 730, 24, "model complexity", "error")

    def tr(t):
        return 0.08 + 0.85 * math.exp(-3.2 * t)

    def va(t):
        return tr(t) + 0.05 + 0.8 * t ** 2.5

    def px(t, v):
        return (90 + t * 600, y0 - 6 - v * 200)
    ts = [i / 40 for i in range(41)]
    d.poly([px(t, tr(t)) for t in ts], cls="dg-plot")
    d.poly([px(t, va(t)) for t in ts], cls="dg-plot-2")
    tb = min(ts, key=va)
    bx, by = px(tb, va(tb))
    d.dot(bx, by, cls="dg-dot-2")
    d.note(bx, by - 18, "best: lowest validation error", cls="dg-n")
    d.note(704, 46, "validation error", anchor="start")
    d.note(704, 210, "training error", anchor="start")
    d.note(160, 262, "underfit")
    d.note(bx, 262, "just right")
    d.note(620, 262, "overfit")
    return d, FA + "ai-engineering-classical-ml.html", "splits", ("pre-has", "validation error"), \
        "Pick the model at the bottom of the validation curve, not the training curve."


def elbow():
    d = Diagram("elbow-k", 760, 300, "Choosing k with the elbow method",
                "Inertia for k from 1 to 7: about 44 thousand at k 1, 18 thousand at k 2, 5 thousand at k 3, and about "
                "1 thousand at k 4. After k 4 the curve is nearly flat. The bend, the elbow, is at k equals 4.")
    x0, y0 = 90, 236
    _axes(d, x0, y0, 730, 20, "k (number of clusters)", "inertia")
    vals = [44, 18, 5, 1.2, 1.0, 0.85, 0.75]
    pts = [(130 + 95 * k, y0 - 12 - v / 44 * 190) for k, v in enumerate(vals)]
    d.poly(pts)
    for k, (x, y) in enumerate(pts):
        d.dot(x, y, cls="dg-dot-2" if k == 3 else "dg-dot")
        d.note(x, y0 + 20, str(k + 1))
    for v in (44, 18, 5):
        d.note(x0 - 10, y0 - 12 - v / 44 * 190 + 4, f"{v}k", anchor="end")
    ex, ey = pts[3]
    d.note(ex + 10, ey - 26, "elbow at k = 4, then nearly flat", anchor="start", cls="dg-n")
    return d, FA + "ai-engineering-unsupervised-learning.html", "choose-k", ("pre-has", "elbow at k = 4"), \
        "Adding clusters after the elbow barely lowers inertia, so k = 4 is a good choice here."


def pca():
    d = Diagram("pca-cloud", 800, 300, "What the principal components of a 2D cloud are",
                "A cloud of points that is long and thin, tilted upward. PC1 runs along its length. PC2 is short and runs across "
                "it. Keeping only PC1 turns each 2D point into one number and loses only the small sideways wiggle.")
    x0, y0 = 40, 250
    _axes(d, x0, y0, 470, 20, "x", "y")
    rnd = random.Random(7)
    cx, cy = 250, 145
    ux, uy = math.cos(math.radians(-30)), math.sin(math.radians(-30))
    for _ in range(46):
        t = rnd.uniform(-160, 160)
        s = rnd.gauss(0, 12)
        d.dot(cx + t * ux - s * uy, cy + t * uy + s * ux, r=3.2)
    d.arrow("pc1a", "pc1b", hl=True, pts=[(cx, cy), (cx + 190 * ux, cy + 190 * uy)])
    d.arrow("pc2a", "pc2b", hl=True, pts=[(cx, cy), (cx - 46 * uy, cy + 46 * ux)])
    d.note(cx + 196 * ux + 6, cy + 196 * uy - 6, "PC1", anchor="start", cls="dg-n")
    d.note(cx - 52 * uy + 8, cy + 52 * ux + 12, "PC2 (short)", anchor="start", cls="dg-n")
    for k, line in enumerate(["The cloud is long and thin.", "PC1 runs along its length.", "PC2 runs across it.",
                              "Keeping only PC1 turns each 2D", "point into one number. It loses", "only the small sideways wiggle."]):
        d.note(530, 70 + 26 * k, line, anchor="start")
    return d, FA + "ai-engineering-unsupervised-learning.html", "pca", ("pre-has", "PC1 runs along"), \
        "PCA finds the directions where the data spreads the most, then keeps only the top few."


DIAGRAMS = [function_calling, decoding_loop, decoding_order, transformer, causal_seq, forest, overfit, elbow, pca]


def kmeans_points():
    d = Diagram("kmeans-points", 660, 300, "The six points for the k-means example",
                "Six points on a grid. A at 1,1, B at 2,1 and C at 1,2 sit near the bottom left. D at 8,8, E at 9,8 and "
                "F at 8,9 sit near the top right.")
    x0, y0 = 60, 270

    def P(x, y):
        return x0 + 60 * x, y0 - 24 * y
    d.arrow("ax0", "ax1", pts=[(x0, y0), (640, y0)])
    d.arrow("ay0", "ay1", pts=[(x0, y0), (x0, 20)])
    d.note(640, y0 - 10, "x", anchor="end")
    d.note(x0 + 10, 30, "y", anchor="start", cls="dg-n")
    pts = [("A", 1, 1), ("B", 2, 1), ("C", 1, 2), ("D", 8, 8), ("E", 9, 8), ("F", 8, 9)]
    for name, x, y in pts:
        px, py = P(x, y)
        d.dot(px, py, cls="dg-dot" if x < 5 else "dg-dot-2")
        d.note(px + 10, py - 6, f"{name}({x},{y})", anchor="start", cls="dg-n")
    for v in (1, 2, 8, 9):
        d.note(P(v, 0)[0], y0 + 20, str(v))
        d.note(x0 - 10, P(0, v)[1] + 4, str(v), anchor="end")
    return d, FA + "ai-engineering-unsupervised-learning.html", "kmeans", ("pre-has", "F(8,9)"), \
        "Two clear groups: A, B and C near the bottom left, and D, E and F near the top right."


def three_ways():
    d = Diagram("test-time-compute", 900, 404, "Three ways to spend more compute at answer time",
                "1, sequential: think longer in one chain: question, then step, step, check, oops back up, step, check, then "
                "the answer. 2, parallel: many independent tries, try 1 gives 42, try 2 gives 41, try 3 gives 42, then pick one "
                "by majority vote or the best verifier score. 3, search: grow partial solutions step by step and keep only the "
                "promising ones: step 1 options a, b and c, score each, keep the best 2, step 2 options from each, score, "
                "keep the best 2, and so on to the answer.")
    d.note(16, 26, "1. SEQUENTIAL: think longer in one chain", anchor="start", cls="dg-n")
    d.box("q1", 16, 40, 110, 44, "Question")
    cells = [("c1", 70, "step"), ("c2", 70, "step"), ("c3", 76, "check"), ("c4", 140, "oops, back up"),
             ("c5", 70, "step"), ("c6", 76, "check")]
    d.strip("chain", 166, 40, [(b, w, t, (), "dg-hl-3" if b == "c4" else "dg-box-2") for b, w, t in cells], 44)
    d.box("a1", 698, 40, 110, 44, "Answer", cls="dg-hl")
    d.arrow("q1", "c1")
    d.arrow("c6", "a1")
    d.note(16, 126, "2. PARALLEL: many independent tries, then pick one", anchor="start", cls="dg-n")
    d.box("q2", 16, 190, 110, 44, "Question")
    for k, ans in enumerate(("42", "41", "42")):
        y = 140 + 52 * k
        d.box(f"t{k}", 196, y, 110, 40, f"Try {k + 1}", cls="dg-box-2")
        d.box(f"r{k}", 356, y, 120, 40, f"answer {ans}")
        d.arrow("q2", f"t{k}")
        d.arrow(f"t{k}", f"r{k}")
        d.arrow(f"r{k}", "pk")
    d.box("pk", 546, 178, 262, 68, "Pick one", ["majority vote, or", "best verifier score"], cls="dg-hl")
    d.note(16, 316, "3. SEARCH: grow partial answers step by step, keep only the promising ones", anchor="start", cls="dg-n")
    row = [("q3", 100, "Question", (), "dg-box"), ("s1", 136, "Step 1", "options a, b, c", "dg-box-2"),
           ("k1", 120, "Score each", "keep best 2", "dg-hl-2"), ("s2", 140, "Step 2", "options from each", "dg-box-2"),
           ("k2", 120, "Score", "keep best 2", "dg-hl-2"), ("a3", 130, "Answer", "after more steps", "dg-hl")]
    x = 16
    for b, w, t, sub, c in row:
        d.box(b, x, 330, w, 56, t, sub, cls=c)
        x += w + 26
    for a, b in zip([r[0] for r in row], [r[0] for r in row][1:]):
        d.arrow(a, b)
    return d, AI + "Inference-Deployment-Operations/ai-engineering-reasoning-test-time-compute.html", "three-ways", \
        ("pre-has", "SEQUENTIAL: think longer"), \
        "All three trade more compute at answer time for better answers. They can also be combined."


DIAGRAMS += [kmeans_points, three_ways]
