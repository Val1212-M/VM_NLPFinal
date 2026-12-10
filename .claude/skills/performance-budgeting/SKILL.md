---
name: performance-budgeting
description: "Keep the site fast: budget for Pyodide runtime + nltk + NLTK data + JSON, lazy-load in a worker, cache well. Use when adding assets, packages or data."
---

# Performance budgeting (S17)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `pyodide-engineer` · **Also used by:** `frontend-engineer`, `netlify-engineer`, `qa-engineer`

## Project rules
- Budget: `site/data/` < 1 MB; analysis < ~100 ms once Pyodide is warm; NLTK data in browser ≈ stopwords only (40 KB) if using the regex tokenizer; avoid `punkt_tab` (4.2 MB) unless needed.
- Load only `nltk` in Pyodide; start loading on page load, in the worker.
- Cache-Control on `/data/*`; versioned CDN URL for Pyodide.
- Measure first-load and repeat-load time and record them.

## Checklist before you finish
- [ ] Sizes measured and recorded
- [ ] UI responsive during load

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/pyodide-engineer/loading-packages.md](../../../knowledge/pyodide-engineer/loading-packages.md)
- [knowledge/pyodide-engineer/filesystem-and-nltk-data.md](../../../knowledge/pyodide-engineer/filesystem-and-nltk-data.md)
