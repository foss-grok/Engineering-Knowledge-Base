# Platform plan

This is the living plan for the Engineering Knowledge Base. Every daily pull request reads it first and updates it last.

## North star

One free place where anyone can learn an engineering subject **from scratch to expert**: plain-English explanations, worked numbers, correct diagrams, typeset formulas with every symbol explained, interactive labs, practice problems, interview prep and, soon, roadmaps that connect it all.

A subject is not "done" when it has a few pages. It is done when a beginner can follow it in order to an expert level, and an expert can use it as a reference.

## How each day's work is chosen

1. **Explicit requests from the maintainer come first** (see "Current priorities").
2. The rest of the day's effort is split about **70% exploit, 30% explore**:
   - *Exploit*: deepen and finish what exists (missing pages in a started subject, legend retrofits, fixes, labs for existing pages).
   - *Explore*: start something new (a new subject, a new format such as roadmaps, quizzes or practice sets).
3. Inside any content work, about **80% fundamentals, 20% trending**. Trending material goes inside the subject it belongs to (for example RLVR under post-training, RoPE under matrices), marked as new, never in a separate "latest news" section.
4. **Finish over start.** Never ship a stub or an empty "coming soon" page. A syllabus entry can say "coming next"; a page either exists at full quality or it does not exist.
5. Every PR says what it picked, why, and what comes next, and appends a line to the PR log below.

## Current priorities (from the maintainer)

| # | Priority | Status |
|---|----------|--------|
| A | **Math for ML & DL** subject that covers everything (11-part syllabus on the hub) | Started 30 Nov 2026: hub, syllabus, learn hub, 3 deep pages, 1 lab |
| B | **AI Engineer interview pack** finished as a one-stop guide for every round | 10 of 13 topic pages done. Left: classic ML refresher, DSA patterns, behavioral and project deep dive |
| C | **Roadmaps** with a real roadmap UI (AI Engineer from zero, branching into NLP, CV and more; clickable nodes; progress saved in the browser; a data format other roadmaps can reuse) | Starts after B is done |
| - | Formula rule: KaTeX, never in quotes or code, a "where" legend under every display formula | Enforced by `scripts/check-math.py`; 34 legacy pages (171 formulas) still in `scripts/math-legend-allowlist.txt` |
| - | Diagrams: SVG only, arrows that land on boxes, no overlapping text | Enforced by `scripts/diagrams*.py --check` and `check-ascii-diagrams.py` |

## Coverage map

Levels: **missing**, **started** (a few pages), **beginner-complete** (a beginner can learn the basics in order), **intermediate-complete**, **expert-complete**.

| Subject | Pages | Level | Biggest gaps |
|---------|------:|-------|--------------|
| Math for ML & DL | 3 + hub | started | span, basis and rank; linear systems; inverse and determinant; eigenvalues; SVD; all of calculus, probability, statistics, information theory, optimization |
| AI Engineering | 34 | intermediate-complete | a page per modern architecture family (MoE, state-space models), multimodal models, speech, a long-context page, deeper GRPO-family math in RL |
| CS Fundamentals (OS, databases, networks) | 27 | intermediate-complete | compilers and how programs run, distributed systems as its own track, security basics |
| Docker & Kubernetes | 18 | intermediate-complete | service meshes, multi-cluster, cost and FinOps |
| Graph ML | 13 | intermediate-complete | legends on old formula pages, a lab |
| Interview Guide | AI Engineer pack (overview + 10) | started as a section | the 3 remaining AI Engineer pages, then ML Engineer, Backend, MLOps and Research Engineer packs |
| Interactive Labs | 8 | started | labs for calculus (gradient descent), probability (sampling, Bayes), SQL, Kubernetes scheduling |
| Roadmaps | 0 | missing | everything (priority C) |

## Explore backlog (new subjects and formats)

Subjects: data structures and algorithms; system design (classic, not only GenAI); Python from zero; data engineering (batch, streaming, warehouses); security engineering; distributed systems; cloud fundamentals; NLP; computer vision; MLOps as its own track.

Formats: roadmaps (priority C); practice problem sets per subject; end-to-end projects; cheat sheets; a glossary that every page links to; short quizzes at the end of pages; progress tracking in the browser.

## Exploit backlog (deepen what exists)

- Math for ML & DL: the next pages in syllabus order, starting with span, basis and rank.
- Interview pack: classic ML refresher, DSA patterns for AI engineer loops, behavioral rounds and the project deep dive.
- Legend retrofit: shrink `scripts/math-legend-allowlist.txt` by a batch every day. Biggest left: `ai-engineering-llms.html` (27), `ai-engineering-reinforcement-learning.html` (17), `ai-engineering-foundations.html` (14), `ai-engineering-fine-tuning.html` (11), `graph-ml-formulas.html` (10).
- Labs for pages that have none (gradient descent, Bayes' rule, B+ tree, TCP window).

## Next up

1. Math for ML & DL: span, linear independence, basis and rank; then linear systems and the inverse.
2. Interview pack: classic ML refresher for AI engineers.
3. Legend retrofit: the post-training and RL pages (GRPO, DAPO, GSPO, RLVR math).

## PR log

| Date | PR | Picked | Why |
|------|----|--------|-----|
| 30 Nov 2026 | #18: Math for ML & DL start, two interview pages, legend batch | Priority A start; priority B (prompting and structured outputs; LLMOps, guardrails and security); 31 legends retrofitted | Explicit priorities A and B; legends were asked for on every formula |
