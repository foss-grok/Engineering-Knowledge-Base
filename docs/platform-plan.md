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
| A | **Math for ML & DL** subject that covers everything (11-part syllabus on the hub) | Started 30 Nov 2026. As of 3 Dec 2026: hub, syllabus, learn hub, 10 deep pages (notation; vectors; matrices; span, basis and rank; linear systems; inverse and determinant; orthogonality, projections and least squares; eigenvalues and eigenvectors; symmetric and positive definite matrices; SVD and low rank), 4 labs (SVD and low-rank lab added 3 Dec) |
| B | **AI Engineer interview pack** finished as a one-stop guide for every round | **Complete** (3 Dec 2026): overview + 14 topic pages. Behavioral rounds and the project deep dive added 3 Dec. Keeps getting small updates from new interview reports |
| C | **Roadmaps** with a real roadmap UI (AI Engineer from zero, branching into NLP, CV and more; clickable nodes; progress saved in the browser; a data format other roadmaps can reuse) | **Next**: B is complete, so C is #1 in Next up |
| - | Formula rule: KaTeX, never in quotes or code, a "where" legend under every display formula | Enforced by `scripts/check-math.py`; 24 legacy pages (72 formula blocks) still in `scripts/math-legend-allowlist.txt` (was 26 pages and 113 blocks before 3 Dec 2026, 28 and 133 before 2 Dec, and 34 and 171 before 1 Dec) |
| - | Diagrams: SVG only, arrows that land on boxes, no overlapping text | Enforced by `scripts/diagrams*.py --check` and `check-ascii-diagrams.py` |

## Coverage map

Levels: **missing**, **started** (a few pages), **beginner-complete** (a beginner can learn the basics in order), **intermediate-complete**, **expert-complete**.

| Subject | Pages | Level | Biggest gaps |
|---------|------:|-------|--------------|
| Math for ML & DL | 10 + hub | started (Part 1 linear algebra 10 of 13 topics) | PCA; LU, QR and Cholesky; tensors and einsum; then all of calculus, probability, statistics, information theory, optimization |
| AI Engineering | 34 | intermediate-complete | a page per modern architecture family (MoE, state-space models), multimodal models, speech, a long-context page, a worked RL-for-LLMs lab (GRPO family math now in the RL page, 21.16 to 21.19) |
| CS Fundamentals (OS, databases, networks) | 27 | intermediate-complete | compilers and how programs run, distributed systems as its own track, security basics |
| Docker & Kubernetes | 18 | intermediate-complete | service meshes, multi-cluster, cost and FinOps |
| Graph ML | 13 | intermediate-complete | legends on old formula pages, a lab |
| Interview Guide | AI Engineer pack (overview + 14, complete) | AI Engineer pack complete | ML Engineer, Backend, MLOps and Research Engineer packs; a concurrency section on the DSA page |
| Interactive Labs | 11 | started | labs for calculus (gradient descent), probability (sampling, Bayes), SQL, Kubernetes scheduling, PCA |
| Roadmaps | 0 | missing | everything (priority C) |

## Explore backlog (new subjects and formats)

Subjects: data structures and algorithms; system design (classic, not only GenAI); Python from zero; data engineering (batch, streaming, warehouses); security engineering; distributed systems; cloud fundamentals; NLP; computer vision; MLOps as its own track.

Formats: roadmaps (priority C); practice problem sets per subject; end-to-end projects; cheat sheets; a glossary that every page links to; short quizzes at the end of pages; progress tracking in the browser.

## Exploit backlog (deepen what exists)

- Math for ML & DL: the next pages in syllabus order: PCA from scratch (it can reuse the SVD page's ratings example and the SVD lab's image code); LU, QR and Cholesky (the positive definite page already shows Cholesky by hand); tensors and einsum; then calculus. The SVD page's Muon and LoRA-variant sections and the positive definite page's Shampoo section can link to an optimizer page once optimization exists. The Muon section of the projections page and the Shampoo/SOAP section of the eigen page can link to an optimizer page once calculus and optimization exist.
- Interview pack (complete): keep it fresh with new reports. The behavioral page could gain a short section per company as more 2026 culture-round reports appear. The DSA page could gain a short concurrency section (thread-safe LRU, parallel sort), which 2026 xAI reports mention. The post-training interview page could add a CISPO, SAPO and ScaleRL row to its GRPO-family table.
- Legend retrofit: shrink `scripts/math-legend-allowlist.txt` by a batch every day. Biggest left (formula blocks missing a legend): `graph-ml-formulas.html` (10), `graph-ml-classic-architectures.html` (5), `os-virtual-memory-paging.html` (5), then the 3-to-4-block pages.
- Labs for pages that have none (gradient descent, Bayes' rule, B+ tree, TCP window).

## Next up

1. Priority C, roadmaps: design the roadmap data format (nodes, edges, links to existing pages, levels), build the roadmap UI (clickable nodes, progress saved in the browser, keyboard and mobile friendly, both themes), and ship the first roadmap: AI Engineer from zero, branching into NLP and CV.
2. Math for ML & DL: PCA from scratch (with a lab or a PCA mode in the SVD lab); then LU, QR and Cholesky.
3. Legend retrofit: `graph-ml-formulas.html` (10 blocks), `graph-ml-classic-architectures.html` (5) and `os-virtual-memory-paging.html` (5).

## PR log

| Date | PR | Picked | Why |
|------|----|--------|-----|
| 30 Nov 2026 | #18: Math for ML & DL start, two interview pages, legend batch | Priority A start; priority B (prompting and structured outputs; LLMOps, guardrails and security); 31 legends retrofitted | Explicit priorities A and B; legends were asked for on every formula |
| 1 Dec 2026 | #21: Math for ML (span, basis and rank; linear systems; inverse and determinant; linear-systems lab), classic ML interview page, RL GRPO family and legend batch | Exploit (about 80%): 3 math pages in syllabus order, 1 interview page, 81 legends on 6 legacy pages, GRPO family (Dr. GRPO, DAPO, GSPO, CISPO, SAPO, GDPO, ScaleRL) and RLVR, R1 recipe added to RL, post-training and reasoning pages. Explore (about 20%): a new lab format (step-through solver with exact fractions) | Explicit priorities A and B and the maintainer's request for GRPO-family math and legends on the RL pages |
| 2 Dec 2026 | #22: Math for ML (orthogonality, projections and least squares; eigenvalues and eigenvectors; eigenvector explorer lab), DSA patterns interview page, legend batch | Exploit (about 70%): 2 math pages in syllabus order, the DSA interview page, 20 legends on 2 legacy pages (fine-tuning and transformers off the allowlist), stale layout fixed on 5 pages, cross-links from older pages. Explore (about 30%): a new lab format (find-the-direction explorer with live power iteration) and an interview page built around production follow-ups. Trending inside pages: Muon and Newton-Schulz, Polar Express, edge of stability, negative eigenvalues in linear RNNs, Shampoo/SOAP, AI-enabled coding rounds | Explicit priorities A and B and the legend batch named in Next up |
| 3 Dec 2026 | #PRNUM: Math for ML (symmetric and positive definite matrices; SVD and low rank; SVD and low-rank lab), behavioral and project deep dive interview pages (AI Engineer pack complete), legend batch | Exploit (about 80%): 2 math pages in syllabus order, the last 2 interview pages, 41 legends on 2 legacy pages (`ai-engineering-llms.html` and `ai-engineering-foundations.html` off the allowlist), 8 new SVG diagrams. Explore (about 20%): a lab that runs a real SVD in the browser (2x2 geometry plus image compression with upload). Trending inside pages: 3D Gaussian splatting covariances, Shampoo and Muon as spectral-norm steepest descent, Kimi K2 MuonClip, DeepSeek MLA, PiSSA, LoRA-GA, DoRA, GaLore 2, LoRA Without Regret, Anthropic's culture round, project deep dives at 15 of 34 AI companies | Explicit priorities A and B (B now complete) and the legend batch named in Next up. PCA moved to Next up; C (roadmaps) is #1 next because a half-built roadmap UI should not ship |
