---
name: nlp-evaluation
description: "Compute corpus statistics and evaluate skill extraction with precision, recall and F1 against a hand-labelled gold set; compare NLTK-only, spaCy-only and combined. Use for metrics, error analysis or report numbers."
---

# Corpus stats & NLP eval (S08)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `qa-engineer` · **Also used by:** `nltk-expert`, `spacy-expert`, `skills-taxonomy-curator`

## Project rules
- Gold labels in `tests/gold/`; metrics via `nltk.metrics.scores` on sets; also report NLTK × spaCy agreement and a data_jobs reference comparison.
- Report micro P/R/F1, per-skill worst offenders, and the three-way comparison table.
- Targets: precision ≥ 0.90, recall ≥ 0.80.
- Numbers in the report come only from the evaluation script output.

## Checklist before you finish
- [ ] Eval script reproducible
- [ ] Table committed to docs or report

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/qa-engineer/nlp-eval.md](../../../knowledge/qa-engineer/nlp-eval.md)
