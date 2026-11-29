#!/usr/bin/env python3
"""Architecture diagrams as clean inline SVG, written into site pages.

Each diagram is described below with boxes, groups and arrows. The script
computes every coordinate, then checks the layout before writing anything:

  - every label fits inside its box (measured with a wide font, so it also
    fits with narrower system fonts)
  - boxes do not overlap each other, and everything stays inside the canvas
  - each arrow starts and ends exactly on the edge of the boxes it connects
  - no arrow line passes through a box it does not connect
  - arrow labels do not cover any box or any other label

Colors come from CSS variables (see figure.diagram in styles.css), so the
same SVG works in the light and the dark theme.

The SVG goes between <!-- diagram:NAME:start --> and <!-- diagram:NAME:end -->
markers. The first time, it replaces an old ASCII drawing (a <pre> block) or is
inserted after the first paragraph of the target section.

This file holds the drawing and checking code. The diagrams themselves live in
scripts/diagrams.py and the scripts/diagrams_*.py files, one per subject.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Character widths of DejaVu Sans (bold and regular) in em. DejaVu is wider
# than Inter, Segoe UI, SF and Roboto, so text that fits here fits everywhere.
BOLD = {' ': 0.348, '!': 0.456, '"': 0.521, '#': 0.838, '$': 0.696, '%': 1.002, '&': 0.872, "'": 0.306, '(': 0.457, ')': 0.457, '*': 0.523, '+': 0.838, ',': 0.38, '-': 0.415, '.': 0.38, '/': 0.365, '0': 0.696, '1': 0.696, '2': 0.696, '3': 0.696, '4': 0.696, '5': 0.696, '6': 0.696, '7': 0.696, '8': 0.696, '9': 0.696, ':': 0.4, ';': 0.4, '<': 0.838, '=': 0.838, '>': 0.838, '?': 0.58, '@': 1.0, 'A': 0.774, 'B': 0.762, 'C': 0.734, 'D': 0.83, 'E': 0.683, 'F': 0.683, 'G': 0.821, 'H': 0.837, 'I': 0.372, 'J': 0.372, 'K': 0.775, 'L': 0.637, 'M': 0.995, 'N': 0.837, 'O': 0.85, 'P': 0.733, 'Q': 0.85, 'R': 0.77, 'S': 0.72, 'T': 0.682, 'U': 0.812, 'V': 0.774, 'W': 1.103, 'X': 0.771, 'Y': 0.724, 'Z': 0.725, '[': 0.457, '\\': 0.365, ']': 0.457, '^': 0.838, '_': 0.5, '`': 0.5, 'a': 0.675, 'b': 0.716, 'c': 0.593, 'd': 0.716, 'e': 0.678, 'f': 0.435, 'g': 0.716, 'h': 0.712, 'i': 0.343, 'j': 0.343, 'k': 0.665, 'l': 0.343, 'm': 1.042, 'n': 0.712, 'o': 0.687, 'p': 0.716, 'q': 0.716, 'r': 0.493, 's': 0.595, 't': 0.478, 'u': 0.712, 'v': 0.652, 'w': 0.924, 'x': 0.645, 'y': 0.652, 'z': 0.582, '{': 0.712, '|': 0.365, '}': 0.712, '~': 0.838}
REG = {' ': 0.318, '!': 0.401, '"': 0.46, '#': 0.838, '$': 0.636, '%': 0.95, '&': 0.78, "'": 0.275, '(': 0.39, ')': 0.39, '*': 0.5, '+': 0.838, ',': 0.318, '-': 0.361, '.': 0.318, '/': 0.337, '0': 0.636, '1': 0.636, '2': 0.636, '3': 0.636, '4': 0.636, '5': 0.636, '6': 0.636, '7': 0.636, '8': 0.636, '9': 0.636, ':': 0.337, ';': 0.337, '<': 0.838, '=': 0.838, '>': 0.838, '?': 0.531, '@': 1.0, 'A': 0.684, 'B': 0.686, 'C': 0.698, 'D': 0.77, 'E': 0.632, 'F': 0.575, 'G': 0.775, 'H': 0.752, 'I': 0.295, 'J': 0.295, 'K': 0.656, 'L': 0.557, 'M': 0.863, 'N': 0.748, 'O': 0.787, 'P': 0.603, 'Q': 0.787, 'R': 0.695, 'S': 0.635, 'T': 0.611, 'U': 0.732, 'V': 0.684, 'W': 0.989, 'X': 0.685, 'Y': 0.611, 'Z': 0.685, '[': 0.39, '\\': 0.337, ']': 0.39, '^': 0.838, '_': 0.5, '`': 0.5, 'a': 0.613, 'b': 0.635, 'c': 0.55, 'd': 0.635, 'e': 0.615, 'f': 0.352, 'g': 0.635, 'h': 0.634, 'i': 0.278, 'j': 0.278, 'k': 0.579, 'l': 0.278, 'm': 0.974, 'n': 0.634, 'o': 0.612, 'p': 0.635, 'q': 0.635, 'r': 0.411, 's': 0.521, 't': 0.392, 'u': 0.634, 'v': 0.592, 'w': 0.818, 'x': 0.592, 'y': 0.592, 'z': 0.525, '{': 0.636, '|': 0.337, '}': 0.636, '~': 0.838}

PAD = 12          # min space between text and box edge
TITLE_PX = 14
SUB_PX = 12
LABEL_PX = 11.5
LINE = 16         # sub-line height


def text_w(s, bold=False, px=14):
    table = BOLD if bold else REG
    return sum(table.get(ch, 0.7) for ch in s) * px


class Box:
    def __init__(self, bid, x, y, w, h, title, sub=(), cls="dg-box"):
        self.id, self.x, self.y, self.w, self.h = bid, x, y, w, h
        self.title, self.cls = title, cls
        self.sub = [sub] if isinstance(sub, str) else list(sub)
        self.strip = None   # cells of one strip share edges, so they may touch

    def side(self, s, off=0):
        if s == "r": return (self.x + self.w, self.y + self.h / 2 + off)
        if s == "l": return (self.x, self.y + self.h / 2 + off)
        if s == "t": return (self.x + self.w / 2 + off, self.y)
        if s == "b": return (self.x + self.w / 2 + off, self.y + self.h)
        raise ValueError(s)

    def rect(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)


class Diagram:
    def __init__(self, name, w, h, title, desc):
        self.name, self.W, self.H, self.title, self.desc = name, w, h, title, desc
        self.boxes, self.groups, self.arrows, self.texts, self.lines = {}, [], [], [], []
        self.note_cls = []
        self.group_align = {}
        self.polys, self.dots = [], []
        self.errors = []

    def box(self, bid, x, y, w, h, title, sub=(), cls="dg-box"):
        self.boxes[bid] = Box(bid, x, y, w, h, title, sub, cls)

    def group(self, x, y, w, h, label, align="left"):
        """A dashed frame with a small caps label in its top-left (or top-right) corner."""
        self.groups.append((x, y, w, h, label))
        self.group_align[(x, y, w, h, label)] = align

    def _glabel(self, g):
        x, y, w, h, label = g
        lw = text_w(label, True, SUB_PX) * 1.15 + 6
        if self.group_align.get(g) == "right":
            return (x + w - 10 - lw, y + 6, x + w - 10, y + 24)
        return (x + 10, y + 6, x + 10 + lw, y + 24)

    def poly(self, pts, cls="dg-plot"):
        """A plotted line for small charts (no arrowhead)."""
        self.polys.append((list(pts), cls))

    def dot(self, x, y, r=4.5, cls="dg-dot"):
        self.dots.append((x, y, r, cls))

    def line(self, x1, y1, x2, y2):
        self.lines.append((x1, y1, x2, y2))

    def note(self, x, y, text, anchor="middle", cls="dg-s"):
        """One line of free text. y is the baseline. cls: dg-s (muted) or dg-n (strong)."""
        self.texts.append((x, y, text, anchor))
        self.note_cls.append(cls)

    def strip(self, sid, x, y, cells, size, vertical=False):
        """A row (or column) of cells that share edges, like memory or a table.
        cells: [(id, length, title, sub, cls)]. size: height of a row (or width of a column)."""
        pos = x if not vertical else y
        for cid, ln, title, sub, cls in cells:
            if vertical:
                self.box(cid, x, pos, size, ln, title, sub, cls)
            else:
                self.box(cid, pos, y, ln, size, title, sub, cls)
            self.boxes[cid].strip = sid
            pos += ln
        return pos

    def abox(self, bid, x, y, title, sub=(), h=None, cls="dg-box", minw=0, cx=None):
        """A box sized to fit its text. Give x (left edge) or cx (center)."""
        subs = [sub] if isinstance(sub, str) else list(sub)
        w = max([text_w(title, True, TITLE_PX)] + [text_w(s, False, SUB_PX) for s in subs]) + 2 * PAD + 8
        w = max(minw, 2 * int((w + 1) // 2))
        if h is None:
            h = 46 if not subs else 40 + LINE * len(subs)
        if cx is not None:
            x = cx - w / 2
        self.box(bid, x, y, w, h, title, subs, cls)
        return self.boxes[bid]

    def arrow(self, a, b, fa="r", fb="l", label=None, offa=0, offb=0, both=False, hl=False, pts=None, lpos=None, dash=False):
        """Arrow from box a (side fa) to box b (side fb). pts: explicit points instead.
        dash=True draws a dashed line (for optional or background paths)."""
        self.arrows.append(dict(a=a, b=b, fa=fa, fb=fb, label=label, offa=offa, offb=offb, both=both, hl=hl, pts=pts, lpos=lpos, dash=dash))

    # ── geometry ──
    def route(self, ar):
        if ar["pts"]:
            return [tuple(p) for p in ar["pts"]]
        A, B = self.boxes[ar["a"]], self.boxes[ar["b"]]
        p1, p2 = A.side(ar["fa"], ar["offa"]), B.side(ar["fb"], ar["offb"])
        h1, h2 = ar["fa"] in "lr", ar["fb"] in "lr"
        if h1 and h2:
            if abs(p1[1] - p2[1]) < 0.5: return [p1, p2]
            mx = (p1[0] + p2[0]) / 2
            return [p1, (mx, p1[1]), (mx, p2[1]), p2]
        if not h1 and not h2:
            if abs(p1[0] - p2[0]) < 0.5: return [p1, p2]
            my = (p1[1] + p2[1]) / 2
            return [p1, (p1[0], my), (p2[0], my), p2]
        if h1:
            return [p1, (p2[0], p1[1]), p2]
        return [p1, (p1[0], p2[1]), p2]

    def label_rect(self, ar, pts):
        text = ar["label"]
        w, h = text_w(text, False, LABEL_PX) + 10, 18
        if ar["lpos"]:
            cx, cy = ar["lpos"]
        else:
            segs = list(zip(pts, pts[1:]))
            (x1, y1), (x2, y2) = max(segs, key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), (cx, cy)

    # ── checks ──
    def check(self):
        E = self.errors
        def inside_canvas(r, what):
            if r[0] < 0 or r[1] < 0 or r[2] > self.W or r[3] > self.H:
                E.append(f"{what} is outside the canvas")
        def overlap(r1, r2, gap=0):
            return r1[0] < r2[2] + gap and r2[0] < r1[2] + gap and r1[1] < r2[3] + gap and r2[1] < r1[3] + gap
        bl = list(self.boxes.values())
        for pts, _ in self.polys:
            for (x, y) in pts:
                if x < 0 or y < 0 or x > self.W or y > self.H:
                    E.append("a plotted line goes outside the canvas")
        for b in bl:
            inside_canvas(b.rect(), f"box {b.id}")
            need_w = max([text_w(b.title, True, TITLE_PX)] + [text_w(s, False, SUB_PX) for s in b.sub]) + 2 * PAD
            if need_w > b.w:
                E.append(f"box {b.id}: text needs {need_w:.0f}px, box is {b.w}px wide")
            need_h = 20 + LINE * len(b.sub) + 16
            if need_h > b.h:
                E.append(f"box {b.id}: text needs {need_h}px of height, box is {b.h}px")
        for i, b1 in enumerate(bl):
            for b2 in bl[i + 1:]:
                if b1.strip and b1.strip == b2.strip:
                    if overlap(b1.rect(), b2.rect(), -0.5):
                        E.append(f"cells {b1.id} and {b2.id} overlap")
                    continue
                if overlap(b1.rect(), b2.rect(), 6):
                    E.append(f"boxes {b1.id} and {b2.id} overlap or touch")
        for g in self.groups:
            x, y, w, h, label = g
            inside_canvas((x, y, x + w, y + h), f"group {label}")
            lr = self._glabel(g)
            if lr[2] > x + w or lr[0] < x:
                E.append(f"group {label}: label wider than group")
            for b in bl:
                if overlap(lr, b.rect()):
                    E.append(f"group {label}: label overlaps box {b.id}")
        group_labels = [(self._glabel(g), g[4]) for g in self.groups]
        def seg_hits(p, q, r, pad=0):
            sx0, sx1 = sorted((p[0], q[0])); sy0, sy1 = sorted((p[1], q[1]))
            return sx0 < r[2] + pad and sx1 > r[0] - pad and sy0 < r[3] + pad and sy1 > r[1] - pad
        all_segs = [(i, s) for i, ar in enumerate(self.arrows) for s in zip(self.route(ar), self.route(ar)[1:])]
        all_segs += [(-1, ((x1, y1), (x2, y2))) for (x1, y1, x2, y2) in self.lines]
        for (x, y, text, anchor), cls in zip(self.texts, self.note_cls):
            w = text_w(text, cls == "dg-n", SUB_PX)
            x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
            r = (x0, y - 12, x0 + w, y + 4)
            for b in bl:
                if overlap(r, b.rect(), 2):
                    E.append(f"note '{text}' overlaps box {b.id}")
            for _, (p, q) in all_segs:
                if _ != -1 and seg_hits(p, q, r):
                    E.append(f"note '{text}' is crossed by an arrow")
        note_rects = []
        for (x, y, text, anchor), cls in zip(self.texts, self.note_cls):
            w = text_w(text, cls == "dg-n", SUB_PX)
            x0 = x - w / 2 if anchor == "middle" else (x - w if anchor == "end" else x)
            note_rects.append((x0, y - 12, x0 + w, y + 4))
        for i, (r, (x, y, text, anchor)) in enumerate(zip(note_rects, self.texts)):
            inside_canvas(r, f"note '{text}'")
            for (x1, y1, x2, y2) in self.lines:
                if seg_hits((x1, y1), (x2, y2), r, 2):
                    E.append(f"note '{text}' is crossed by a line")
            for r2, gl in group_labels:
                if overlap(r, r2, 2):
                    E.append(f"note '{text}' overlaps the group label {gl}")
            for j in range(i + 1, len(note_rects)):
                if overlap(r, note_rects[j], 1):
                    E.append(f"notes '{text}' and '{self.texts[j][2]}' overlap")
        label_rects = []
        for idx, ar in enumerate(self.arrows):
            pts = self.route(ar)
            name = f"arrow {ar['a']}->{ar['b']}"
            if not ar["pts"]:
                for bid, pt, s in ((ar["a"], pts[0], ar["fa"]), (ar["b"], pts[-1], ar["fb"])):
                    b = self.boxes[bid]
                    x0, y0, x1, y1 = b.rect()
                    on_edge = (abs(pt[0] - x0) < 0.01 or abs(pt[0] - x1) < 0.01) and y0 <= pt[1] <= y1 or \
                              (abs(pt[1] - y0) < 0.01 or abs(pt[1] - y1) < 0.01) and x0 <= pt[0] <= x1
                    if not on_edge:
                        E.append(f"{name}: end point is not on the edge of {bid}")
            last = pts[-2], pts[-1]
            if abs(last[0][0] - last[1][0]) + abs(last[0][1] - last[1][1]) < 16:
                E.append(f"{name}: last segment too short for an arrowhead")
            if ar["both"]:
                first = pts[0], pts[1]
                if abs(first[0][0] - first[1][0]) + abs(first[0][1] - first[1][1]) < 16:
                    E.append(f"{name}: first segment too short for an arrowhead")
            ends = {ar["a"], ar["b"]}
            for (p, q) in zip(pts, pts[1:]):
                for b in bl:
                    if b.id in ends and not ar["pts"]:
                        continue
                    x0, y0, x1, y1 = b.rect()
                    sx0, sx1 = sorted((p[0], q[0])); sy0, sy1 = sorted((p[1], q[1]))
                    if sx0 < x1 - 1 and sx1 > x0 + 1 and sy0 < y1 - 1 and sy1 > y0 + 1:
                        E.append(f"{name}: line passes through box {b.id}")
            for (p, q) in zip(pts, pts[1:]):
                for r, gl in group_labels:
                    if seg_hits(p, q, r):
                        E.append(f"{name}: line crosses the group label {gl}")
            if ar["label"]:
                r, _ = self.label_rect(ar, pts)
                _, (lcx, lcy) = self.label_rect(ar, pts)
                for (p, q) in zip(pts, pts[1:]):
                    if min(p[0], q[0]) - 0.5 <= lcx <= max(p[0], q[0]) + 0.5 and min(p[1], q[1]) - 0.5 <= lcy <= max(p[1], q[1]) + 0.5:
                        vertical = abs(p[0] - q[0]) < 0.5
                        seg_len = abs(p[1] - q[1]) if vertical else abs(p[0] - q[0])
                        extent = (r[3] - r[1]) if vertical else (r[2] - r[0])
                        if seg_len < extent + 20:
                            E.append(f"{name}: label '{ar['label']}' hides too much of its line ({seg_len:.0f}px line, {extent:.0f}px label)")
                for j, (p, q) in all_segs:
                    on_this = j == idx and min(p[0], q[0]) - 0.5 <= lcx <= max(p[0], q[0]) + 0.5 \
                        and min(p[1], q[1]) - 0.5 <= lcy <= max(p[1], q[1]) + 0.5
                    if not on_this and seg_hits(p, q, r):
                        E.append(f"{name}: label '{ar['label']}' is crossed by another line")
                inside_canvas(r, f"{name} label")
                for b in bl:
                    if overlap(r, b.rect(), 2):
                        E.append(f"{name}: label '{ar['label']}' overlaps box {b.id}")
                for nr in note_rects:
                    if overlap(r, nr, 8):
                        E.append(f"{name}: label '{ar['label']}' is too close to a note")
                for other in label_rects:
                    if overlap(r, other, 2):
                        E.append(f"{name}: label '{ar['label']}' overlaps another label")
                label_rects.append(r)
        return E

    # ── output ──
    def svg(self):
        n = self.name
        o = [f'<svg viewBox="0 0 {self.W} {self.H}" width="{self.W}" height="{self.H}" role="img" '
             f'aria-labelledby="dg-{n}-t dg-{n}-d" xmlns="http://www.w3.org/2000/svg">',
             f'<title id="dg-{n}-t">{html.escape(self.title)}</title>',
             f'<desc id="dg-{n}-d">{html.escape(self.desc)}</desc>',
             '<defs>',
             f'<marker id="dg-{n}-h" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="dg-head" d="M0,0 L10,5 L0,10 z"/></marker>',
             f'<marker id="dg-{n}-hh" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path class="dg-head-hl" d="M0,0 L10,5 L0,10 z"/></marker>',
             '</defs>']
        f = lambda v: (f"{v:.1f}").rstrip("0").rstrip(".")
        for g in self.groups:
            x, y, w, h, label = g
            o.append(f'<rect class="dg-group" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="14"/>')
            if self.group_align.get(g) == "right":
                o.append(f'<text class="dg-g" x="{f(x + w - 14)}" y="{f(y + 20)}" text-anchor="end">{html.escape(label)}</text>')
            else:
                o.append(f'<text class="dg-g" x="{f(x + 14)}" y="{f(y + 20)}">{html.escape(label)}</text>')
        for pts, cls in self.polys:
            o.append(f'<polyline class="{cls}" points="' + " ".join(f"{f(x)},{f(y)}" for x, y in pts) + '"/>')
        for (x, y, r, cls) in self.dots:
            o.append(f'<circle class="{cls}" cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>')
        for (x1, y1, x2, y2) in self.lines:
            o.append(f'<line class="dg-group" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}"/>')
        for b in self.boxes.values():
            rx = 0 if b.strip else 10
            o.append(f'<rect class="{b.cls}" x="{f(b.x)}" y="{f(b.y)}" width="{f(b.w)}" height="{f(b.h)}" rx="{rx}"/>')
            cx = b.x + b.w / 2
            total = 18 + LINE * len(b.sub)
            ty = b.y + (b.h - total) / 2 + 14
            o.append(f'<text class="dg-t" x="{f(cx)}" y="{f(ty)}" text-anchor="middle">{html.escape(b.title)}</text>')
            for i, s in enumerate(b.sub):
                o.append(f'<text class="dg-s" x="{f(cx)}" y="{f(ty + 18 + LINE * i)}" text-anchor="middle">{html.escape(s)}</text>')
        for ar in self.arrows:
            pts = self.route(ar)
            d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
            mk = f"dg-{n}-hh" if ar["hl"] else f"dg-{n}-h"
            start = f' marker-start="url(#{mk})"' if ar["both"] else ""
            cl = ("dg-a-hl" if ar["hl"] else "dg-a") + (" dg-dash" if ar.get("dash") else "")
            o.append(f'<path class="{cl}" d="{d}"{start} marker-end="url(#{mk})"/>')
            if ar["label"]:
                r, (cx, cy) = self.label_rect(ar, pts)
                o.append(f'<rect class="dg-lbg" x="{f(r[0])}" y="{f(r[1])}" width="{f(r[2] - r[0])}" height="{f(r[3] - r[1])}" rx="5"/>')
                o.append(f'<text class="dg-l" x="{f(cx)}" y="{f(cy + 4)}" text-anchor="middle">{html.escape(ar["label"])}</text>')
        for (x, y, text, anchor), cls in zip(self.texts, self.note_cls):
            o.append(f'<text class="{cls}" x="{f(x)}" y="{f(y)}" text-anchor="{anchor}">{html.escape(text)}</text>')
        o.append("</svg>")
        return "\n".join(o)


def sequence(name, title, desc, actors, steps, W=760, margin=None, top=16, step=46, gaps=None):
    """A sequence diagram: one column per actor, time runs down the page.

    actors: [(id, label, sub-line or "")]
    steps:  ("msg", from, to, label, {hl, dash, both, lx})  an arrow between lifelines
            ("act", actor, text, "r" or "l")             a note beside one lifeline
            ("note", x, text, anchor)                    free text at x
            ("gap", px)                                  extra space
    gaps:   optional list of x positions for the lifelines (else evenly spaced)
    """
    d = Diagram(name, W, 100, title, desc)
    n = len(actors)
    if gaps:
        xs = gaps
    else:
        if margin is None:
            margin = max(text_w(a[1], True, TITLE_PX) for a in actors) / 2 + PAD + 24
        xs = [margin + i * (W - 2 * margin) / (n - 1) for i in range(n)]
    X = {}
    hb = 0
    for (aid, label, sub), x in zip(actors, xs):
        b = d.abox(aid, 0, top, label, [sub] if sub else [], cx=x)
        X[aid] = x
        hb = max(hb, b.y + b.h)
    y = hb + 40
    for s in steps:
        kind = s[0]
        if kind == "msg":
            _, a, b, label, *rest = s
            o = rest[0] if rest else {}
            x1, x2 = X[a], X[b]
            lx = o.get("lx")
            if lx is None:
                nxt = sorted(X.values(), key=lambda v: abs(v - x1))
                # midpoint of the gap next to the sender, toward the receiver
                side = [v for v in X.values() if (v - x1) * (x2 - x1) > 0]
                near = min(side, key=lambda v: abs(v - x1))
                lx = (x1 + near) / 2
            d.arrow(a, b, pts=[(x1, y), (x2, y)], label=label, hl=o.get("hl", False),
                    dash=o.get("dash", False), both=o.get("both", False), lpos=(lx, y - 13) if label else None)
            y += step
        elif kind == "act":
            _, a, text, side = s
            x = X[a]
            d.note(x + 10 if side == "r" else x - 10, y - 8, text, anchor="start" if side == "r" else "end")
            y += 30
        elif kind == "note":
            _, x, text, anchor = s
            d.note(x, y - 8, text, anchor=anchor)
            y += 30
        elif kind == "gap":
            y += s[1]
    H = y - step + 30 if steps and steps[-1][0] == "msg" else y + 4
    d.H = H
    for aid, x in X.items():
        b = d.boxes[aid]
        d.line(x, b.y + b.h, x, H - 8)
    return d


def figure(name, svg, caption):
    return (f'<!-- diagram:{name}:start -->\n'
            f'<figure class="diagram" id="fig-{name}">\n<div class="dg-scroll">\n{svg}\n</div>\n'
            f'<figcaption>{html.escape(caption)}</figcaption>\n</figure>\n'
            f'<!-- diagram:{name}:end -->')


_DRAWN = re.compile(r"[\u2500-\u257F\u25B2-\u25C4]|-->|<--|-+>|\+-{2,}|-{2,}\+|^\s*\|\s*$|^\s*v\s*$|^\s*\^\s*$|\[ .* \]|[/\\]\|", re.M)


def _looks_drawn(t):
    """True when a <pre> looks like a drawing (box characters or ASCII arrows), not code or output."""
    return bool(_DRAWN.search(t))


def place(text, name, section, how, block):
    start, end = f"<!-- diagram:{name}:start -->", f"<!-- diagram:{name}:end -->"
    if start in text:
        return re.sub(re.escape(start) + r"[\s\S]*?" + re.escape(end), lambda m: block, text, count=1)
    if section:
        m = re.search(r'<section id="' + re.escape(section) + r'"[^>]*>([\s\S]*?)</section>', text)
        if not m:
            raise SystemExit(f"section #{section} not found for diagram {name}")
        body, base = m.group(1), m.start(1)
    else:
        body, base = text, 0
    kind, idx = how
    if kind == "after-diagram":
        # right after another diagram's end marker (for a pair of figures that replace one drawing)
        end_other = f"<!-- diagram:{idx}:end -->"
        if end_other not in text:
            raise SystemExit(f"diagram {idx} not found before {name}")
        i = text.index(end_other) + len(end_other)
        return text[:i] + "\n    " + block + text[i:]
    if kind == "pre-has":
        # the <pre> block whose text contains idx (a unique piece of the old drawing)
        # Only drawings qualify: real code or command output that happens to share the text is never replaced.
        hits = [p for p in re.finditer(r"<pre[^>]*>([\s\S]*?)</pre>", body)
                if idx in html.unescape(re.sub(r"<[^>]+>", "", p.group(1)))
                and _looks_drawn(html.unescape(re.sub(r"<[^>]+>", "", p.group(1))))]
        if len(hits) != 1:
            raise SystemExit(f"{len(hits)} drawn <pre> blocks contain {idx!r} for diagram {name}; need exactly 1")
        p = hits[0]
        return text[:base + p.start()] + block + text[base + p.end():]
    if kind == "replace-pre":
        pres = list(re.finditer(r"<pre>[\s\S]*?</pre>", body))
        p = pres[idx]
        return text[:base + p.start()] + block + text[base + p.end():]
    tag = {"after-p": r"</p>", "after-pre": r"</pre>"}[kind]
    ends = list(re.finditer(tag, body))
    e = ends[idx]
    return text[:base + e.end()] + "\n    " + block + text[base + e.end():]
