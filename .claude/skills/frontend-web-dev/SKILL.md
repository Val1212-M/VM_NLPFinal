---
name: frontend-web-dev
description: "Build the static UI with semantic HTML, CSS and ES modules: paste box, analyse button, progress, have/missing results, top-skills view. Use for any HTML/CSS/JS work."
---

# Frontend web dev (S12)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `frontend-engineer` · **Also used by:** `pyodide-engineer`, `ux-designer`

## Project rules
- No framework required; plain ES modules (`site/js/app.mjs`, `site/js/nlp-worker.mjs`).
- Render résumé-derived text with `textContent` only.
- Résumé text stays in memory and the worker message; never storage, URL, logs.
- Fetch only same-origin `data/*.json`.

## Checklist before you finish
- [ ] Keyboard usable
- [ ] No console errors / CSP violations
- [ ] Works on mobile width

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/frontend-engineer/README.md](../../../knowledge/frontend-engineer/README.md)
