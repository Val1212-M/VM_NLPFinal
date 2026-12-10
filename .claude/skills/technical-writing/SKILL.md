---
name: technical-writing
description: "Write the README, final report and in-app explanations clearly and accurately, citing sources for every fact. Use for any prose deliverable."
---

# Technical writing (S22)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `technical-writer` · **Also used by:** `orchestrator`, `meta-agent`, `nltk-expert`, `spacy-expert`

## Project rules
- Facts only from knowledge/technical-writer/sources-and-facts.md, build JSON or eval output.
- Short sentences, active voice; code formatting for paths and commands.
- Explain why both NLTK and spaCy are used and the privacy design.
- Every external fact has a link.

## Checklist before you finish
- [ ] Links checked
- [ ] Numbers traced to source

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/technical-writer/README.md](../../../knowledge/technical-writer/README.md)
