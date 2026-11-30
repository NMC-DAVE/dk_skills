# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses date-based entries.

## [Unreleased]

### Changed

- Expanded `scientific-presentation` with 33 locally bundled reference slides from the supplied Youdao collection, page-specific visual readings and a denser editable heat-flow example.

- Migrated `idl-programming` helpers, catalog generator, and tests from Python to Node.js built-ins. Installed IDL skills now require only Node.js and licensed IDL; command capabilities and structured results remain unchanged.

### Added

- Added `scientific-presentation` for evidence-led research talks and project defenses, with reference-layout analysis, editable scientific figures, timed notes, a synthetic thermal-resistance example, and a PPTX inspection helper.

- Added `research-question-development`, adapted from the user-provided Roxy article and Peters (2025): literature-grounded candidate questions, evidence comparison, core-study decomposition, feasibility review, and minimum/extended research designs. Includes a reusable worksheet, synthetic worked example, source attribution, and support for exploratory questions and researcher-led selection.

- Added `critical-literature-review`, adapted from the user-provided Roxy article on literature reviews and its cited Fernandez (2019) framework: question-led searching, traceable evidence matrices, critical cross-study synthesis, evidence-grounded research questions, and argument-driven writing. Includes a reusable worksheet, synthesis guidance, source attribution, and scoped support for drafting or revising supplied material.

- Added `paper-reproduction`, a staged research-model reproduction workflow covering implementation provenance and licenses, paper-to-code mapping, tensor and numerical checks, gradients and optimizer updates, and fixed-small-batch overfitting. Includes weather/spatiotemporal checks, debugging guidance, checklist/report templates, and full-training readiness assessment.

- Added `read-technique-book`, a specialized deep-reading workflow for science and engineering books. Features a two-tier granularity strategy: default chapter-by-chapter detailed lectures (>= 2100 Chinese characters per chapter without merging) and part-by-part synthesis for massive volumes (>= 3000 characters per part). Enforces flowing prose, strict plain-language analogies, and bans boilerplate AI clichés and list-based summaries.

- Added `idl-programming`, derived from vscode-idl 6.2.2: standalone runtime detection, compact official routine index, local-help and project-routine lookup, version-aware coding guidance, compilation and assertion-based test execution. Includes Node.js built-in-only helpers, mock-runtime tests, opt-in licensed IDL integration tests, and selective installation checks.

- Added `paper-deep-reader`, a single-paper deep-reading workflow with canonical PDF organization, RIS/ENW export, page-level evidence, modular Chinese notes, validation scripts, and tests.
- Added selective installation and lifecycle-management documentation for `npx skills`, including project/global and agent-specific examples.
- Added repository catalog validation (`scripts/validate_skill_catalog.py`), npm maintenance commands, contributor guidance, and GitHub Actions checks for skill discovery and tests.
- Added `writing-style-dna` (文风DNA), adapted from the open-source `writing-dna-skill`: extracts a reusable writing-style profile from a small set of user-provided samples (speeches, official documents, papers, reports), then guides AI drafting or rewriting in that style with a genre-aware anti-AI-tone whitelist. Profile artifacts live in `skills/writing-style-dna/templates/style-profile/`.
- Added `deep-reading-assistant`, a workflow skill for generating complete Chinese Markdown reading notes from books and long-form source material.
- Initialized the skills workspace structure.
- Added project documentation, changelog, Git ignore rules, and the `skills/` directory placeholder.
