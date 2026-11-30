#!/usr/bin/env python3
"""Check internal links in the static site.

Verifies that every relative or root-relative (/...) href/src points to an existing file and that every
#fragment (same-page or cross-page) matches an id on the target page.

Also checks that every learn page (an .html file in a sub-folder of a track's learn/ folder) is linked
from that track's learn hub, so no page is reachable only through search. In the Interview Guide,
every page of a role pack must be linked from the pack's index.html, and every pack from
interview-guide/index.html.

Usage:
  python3 scripts/check-links.py                 # whole site
  python3 scripts/check-links.py Docker-Kubernetes   # one folder
Exit code is 1 when anything is broken, so it can run in CI.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

root = Path(__file__).resolve().parent.parent
scan = root / (sys.argv[1] if len(sys.argv) > 1 else ".")

ATTR = re.compile(r'\b(?:href|src)="([^"]+)"')
ID = re.compile(r'\bid="([^"]+)"')
_ids_cache = {}


def ids_in(path: Path) -> set:
    if path not in _ids_cache:
        _ids_cache[path] = set(ID.findall(path.read_text(encoding="utf-8", errors="replace")))
    return _ids_cache[path]


broken = []
checked = 0
for html in sorted(scan.rglob("*.html")):
    if ".git" in html.parts:
        continue
    text = html.read_text(encoding="utf-8", errors="replace")
    # ignore links inside <pre>/<code> samples
    text_no_code = re.sub(r"<pre[\s\S]*?</pre>", "", text)
    for ref in ATTR.findall(text_no_code):
        if ref.startswith(("http://", "https://", "mailto:", "javascript:", "data:", "//")):
            continue
        checked += 1
        path_part, _, fragment = ref.partition("#")
        if path_part.startswith("/"):
            # root-relative link (used by 404.html, which can be served at any depth)
            target = (root / unquote(path_part.lstrip("/"))).resolve()
        else:
            target = (html.parent / unquote(path_part)).resolve() if path_part else html
        if not target.exists():
            broken.append((html.relative_to(root).as_posix(), ref, "missing file"))
            continue
        if fragment and target.suffix == ".html" and fragment not in ids_in(target):
            broken.append((html.relative_to(root).as_posix(), ref, "missing #id"))

# Every learn page must be listed on its track's learn hub.
LEARN_HUBS = [
    "AI Engineer/learn/ai-engineering-learn.html",
    "CS-Fundamentals/learn/cs-fundamentals-learn.html",
    "Docker-Kubernetes/learn/docker-kubernetes-learn.html",
    "Graph ML/learn/graph-ml-learn.html",
    "Math-for-ML/learn/math-for-ml-learn.html",
]
unlisted = []
for hub_rel in LEARN_HUBS:
    hub = root / hub_rel
    if not hub.exists() or not (hub == scan or scan in hub.parents):
        continue
    linked = set()
    for ref in ATTR.findall(hub.read_text(encoding="utf-8", errors="replace")):
        path_part = ref.partition("#")[0]
        if path_part and not path_part.startswith(("http://", "https://", "/")):
            linked.add((hub.parent / unquote(path_part)).resolve())
    for page in sorted(hub.parent.glob("*/*.html")):
        if page.resolve() not in linked:
            unlisted.append((page.relative_to(root).as_posix(), hub_rel))

# Interview Guide: every page of a role pack must be listed on the pack's
# index.html, and every pack must be listed on the guide hub.
GUIDE_HUB = root / "interview-guide" / "index.html"
if GUIDE_HUB.exists() and (GUIDE_HUB.parent == scan or scan in GUIDE_HUB.parents or GUIDE_HUB.parent in scan.parents or scan == root):
    def linked_from(hub):
        out = set()
        for ref in ATTR.findall(hub.read_text(encoding="utf-8", errors="replace")):
            path_part = ref.partition("#")[0]
            if path_part and not path_part.startswith(("http://", "https://", "/")):
                out.add((hub.parent / unquote(path_part)).resolve())
        return out
    guide_links = linked_from(GUIDE_HUB)
    for pack_index in sorted(GUIDE_HUB.parent.glob("*/index.html")):
        if pack_index.resolve() not in guide_links:
            unlisted.append((pack_index.relative_to(root).as_posix(), GUIDE_HUB.relative_to(root).as_posix()))
        pack_links = linked_from(pack_index)
        for page in sorted(pack_index.parent.glob("*.html")):
            if page.name != "index.html" and page.resolve() not in pack_links:
                unlisted.append((page.relative_to(root).as_posix(), pack_index.relative_to(root).as_posix()))

for src, ref, why in sorted(set(broken)):
    print(f"{src} -> {ref} ({why})")
for page, hub_rel in unlisted:
    print(f"{page} is not linked from its hub {hub_rel}")
print(f"checked {checked} internal links, broken: {len(set(broken))}, pages missing from hubs: {len(unlisted)}")
sys.exit(1 if broken or unlisted else 0)
