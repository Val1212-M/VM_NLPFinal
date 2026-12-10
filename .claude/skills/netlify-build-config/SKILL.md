---
name: netlify-build-config
description: "Configure Netlify for this static site: runtime.txt, requirements.txt (auto-installed), netlify.toml build/publish/contexts, and headers. Use when editing deploy configuration."
---

# Netlify build config (S10)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `netlify-engineer` · **Also used by:** `build-pipeline-engineer`

## Project rules
- Static only: publish `site/`; build command `python scripts/build_index.py`; no functions, no edge functions.
- Python 3.12 via `PYTHON_VERSION` (or `runtime.txt`); Netlify auto-runs `pip install -r requirements.txt`.
- `[[headers]]` are not context-aware; CSP owned by privacy-reviewer.
- Pin every dependency version; model wheel via URL.

## Checklist before you finish
- [ ] Deploy preview builds green
- [ ] Headers present on preview (`curl -I`)

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/netlify-engineer/README.md](../../../knowledge/netlify-engineer/README.md)
- [docs/04-netlify-and-pyodide.md](../../../docs/04-netlify-and-pyodide.md)
