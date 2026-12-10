---
name: automated-testing
description: "Write and run tests: pytest unit tests (tokenizer, matcher, schemas, determinism) and Playwright end-to-end tests including the résumé-never-leaves-the-browser canary. Use when adding features or fixing bugs."
---

# Automated testing (S16)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `qa-engineer` · **Also used by:** `build-pipeline-engineer`, `nltk-expert`, `pyodide-engineer`, `frontend-engineer`

## Project rules
- Every bug fix gets a regression test.
- `@pytest.mark.parametrize` for token cases; session-scoped fixture for spaCy `nlp`.
- Playwright: `page.on("request")` canary — no request may contain the résumé marker; no non-GET requests.
- Run against `python -m http.server -d site` locally and the deploy preview.

## Checklist before you finish
- [ ] pytest green
- [ ] Playwright green
- [ ] Parity + determinism tests present

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/qa-engineer/pytest.md](../../../knowledge/qa-engineer/pytest.md)
- [knowledge/qa-engineer/playwright-network.md](../../../knowledge/qa-engineer/playwright-network.md)
