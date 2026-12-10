---
name: planning-decomposition
description: "Break project goals into phases and delegable tasks with owners, inputs, outputs and acceptance checks. Use when planning work or writing a delegation prompt."
---

# Planning & decomposition (S20)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `orchestrator` · **Also used by:** `meta-agent`

## Project rules
- Follow the phase table in knowledge/orchestrator/workflow.md.
- Each task: one owner, explicit inputs/outputs, 'done when', report format.
- Parallelise independent work (NLTK + spaCy after taxonomy).
- Gate merges on privacy, parity, schema and determinism checks.

## Checklist before you finish
- [ ] Every task has an owner and acceptance check

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/orchestrator/workflow.md](../../../knowledge/orchestrator/workflow.md)
- [knowledge/orchestrator/claude-code-subagents.md](../../../knowledge/orchestrator/claude-code-subagents.md)
