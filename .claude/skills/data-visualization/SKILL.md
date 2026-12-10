---
name: data-visualization
description: "Present skill-demand data clearly: sorted bar charts of top skills, have/missing comparisons, accessible labels. Use when designing or building any chart or data display."
---

# Data visualization (S13)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `frontend-engineer` · **Also used by:** `ux-designer`, `technical-writer`

## Project rules
- Horizontal bar chart, sorted descending, direct value labels (% of postings).
- Don't rely on colour alone; include text/icons; sufficient contrast.
- Provide the same data as a table or list for screen readers.
- Inline SVG or HTML/CSS bars — no heavy chart libraries needed.

## Checklist before you finish
- [ ] Readable at 360px width
- [ ] Accessible name/description

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/frontend-engineer/pyodide-in-ui.md](../../../knowledge/frontend-engineer/pyodide-in-ui.md)
- [knowledge/ux-designer/live-regions-and-loading.md](../../../knowledge/ux-designer/live-regions-and-loading.md)
