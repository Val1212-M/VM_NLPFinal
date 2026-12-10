---
name: ux-accessibility
description: "Design the paste→analyse→results flow, loading experience and privacy messaging, meeting WCAG 2.2 AA with correct ARIA live regions. Use for flow, copy, or accessibility questions."
---

# UX & accessibility (S14)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `ux-designer` · **Also used by:** `frontend-engineer`, `technical-writer`

## Project rules
- Privacy statement above the textarea, and it must be true.
- Live regions exist in initial HTML; `role=status` for progress, `role=alert` for errors.
- Text contrast ≥ 4.5:1; visible focus; labelled controls.
- 'Try a sample résumé' button for demos.

## Checklist before you finish
- [ ] Screen-reader walkthrough done
- [ ] Contrast checked

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/ux-designer/live-regions-and-loading.md](../../../knowledge/ux-designer/live-regions-and-loading.md)
