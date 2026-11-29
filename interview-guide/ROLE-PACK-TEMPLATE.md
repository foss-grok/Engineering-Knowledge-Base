# Role pack template

Use this when you add a new role to the Interview Guide (for example `interview-guide/ml-engineer/`). The AI Engineer pack (`interview-guide/ai-engineer/`) is the reference implementation: copy a page from it and change the content.

## Folder

```
interview-guide/
  index.html                # hub: one card per role (mark unbuilt roles "Coming later")
  <role>/
    index.html              # overview of the role and its loop
    <topic>.html            # one page per topic, 6 to 10 pages
```

## Overview page (`<role>/index.html`)

1. **The role**: what people in this job do, and how it differs from nearby roles (a small table).
2. **The loop at a glance**: the usual stages and round types, with sources. Note the rules on AI tools in interviews.
3. **Round types**: a table of each round, what it tests, and which topic page prepares you.
4. **Real loops**: 3 to 6 short, linked candidate reports.
5. **How to answer**: a method for explaining, estimating and designing.
6. **Study plans**: a short plan (about 4 weeks) and a longer one (about 8 weeks).
7. **Learning path**: `<ol class="learning-path">` listing the topic pages in reading order, each `<li><a href="page.html">Title</a>: one-line description</li>`. The order must match the pack's entry in `scripts/update-prev-next.py`.
8. **Coming later**: topics not yet written.
9. **Sources**.

## Topic page (`<role>/<topic>.html`)

Every topic page has these numbered sections, in this order:

1. **What This Round Tests**: a `ul.ig-brief` box (where it shows up, what good looks like, links to the learn guides and labs), then 1 to 3 sourced examples.
2. **Words You Need**: a table of terms in plain words.
3. **Concept sections**: explain from scratch, with worked numbers, a diagram where it helps, and links to the full guides.
4. **Question Patterns**: table with Pattern, Example wording, Reported in (every row has a source).
5. **Worked Model Answers**: `details.qa` blocks, each with a `p.qa-src` line naming the pattern, and an answer written the way you would say it.
6. **Follow-Ups Interviewers Push On**.
7. **Common Mistakes**.
8. **Quick Revision Checklist**: `ul.ig-checklist`.
9. **Sources**.

## Page shell

- `<body class="learn-page ig-page">`; load `styles.css` and `assets/interview-guide.css`.
- Breadcrumb: Home › Interview Guide › Role › Topic.
- `nav.article-toc`, `main.article`, numbered `section` elements with ids, `nav.page-footer-nav` back to the pack, then an empty `<footer></footer>` (filled by `apply-layout.py`).
- Math: inline `\( ... \)`, display `<div class="equation">\[ ... \]</div>`. Never put math in `blockquote`, `pre` or `code`. Escape `<` as `&lt;` inside math.
- Mark 2025 to 2026 developments with `<span class="ig-tag ig-tag-new">2025-2026</span>`, woven into the topic, not in a separate "what's new" page.

## Style

- The simplest English you can: short sentences, every technical term explained the first time.
- Never invent sources, quotes or numbers. Prices used in examples must be labeled as assumed.
- About 80% fundamentals, about 20% recent developments.

## After adding pages

```bash
python3 scripts/apply-layout.py
python3 scripts/diagrams_interview.py
python3 scripts/update-prev-next.py
python3 scripts/build-search-index.py
python3 scripts/check-links.py
python3 scripts/check-pages.py
```

Also add the pack's keywords and title suffix in `scripts/build-search-index.py` if the role needs new ones.
