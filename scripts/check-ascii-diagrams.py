#!/usr/bin/env python3
"""Fail when a page draws a diagram with text characters instead of an SVG.

Diagrams on this site are SVGs made by scripts/diagrams.py. They work in the
light and dark themes, scale on phones, and have a title and description for
screen readers. Text drawings in a <pre> block do none of that.

A <pre> block fails when it has:
  - box-drawing characters (U+2500 to U+257F, like ─ │ ┌ ┐ └ ┘ ├ ┤ ═) or
    arrow-head shapes (▲ ▶ ▼ ◀ ► ◄)
  - ASCII boxes: a line that starts with "+---"
  - ASCII arrows: "-->", "<--", "==>" or "--+", or a line with only "|"
    followed by a line with only "v" (a downward arrow)

Table rule lines made only of "-", "+" and "|" (like psql's "----+----")
are ignored.

Real code and real command output that happen to use these characters are
fine. Mark them so the check skips them:
  <pre class="tree">    a directory tree, like the output of `tree`
  <pre class="output">  copied terminal output, like a psql result table

Usage:
  python3 scripts/check-ascii-diagrams.py            # whole site
  python3 scripts/check-ascii-diagrams.py "AI Engineer"
Exit code is 1 when anything fails, so it can run in CI.
"""
import html
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
scan = root / (sys.argv[1] if len(sys.argv) > 1 else ".")

PRE = re.compile(r"<pre([^>]*)>([\s\S]*?)</pre>")
EXEMPT = re.compile(r'class="[^"]*\b(tree|output)\b')
BOX = re.compile(r"[\u2500-\u257F\u25B2\u25B6\u25BA\u25BC\u25C0\u25C4]")
ASCII = [
    (re.compile(r"^\s*\+-{3,}", re.M), 'ASCII box edge "+---"'),
    (re.compile(r"(?<!<!)-{2,}>|<-{2,}(?!-*>)|={2,}>|-{2,}\+", re.M), "ASCII arrow"),
    (re.compile(r"^\s*\|\s*\n\s*v\s*$", re.M), 'ASCII down arrow "|" then "v"'),
]
SECTION = re.compile(r'<section id="([^"]+)"')


def problems(text):
    for m in PRE.finditer(text):
        if EXEMPT.search(m.group(1)):
            continue
        body = html.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
        body = re.sub(r"<!--[\s\S]*?-->", "", body)  # HTML comments inside code samples
        body = re.sub(r"^[-+| ]*-[-+| ]*$", "", body, flags=re.M)  # table rules in SQL output, like "----+----"
        why = None
        c = BOX.search(body)
        if c:
            why = f"box-drawing character {c.group(0)!r} (U+{ord(c.group(0)):04X})"
        else:
            for rx, name in ASCII:
                if rx.search(body):
                    why = name
                    break
        if why:
            line = text.count("\n", 0, m.start()) + 1
            secs = SECTION.findall(text, 0, m.start())
            first = body.strip().split("\n")[0][:60]
            yield line, (secs[-1] if secs else "-"), why, first


def main():
    files = sorted(p for p in scan.rglob("*.html") if ".git" not in p.parts and "node_modules" not in p.parts)
    bad = 0
    for p in files:
        for line, sec, why, first in problems(p.read_text(encoding="utf-8")):
            bad += 1
            print(f"{p.relative_to(root)}:{line} #{sec}: {why}\n    {first}")
    if bad:
        print(f"\n{bad} text diagram(s) found. Draw them as SVGs in scripts/diagrams*.py "
              f"(see scripts/diagram_core.py), or mark real trees and output with class=\"tree\" or class=\"output\".")
        return 1
    print(f"OK: no text diagrams in {len(files)} pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
