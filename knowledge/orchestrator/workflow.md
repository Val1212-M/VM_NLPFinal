# Project workflow

Sources: [docs/expert-roster.md](../../docs/expert-roster.md), [docs/05-architecture.md](../../docs/05-architecture.md), Claude Code subagents: https://code.claude.com/docs/en/sub-agents

## Phases and owners
| # | Phase | Lead | Reviewers |
|---|---|---|---|
| 1 | Corpus sample + licenses | skills-taxonomy-curator | privacy-reviewer |
| 2 | Skill seed `data/skills_seed.jsonl` | skills-taxonomy-curator | nltk-expert, spacy-expert |
| 3 | Shared tokenizer + NLTK matcher | nltk-expert | qa-engineer |
| 4 | spaCy EntityRuler / noun chunks / lemmas | spacy-expert | qa-engineer |
| 5 | `scripts/build_index.py` → `site/data/*.json` | build-pipeline-engineer | qa-engineer |
| 6 | Netlify config (runtime.txt, requirements, netlify.toml, CSP) | netlify-engineer | privacy-reviewer |
| 7 | Pyodide worker + NLTK data bundle | pyodide-engineer | privacy-reviewer |
| 8 | UX flow, then UI | ux-designer → frontend-engineer | qa-engineer |
| 9 | Tests: pytest, Playwright privacy canary, P/R/F1 | qa-engineer | — |
| 10 | Privacy audit (APPROVE/BLOCK) | privacy-reviewer | — |
| 11 | README + report | technical-writer | all |

Phases 3 and 4 run in parallel after 2. Phases 6 and 7 can run in parallel with 5.

## Gates (Maestro refuses to merge without them)
- Static-only: no `netlify/functions`, no external APIs, no databases.
- Résumé privacy: the Playwright canary passes, and privacy-reviewer says APPROVE.
- Parity: build and browser skill extraction agree on the parity fixture.
- Data JSON validates; the build is deterministic.
- Work is committed on the dev branch; push to `main` only when the user asks.

## Routing cheatsheet
NLTK API → nltk-expert · spaCy API → spacy-expert · skill list/data/licensing → skills-taxonomy-curator ·
build JSON → build-pipeline-engineer · browser Python → pyodide-engineer · UI → frontend-engineer ·
flow/a11y → ux-designer · deploy/headers → netlify-engineer · tests/metrics → qa-engineer ·
privacy/CSP → privacy-reviewer · prose → technical-writer · agent/skill files → meta-agent.
