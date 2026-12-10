---
name: git-deploy-workflow
description: "Branch, commit, push and deploy safely: dev branch work, small commits, deploy previews, push to main only when the user asks. Use when committing, pushing or releasing."
---

# Git/deploy workflow (S19)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `orchestrator` · **Also used by:** `netlify-engineer`, `meta-agent`, `technical-writer`

## Project rules
- Work on the development branch; push to `main` only on the user's explicit request.
- Small, descriptive commits; never commit secrets, résumés or large generated artifacts other than `site/data/`.
- Netlify deploy previews for review before main.
- Never force-push shared branches.

## Checklist before you finish
- [ ] Tests pass before push
- [ ] Preview checked

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/orchestrator/workflow.md](../../../knowledge/orchestrator/workflow.md)
