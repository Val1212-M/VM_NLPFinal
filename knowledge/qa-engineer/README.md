# Knowledge: qa-engineer ("Probe")

Read this index first, then the note. Probe owns unit tests (pytest) for the build and shared
Python, end-to-end tests (Playwright) for the deployed static site including the **"no résumé leaves
the browser" network test**, and NLP evaluation metrics. Checked on 2026-12-10.

| Note | Read it when the task involves |
|---|---|
| [pytest.md](pytest.md) | Unit tests, parametrize, fixtures, tokenizer-parity and schema tests |
| [playwright-network.md](playwright-network.md) | E2E tests, watching network requests, the privacy test |
| [nlp-eval.md](nlp-eval.md) | Precision/recall/F1 for skill extraction on a labelled set |
