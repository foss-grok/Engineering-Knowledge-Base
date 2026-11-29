#!/usr/bin/env python3
"""Check the math on every page.

Formulas on this site are typeset by KaTeX (self-hosted in assets/katex/, run by
assets/math.js). Authors write inline math as \\( ... \\) and display math as
\\[ ... \\] in the page HTML. This check fails when:

  1. a formula is inside a <blockquote>, <pre> or <code> (math must be typeset,
     not shown as a quote or as code). Inside <pre>/<code> it looks for LaTeX
     commands, math delimiters, and math symbols such as Greek letters, sums,
     roots and superscript digits. Text diagrams drawn with box-drawing
     characters are left to scripts/diagrams.py. A <pre> or <code> that is genuine code with
     such a symbol in it (for example a Python comment) can opt out with
     data-math="code".
  2. a delimiter is left unbalanced, or a "$$" is left in the text, so it would
     show up raw on the page after rendering.
  3. plain-text pseudo-math such as "x^2", "sqrt(" or a sum sign sits in a
     sentence instead of being written as a formula.
  4. KaTeX cannot render a formula (the browser would show a red .katex-error).
     This step typesets every formula with Node.js and the site's own KaTeX
     build, so it needs `node` on the PATH.
  5. a page with math does not load assets/math.js (run scripts/apply-layout.py).

Usage: python3 scripts/check-math.py
"""
import json
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LATEX_CMD = re.compile(r"\\(frac|sum|prod|sqrt|mathbb|mathcal|mathrm|operatorname|text|cdot|times|alpha|beta|gamma|"
                       r"delta|theta|lambda|sigma|mu|pi|phi|epsilon|varepsilon|nabla|partial|infty|leq?|geq?|approx|"
                       r"mid|log|exp|left|right|begin|end|hat|bar|top)\b")
DELIMS = re.compile(r"\\\(|\\\)|\\\[|\\\]")
GREEK = "αβγδεζηθικλμνξπρστυφχψωΓΔΘΛΞΠΣΦΨΩ"
MATH_SYMBOLS = re.compile("[" + GREEK + "∑∏√∫∂∇∈∉≤≥≠≈∝∞‖⊗⊙²³⁴⁻ⁿᵀᵢⱼ₀₁₂₃]")
# pseudo-math in code or prose: x^2, 2^(n-1), K^T, sqrt(, x_{t}. Inside a <pre> the
# "x_{" form is skipped because Python f-strings such as f"user_{id}" use it.
PSEUDO = re.compile(r"[\w)\]]\^[\w({]|(?<![.\w])sqrt\(|\w_\{")
PSEUDO_PRE = re.compile(r"[\w)\]]\^[\w({]|(?<![.\w])sqrt\(")
# text diagrams (box-drawing characters) are checked by scripts/diagrams.py, not here
BOX_DRAWING = re.compile("[\u2500-\u257f\u25b2-\u25c4]")
# in prose only symbols that never belong outside a formula
PROSE_SYMBOLS = re.compile("[∑∏√∫∂∇∝²³⁴ⁿᵀ]")
ASSET = re.compile(r'<script defer src="[^"]*assets/math\.js"></script>')
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # (tag, attrs)
        self.texts = []          # (text, context, line, optout)

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, dict(attrs)))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        tags = [t for t, _ in self.stack]
        if "script" in tags or "style" in tags or "svg" in tags or "textarea" in tags or "head" in tags:
            return
        ctx = "pre" if "pre" in tags else "code" if "code" in tags else "quote" if "blockquote" in tags else "text"
        optout = any(a.get("data-math") == "code" for t, a in self.stack if t in ("pre", "code"))
        self.texts.append((data, ctx, self.getpos()[0], optout))


def split_math(text):
    """Return (formulas, leftover_text) for one text node, mirroring KaTeX auto-render."""
    formulas, rest, i = [], [], 0
    while i < len(text):
        if text.startswith("\\[", i) or text.startswith("\\(", i):
            close = "\\]" if text[i + 1] == "[" else "\\)"
            j = text.find(close, i + 2)
            if j < 0:
                rest.append(text[i:])
                break
            formulas.append((text[i + 2:j], close == "\\]"))
            i = j + 2
        else:
            rest.append(text[i])
            i += 1
    return formulas, "".join(rest)


def around(s, m, n=40):
    return short(s[max(0, m.start() - n):m.end() + n], 2 * n + 10)


def short(s, n=90):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n] + "..."


def main() -> int:
    problems, formulas, owners = [], [], []
    pages = 0
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts:
            continue
        rel = p.relative_to(ROOT).as_posix()
        src = p.read_text(encoding="utf-8")
        parser = Page()
        parser.feed(src)
        page_has_math = False
        for text, ctx, line, optout in parser.texts:
            where = f"{rel}:{line}"
            if ctx in ("pre", "code"):
                if optout:
                    continue
                if ctx == "pre" and BOX_DRAWING.search(text):
                    continue
                m = LATEX_CMD.search(text) if ctx == "pre" else (DELIMS.search(text) or LATEX_CMD.search(text))
                if m:
                    problems.append(f"{where}: LaTeX inside <{ctx}> near {around(text, m)!r}; write it as \\( \\) or \\[ \\] math")
                    continue
                m = MATH_SYMBOLS.search(text) or (PSEUDO_PRE if ctx == "pre" else PSEUDO).search(text)
                if m:
                    problems.append(f"{where}: formula written as <{ctx}> near {around(text, m)!r}; typeset it with KaTeX "
                                    f"(or mark genuine code data-math=\"code\")")
                continue
            found, rest = split_math(text)
            if ctx == "quote" and (found or MATH_SYMBOLS.search(text) or PSEUDO.search(text)):
                problems.append(f"{where}: formula inside a <blockquote>; put it in its own paragraph or display block: {short(text)}")
            if found:
                page_has_math = True
            for tex, display in found:
                if not tex.strip():
                    problems.append(f"{where}: empty formula")
                    continue
                formulas.append({"tex": tex, "display": display})
                owners.append(where)
            if DELIMS.search(rest):
                problems.append(f"{where}: unbalanced math delimiter, it would show up raw: {short(rest)}")
            if "$$" in rest:
                problems.append(f"{where}: '$$' math is not rendered here; use \\[ ... \\]: {short(rest)}")
            m = PSEUDO.search(rest) or PROSE_SYMBOLS.search(rest)
            if m:
                problems.append(f"{where}: plain-text math near {around(rest, m)!r}; write it as \\( ... \\)")
        if page_has_math:
            pages += 1
            if not ASSET.search(src):
                problems.append(f"{rel}: has math but does not load assets/math.js; run python3 scripts/apply-layout.py")

    node = shutil.which("node")
    if node is None:
        print("warning: node not found, skipped rendering formulas with KaTeX")
    else:
        res = subprocess.run([node, str(ROOT / "scripts" / "check-math-katex.js")], input=json.dumps(formulas),
                             capture_output=True, text=True, check=False)
        if res.returncode != 0:
            print(res.stderr)
            return 1
        for err in json.loads(res.stdout or "[]"):
            problems.append(f"{owners[err['i']]}: KaTeX cannot render {short(formulas[err['i']]['tex'], 70)!r}: {err['error']}")

    for pr in problems:
        print(pr)
    print(f"{len(formulas)} formula(s) on {pages} page(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
