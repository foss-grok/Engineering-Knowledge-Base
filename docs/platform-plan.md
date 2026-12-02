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
| A | **Math for ML & DL** subject that covers everything (11-part syllabus on the hub) | Started 30 Nov 2026. As of 2 Dec 2026: hub, syllabus, learn hub, 8 deep pages (notation; vectors; matrices; span, basis and rank; linear systems; inverse and determinant; orthogonality, projections and least squares; eigenvalues and eigenvectors), 3 labs (eigenvector explorer added 2 Dec) |
| B | **AI Engineer interview pack** finished as a one-stop guide for every round | 12 of 13 topic pages done (DSA patterns added 2 Dec 2026). Left: behavioral rounds and the project deep dive |
| C | **Roadmaps** with a real roadmap UI (AI Engineer from zero, branching into NLP, CV and more; clickable nodes; progress saved in the browser; a data format other roadmaps can reuse) | Starts after B is done |
| - | Formula rule: KaTeX, never in quotes or code, a "where" legend under every display formula | Enforced by `scripts/check-math.py`; 26 legacy pages (113 formula blocks) still in `scripts/math-legend-allowlist.txt` (was 28 pages and 133 blocks before 2 Dec 2026, and 34 pages and 171 blocks before 1 Dec) |
| - | Diagrams: SVG only, arrows that land on boxes, no overlapping text | Enforced by `scripts/diagrams*.py --check` and `check-ascii-diagrams.py` |

## Coverage map

Levels: **missing**, **started** (a few pages), **beginner-complete** (a beginner can learn the basics in order), **intermediate-complete**, **expert-complete**.

| Subject | Pages | Level | Biggest gaps |
|---------|------:|-------|--------------|
| Math for ML & DL | 8 + hub | started (Part 1 linear algebra 8 of 13 topics) | symmetric and positive definite matrices; SVD and low rank; PCA; LU, QR and Cholesky; tensors and einsum; then all of calculus, probability, statistics, information theory, optimization |
| AI Engineering | 34 | intermediate-complete | a page per modern architecture family (MoE, state-space models), multimodal models, speech, a long-context page, a worked RL-for-LLMs lab (GRPO family math now in the RL page, 21.16 to 21.19) |
| CS Fundamentals (OS, databases, networks) | 27 | intermediate-complete | compilers and how programs run, distributed systems as its own track, security basics |
| Docker & Kubernetes | 18 | intermediate-complete | service meshes, multi-cluster, cost and FinOps |
| Graph ML | 13 | intermediate-complete | legends on old formula pages, a lab |
| Interview Guide | AI Engineer pack (overview + 12) | started as a section | behavioral rounds and the project deep dive, then ML Engineer, Backend, MLOps and Research Engineer packs |
| Interactive Labs | 10 | started | labs for calculus (gradient descent), probability (sampling, Bayes), SQL, Kubernetes scheduling, SVD and low-rank images |
| Roadmaps | 0 | missing | everything (priority C) |

## Explore backlog (new subjects and formats)

Subjects: data structures and algorithms; system design (classic, not only GenAI); Python from zero; data engineering (batch, streaming, warehouses); security engineering; distributed systems; cloud fundamentals; NLP; computer vision; MLOps as its own track.

Formats: roadmaps (priority C); practice problem sets per subject; end-to-end projects; cheat sheets; a glossary that every page links to; short quizzes at the end of pages; progress tracking in the browser.

## Exploit backlog (deepen what exists)

- Math for ML & DL: the next pages in syllabus order: symmetric and positive definite matrices (quadratic forms, Hessians, Cholesky); SVD and low-rank approximation (Eckart-Young, LoRA, an image-compression lab); PCA from scratch; LU, QR and Cholesky; tensors and einsum; then calculus. The Muon section of the projections page and the Shampoo/SOAP section of the eigen page can link to an optimizer page once calculus and optimization exist.
- Interview pack: behavioral rounds (STAR stories, conflict, ownership, Amazon-style principles) and the project deep dive (how to present a project and defend every choice). The DSA page could gain a short concurrency section (thread-safe LRU, parallel sort), which 2026 xAI reports mention. The post-training interview page could add a CISPO, SAPO and ScaleRL row to its GRPO-family table.
- Legend retrofit: shrink `scripts/math-legend-allowlist.txt` by a batch every day. Biggest left (formula blocks missing a legend): `ai-engineering-llms.html` (27), `ai-engineering-foundations.html` (14), `graph-ml-formulas.html` (10), `graph-ml-classic-architectures.html` (5), `os-virtual-memory-paging.html` (5).
- Labs for pages that have none (gradient descent, Bayes' rule, B+ tree, TCP window).

## Next up

1. Math for ML & DL: symmetric and positive definite matrices; then SVD and low-rank approximation (with a lab).
2. Interview pack: behavioral rounds and the project deep dive (the last page of the AI Engineer pack); then start priority C, roadmaps.
3. Legend retrofit: `ai-engineering-llms.html` (27 blocks), then `ai-engineering-foundations.html` (14).

## PR log

| Date | PR | Picked | Why |
|------|----|--------|-----|
| 30 Nov 2026 | #18: Math for ML & DL start, two interview pages, legend batch | Priority A start; priority B (prompting and structured outputs; LLMOps, guardrails and security); 31 legends retrofitted | Explicit priorities A and B; legends were asked for on every formula |
| 1 Dec 2026 | #21: Math for ML (span, basis and rank; linear systems; inverse and determinant; linear-systems lab), classic ML interview page, RL GRPO family and legend batch | Exploit (about 80%): 3 math pages in syllabus order, 1 interview page, 81 legends on 6 legacy pages, GRPO family (Dr. GRPO, DAPO, GSPO, CISPO, SAPO, GDPO, ScaleRL) and RLVR, R1 recipe added to RL, post-training and reasoning pages. Explore (about 20%): a new lab format (step-through solver with exact fractions) | Explicit priorities A and B and the maintainer's request for GRPO-family math and legends on the RL pages |
| 2 Dec 2026 | #22: Math for ML (orthogonality, projections and least squares; eigenvalues and eigenvectors; eigenvector explorer lab), DSA patterns interview page, legend batch | Exploit (about 70%): 2 math pages in syllabus order, the DSA interview page, 20 legends on 2 legacy pages (fine-tuning and transformers off the allowlist), stale layout fixed on 5 pages, cross-links from older pages. Explore (about 30%): a new lab format (find-the-direction explorer with live power iteration) and an interview page built around production follow-ups. Trending inside pages: Muon and Newton-Schulz, Polar Express, edge of stability, negative eigenvalues in linear RNNs, Shampoo/SOAP, AI-enabled coding rounds | Explicit priorities A and B and the legend batch named in Next up |
