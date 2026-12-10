---
name: static-only-enforcement
description: "Enforce the architecture decision: everything runs on Netlify static hosting with a Python build step and Pyodide; no servers, functions, databases or external APIs. Use when reviewing plans or changes."
---

# Static-only enforcement (S18)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `orchestrator` · **Also used by:** `meta-agent`, `netlify-engineer`, `privacy-reviewer`

## Project rules
- Allowed: build-time Python, static files, Pyodide in the browser, pinned Pyodide CDN.
- Forbidden: `netlify/functions`, edge functions, external APIs, databases, server frameworks, telemetry.
- Ask of every feature: can it be precomputed at build time or run in the browser?

## Checklist before you finish
- [ ] No forbidden directories/imports
- [ ] Requests in E2E limited to same origin + pinned CDN

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/netlify-engineer/functions-limits.md](../../../knowledge/netlify-engineer/functions-limits.md)
- [docs/05-architecture.md](../../../docs/05-architecture.md)
