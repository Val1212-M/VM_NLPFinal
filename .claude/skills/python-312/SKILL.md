---
name: python-312
description: "Write clean, typed, deterministic Python 3.12 for the build step (scripts/) and the shared NLP code in nlp/ and site/py/ (also run in Pyodide). Use when writing or reviewing any .py file."
---

# Python 3.12 (S01)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `build-pipeline-engineer` · **Also used by:** `nltk-expert`, `spacy-expert`, `skills-taxonomy-curator`, `pyodide-engineer`, `qa-engineer`

## Project rules
- Netlify builds with Python 3.12 (`PYTHON_VERSION`/`runtime.txt`); Pyodide runs Python 3.14. `nlp/textutils.py` and `site/py/matcher.py` must work on both: standard library plus data-free `nltk` only.
- Type hints on public functions; `pathlib.Path` for files; `json` with `ensure_ascii=False, sort_keys=True`.
- No network calls, no randomness without a fixed seed, no reliance on dict/set ordering in outputs (sort first).
- Keep functions pure where possible so pytest can test them in isolation.

## Checklist before you finish
- [ ] Runs under `python3.12 -I`
- [ ] No spaCy or data-needing NLTK imports in `nlp/textutils.py`
- [ ] Outputs sorted and deterministic
- [ ] Has a pytest test

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/build-pipeline-engineer/build-contract.md](../../../knowledge/build-pipeline-engineer/build-contract.md)
- [knowledge/netlify-engineer/build-and-python.md](../../../knowledge/netlify-engineer/build-and-python.md)
