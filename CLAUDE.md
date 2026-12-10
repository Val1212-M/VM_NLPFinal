# CLAUDE.md: Résumé ↔ Job Posting Matcher

An NLP final project that uses **both NLTK and spaCy**. It analyzes job postings to find the most
in-demand skills, including multi-word ones like "machine learning". A user then pastes a résumé
and sees which skills they **have** and which they're **missing**, ranked by demand.

## Non-negotiable rules

1. **Everything runs on Netlify as a static site. No outside servers.**
   - **Build time** (Netlify, Python 3.12): `scripts/build_index.py` runs spaCy (`en_core_web_sm`)
     and NLTK over `data/postings_sample.jsonl` and writes static JSON to `site/data/`.
   - **Run time** (browser): Pyodide 314.0.8 + NLTK 3.9.4 in a Web Worker run `site/py/matcher.py`
     against that JSON.
   - No Netlify Functions or Edge Functions (they can't run Python anyway), no databases, no external
     APIs, no analytics.
2. **The résumé never leaves the browser.** No network request, storage, URL or log may contain
   résumé text. A Playwright canary test enforces this, and privacy-reviewer must APPROVE changes
   that touch résumé handling.
3. **One tokenizer.** `nlp/textutils.py` is shared byte for byte by the build and the browser
   (copied to `site/py/`).
4. **Git:** work on the development branch. Push to `main` only when the user asks.

The authoritative design is in [`docs/`](docs/README.md), especially
[`docs/05-architecture.md`](docs/05-architecture.md) (repo layout, JSON contracts, pipeline).

## The team

Thirteen project subagents live in [`.claude/agents/`](.claude/agents/). Roles and shared skills are in
[`docs/expert-roster.md`](docs/expert-roster.md). Persona names, personalities and model choices are in
[`docs/agent-brains.md`](docs/agent-brains.md).

| Agent | Name | Model | Ask them about |
|---|---|---|---|
| `orchestrator` | Maestro | opus | Planning, delegation, sequencing, "is this done?" |
| `meta-agent` | Mentor | opus | Adding or changing agents, skills and knowledge |
| `skills-taxonomy-curator` | Linnea | sonnet | The postings sample, skill list and aliases, dataset licenses |
| `nltk-expert` | Kit | opus | Tokenizer, stopwords, MWETokenizer, FreqDist, collocations, browser matcher |
| `spacy-expert` | Parsa | opus | EntityRuler, NER, noun chunks, lemmas (build time only) |
| `build-pipeline-engineer` | Forge | sonnet | `scripts/build_index.py` and the `site/data/*.json` contracts |
| `pyodide-engineer` | Pyxis | sonnet | The Pyodide Web Worker, loading nltk, browser performance |
| `frontend-engineer` | Pixel | sonnet | HTML/CSS/JS, dashboard, charts, results view |
| `ux-designer` | Juniper | sonnet | Flow, copy, loading/error states, accessibility |
| `netlify-engineer` | Relay | haiku | `netlify.toml`, Python version, requirements, headers, deploys |
| `qa-engineer` | Probe | sonnet | pytest, Playwright privacy canary, precision/recall |
| `privacy-reviewer` | Vault | sonnet | Read-only privacy, CSP and license review (APPROVE/BLOCK) |
| `technical-writer` | Quill | sonnet | README, report, help text, demo script |

### How to use them

- **Let Claude delegate:** describe the task. Claude picks a subagent from its `description`.
- **@-mention one:** type `@agent-nltk-expert how should we tokenize "C#"?`.
- **Run a whole session as the lead:** run `claude --agent orchestrator`. Maestro then delegates to the
  others.
- Subagent docs: <https://code.claude.com/docs/en/sub-agents>. Skills docs: <https://code.claude.com/docs/en/skills>.

## Knowledge first

Every agent has a folder [`knowledge/<agent-name>/`](knowledge/) of reference notes taken from the
official documentation (nltk.org, spacy.io, pyodide.org, docs.netlify.com, MDN, playwright.dev,
pytest, Hugging Face, code.claude.com), each with source links. **Each agent reads its
`knowledge/<agent-name>/README.md` and the relevant notes before answering, and cites sources.** If a
note is missing or out of date, ask `meta-agent` to update it rather than guessing.

## Skills

There are 22 project skills in [`.claude/skills/<skill-name>/SKILL.md`](.claude/skills/) (S01–S22 in the
roster). Each agent preloads its skills through the `skills:` field in its frontmatter, so agents that
share a skill follow the same rules and checklist. You can also invoke a skill directly, for example
`/tokenizer-parity`.

## Conventions

- Python 3.12 at build time; code in `nlp/` and `site/py/` must also run in Pyodide (Python 3.14),
  with no spaCy and no data-needing NLTK imports.
- spaCy runs on original-cased text, with an EntityRuler placed **before** `ner`.
- Pin versions: spaCy 3.8.21, `en_core_web_sm` 3.8.0 (wheel URL), NLTK 3.9.4, Pyodide 314.0.8.
- Data files carry their source and license. Use only fake résumés in fixtures.
- Every fact in docs and reports traces to a source.
