---
name: pyodide-runtime
description: "Load Pyodide 314.0.8 in a module Web Worker, load nltk, provide NLTK data via the virtual file system, and run the shared matcher on the résumé entirely in the browser. Use for any browser-side Python."
---

# Pyodide runtime (S11)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `pyodide-engineer` · **Also used by:** `nltk-expert`, `frontend-engineer`, `netlify-engineer`

## Project rules
- Pinned version URL; `loadPackage("nltk")`; no runtime micropip from PyPI.
- Module worker (`type: "module"`); load once, analyse many.
- NLTK data from our origin into `/nltk_data`, `nltk.data.path.insert(0, ...)`; never `nltk.download()`.
- The worker fetches only static assets; résumé text is never in any request.

## Checklist before you finish
- [ ] Works offline after first load (HTTP cache)
- [ ] Progress messages emitted
- [ ] Privacy canary passes

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/pyodide-engineer/README.md](../../../knowledge/pyodide-engineer/README.md)
