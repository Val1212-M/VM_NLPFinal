---
name: json-data-contracts
description: "Define, version and validate the static JSON the build writes to site/data/ and the browser reads: skills.json, stats.json, postings.json (plus candidates.json for review). Use when changing any JSON shape."
---

# JSON data contracts (S09)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `build-pipeline-engineer` · **Also used by:** `orchestrator`, `nltk-expert`, `spacy-expert`, `pyodide-engineer`, `frontend-engineer`, `qa-engineer`

## Project rules
- Contracts are defined in docs/05-architecture.md §2; change the doc and the code together.
- Breaking change → update the build, `site/py/matcher.py`, `site/js/` and tests in the same commit.
- Compact, sorted, UTF-8; total `site/data/` well under 1 MB.
- The build fails (non-zero exit) on schema violation.

## Checklist before you finish
- [ ] Schema updated
- [ ] Consumers updated
- [ ] Validation test passes

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/build-pipeline-engineer/build-contract.md](../../../knowledge/build-pipeline-engineer/build-contract.md)
