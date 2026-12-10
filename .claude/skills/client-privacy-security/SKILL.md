---
name: client-privacy-security
description: "Keep the résumé in the browser and the site safe: CSP with connect-src lockdown and wasm-unsafe-eval, no storage/logging of résumé text, XSS-safe rendering, minimal third parties. Use when reviewing or changing anything that touches résumé data, network or headers."
---

# Privacy & web security (S15)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `privacy-reviewer` · **Also used by:** `pyodide-engineer`, `frontend-engineer`, `netlify-engineer`, `qa-engineer`

## Project rules
- The résumé never leaves the browser — no exceptions.
- CSP: `connect-src 'self'` (+ pinned CDN only), `'wasm-unsafe-eval'`, no `'unsafe-eval'`.
- No analytics, no third-party scripts beyond Pyodide.
- Reviews end with APPROVE or BLOCK and evidence.

## Checklist before you finish
- [ ] Privacy audit checklist all PASS
- [ ] Playwright canary passes

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/privacy-reviewer/csp.md](../../../knowledge/privacy-reviewer/csp.md)
- [knowledge/privacy-reviewer/privacy-audit.md](../../../knowledge/privacy-reviewer/privacy-audit.md)
