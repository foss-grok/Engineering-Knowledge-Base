# Contributing

Thank you for contributing to Engineering Knowledge Base.

## Setup

1. Fork and clone the repository.
2. Open or serve from the **repository root** (the folder that contains `index.html` and `styles.css`).
3. Do not open pages from the `AI Engineer/` folder in isolation; shared assets are at the repo root.

## What to contribute

- New subjects (folder + hub + learn track)
- Learn pages (concepts, worked examples, short code examples)
- Interactive labs (one HTML file in `Interactive Labs/`, plain JavaScript, using `assets/labs.css`)
- Architecture diagrams (add them to `scripts/diagrams.py` or one of the `scripts/diagrams_*.py` files)
- Factual fixes, typos, and broken links

## File naming (AI Engineering)

| Type | Pattern | Example |
|------|---------|---------|
| Subject hub | `ai-engineering.html` | `AI Engineer/ai-engineering.html` |
| Learn page | `ai-engineering-{topic}.html` | `ai-engineering-rag.html` |
| Framework learn | `ai-engineering-frameworks-{name}.html` | `ai-engineering-frameworks-langchain.html` |

Place files in the matching category subfolder under `learn/`.

## Interview Guide

Interview questions and model answers belong only in `interview-guide/`. Each role gets one folder (for example `interview-guide/ai-engineer/`) with an `index.html` overview and one page per topic. Copy the structure in [`interview-guide/ROLE-PACK-TEMPLATE.md`](interview-guide/ROLE-PACK-TEMPLATE.md). Rules:

- Every question pattern needs a real, linked source (a candidate report, an official guide, or a named collection). Never invent questions, quotes or numbers.
- Explain concepts from scratch in short sentences, then link to the learn guide for depth instead of copying it.
- Mark 2025 to 2026 developments with `<span class="ig-tag ig-tag-new">2025-2026</span>`; keep about 80% of a pack on fundamentals.
- Add the page to its pack's `index.html` learning path and to the pack's list in `scripts/update-prev-next.py`, then run the usual scripts. `check-links.py` fails if a pack page is not linked from its `index.html`.
- Diagrams go in `scripts/diagrams_interview.py`.

## Math for ML & DL

The subject lives in `Math-for-ML/`: a hub with the full syllabus (`math-for-ml.html`), a learn hub (`learn/math-for-ml-learn.html`) and one folder per part (`learn/Foundations/`, `learn/Linear-Algebra/`, and later `learn/Calculus/`, `learn/Probability/` and so on). Each page has: Words You Need, worked numbers, diagrams, code that was run, Common Mistakes, Practice Problems with answers, and a Cheat Sheet. Mark a topic that explains a 2025 to 2026 method (such as GRPO or RoPE scaling) with a `chip-trend` chip on the hub, inside its own subject. When a page is done, change its syllabus chip to `chip-done`, add it to the learn hub's reading order and to `TRACKS` in `scripts/update-prev-next.py`. Diagrams go in `scripts/diagrams_math.py`.

Every display formula needs a "where" legend (`<dl class="math-legend">`) right after it, with one row per symbol. See "Writing math" in the README. `scripts/check-math.py` enforces it.

## Relative paths

| From | `styles.css` | `index.html` |
|------|--------------|--------------|
| Repo root | `styles.css` | `index.html` |
| `AI Engineer/` | `../styles.css` | `../index.html` |
| `AI Engineer/learn/{Category}/` | `../../../styles.css` | `../../../index.html` |
| `Interactive Labs/` | `../styles.css` | `../index.html` |
| `AI Engineer/research/` | `../../styles.css` | `../../index.html` |

Load scripts before `search.js`:

```html
<script src="../../../assets/site.js"></script>
<script src="../../../assets/search.js" defer></script>
```

## Search index

After adding or renaming HTML pages:

```bash
python3 scripts/build-search-index.py
```

Commit `assets/search-index.js`, `assets/search-index.json`, `sitemap.xml`, `robots.txt`, and `llms.txt`. Do not edit them by hand. Then check links:

```bash
python3 scripts/check-links.py
```

If you added a page to a track with a suggested reading order (CS Fundamentals Learn, Docker & Kubernetes Learn), add it to `TRACKS` in `scripts/update-prev-next.py` and to the hub's "Suggested reading order" list in the same position, then write the Previous / Next links:

```bash
python3 scripts/update-prev-next.py
```

Finally, check page basics (one `<title>`, a `<meta name="description">`, a viewport tag, one `<h1>`, no duplicate ids, no em dashes):

```bash
python3 scripts/check-pages.py
```

## Shared layout, theme, and SEO tags

Do not copy the top bar, footer, or head tags by hand. Give the page a `<title>`, a `<meta name="description">`, a breadcrumb `<nav class="breadcrumb">`, and an empty `<footer></footer>`, then run:

```bash
python3 scripts/apply-layout.py
```

It adds the theme script (no flash of the wrong theme), canonical URL, Open Graph and Twitter tags, JSON-LD (TechArticle or LearningResource plus BreadcrumbList), the top bar with the theme toggle, and the footer.

Colors must come from the CSS variables in `styles.css` so both themes work. Check new pages in light and dark mode.

## Diagrams

Draw every diagram as an SVG. Add it to `scripts/diagrams.py`, or to the `scripts/diagrams_*.py` file for its subject (`diagrams_os.py`, `diagrams_net.py`, `diagrams_db.py`, `diagrams_docker.py`, `diagrams_k8s.py`, `diagrams_ai.py`, `diagrams_ops.py`, `diagrams_scen.py`). The shared pieces (boxes, arrows, notes, strips, sequence diagrams, small charts, and the layout checks) are in `scripts/diagram_core.py`. Then run `python3 scripts/diagrams.py`. It refuses to write a diagram whose text does not fit, whose boxes overlap, whose arrows do not land on a box edge, or whose labels or notes are crossed by a line.

Do not draw diagrams with text characters in a `<pre>` block (box-drawing characters like `─ │ ┌ ▶`, or ASCII art like `+---+` and `-->`). They break in the dark theme, on phones, and for screen readers. This check fails on them:

```bash
python3 scripts/check-ascii-diagrams.py
```

A real directory tree or copied terminal output may keep these characters: mark it `<pre class="tree">` or `<pre class="output">`.

## CI

The `site-checks` GitHub Actions workflow runs all of these on every pull request. It fails if the committed search index or other generated files are stale, the shared layout or a diagram is out of date, any internal link is broken, a reading-order block or hub list is out of date (`update-prev-next.py --check`), a page fails the basics check, or a page has a text (ASCII) diagram.

## Pull requests

- Keep PRs focused when possible.
- Use plain, accurate language.
- Cite sources for non-obvious claims.
- Update the subject hub when adding topics.
- If the new page belongs to a track's suggested reading order (for example CS Fundamentals), add it to `scripts/update-prev-next.py` and run `python3 scripts/update-prev-next.py`.
- Avoid em dashes in new prose.

Open an [issue](https://github.com/saqlain2204/Engineering-Knowledge-Base/issues) for questions.

## License

Written guides, interview material and diagrams are licensed under CC BY 4.0
([LICENSE-CONTENT](LICENSE-CONTENT)). Scripts, JavaScript, CSS and the
interactive labs are licensed under the MIT License
([LICENSE-CODE](LICENSE-CODE)). See [LICENSE](LICENSE) for how the two fit
together. By contributing, you agree to license your work under the same
terms.
