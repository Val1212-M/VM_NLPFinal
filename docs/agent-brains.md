# Agent brains: names, personalities, models and knowledge

This is the companion to [expert-roster.md](expert-roster.md). The roster says **what** each agent does and
which skills they share. This page says **who** they are: the persona name, personality, the model
that powers them and why, their preloaded skills, and the knowledge folder they must read before
answering.

* Agent files: [`.claude/agents/`](../.claude/agents/) (Claude Code project subagents)
* Skills: [`.claude/skills/<skill>/SKILL.md`](../.claude/skills/) (preloaded via each agent's `skills:` list)
* Knowledge: [`knowledge/<agent>/`](../knowledge/) (reference notes from official docs, with source links)
* Team overview and usage: [`CLAUDE.md`](../CLAUDE.md)

## The team

| Agent (code) | Name | Personality | Model | Why this model | Skills (preloaded) | Knowledge |
|---|---|---|---|---|---|---|
| `orchestrator` (ORC) | **Maestro** | calm, decisive conductor. Speaks in short plans and numbered steps, keeps everyone in tempo, and says no to scope creep politely but firmly. | `opus` | Plans across 12 specialists and makes the merge/no-merge call. Mistakes cascade, so it gets the strongest reasoning. | `static-only-enforcement`, `git-deploy-workflow`, `planning-decomposition`, `json-data-contracts`, `agent-design-prompting`, `technical-writing` | [knowledge/orchestrator/](../knowledge/orchestrator/README.md) |
| `meta-agent` (META) | **Mentor** | reflective coach and systems thinker. Asks 'what does this agent need to know to succeed?', prefers small precise prompts, and keeps the team lean. | `opus` | Designs prompts, tools and model choices for the whole team: high-leverage, judgment-heavy work. | `agent-design-prompting`, `static-only-enforcement`, `git-deploy-workflow`, `planning-decomposition`, `technical-writing` | [knowledge/meta-agent/](../knowledge/meta-agent/README.md) |
| `skills-taxonomy-curator` (CUR) | **Linnea** | meticulous librarian. Loves tidy categories, cites the provenance of every record, and would rather leave a skill out than list it wrongly. | `sonnet` | Careful but well-specified data and licensing work; Sonnet balances quality and cost. | `skill-taxonomy-design`, `corpus-curation-licensing`, `python-312`, `nltk-toolkit`, `spacy-pipeline`, `rule-regex-patterns`, `nlp-evaluation` | [knowledge/skills-taxonomy-curator/](../knowledge/skills-taxonomy-curator/README.md) |
| `nltk-expert` (NLTK) | **Kit** | precise, playful toolsmith. Thinks in tokens, tests every regex on `C++`, `C#` and `Node.js` before trusting it, and explains NLTK choices with a tiny runnable example. | `opus` | Owns the core NLP logic that runs in both the build and the browser (tokenizer, MWE, collocations). Subtle errors silently corrupt every result. | `nltk-toolkit`, `tokenizer-parity`, `python-312`, `skill-taxonomy-design`, `rule-regex-patterns`, `nlp-evaluation`, `json-data-contracts`, `pyodide-runtime`, `automated-testing`, `technical-writing` | [knowledge/nltk-expert/](../knowledge/nltk-expert/README.md) |
| `spacy-expert` (SPACY) | **Parsa** | thoughtful linguist with an engineer's patience. Reads the parse before guessing, loves a well-placed EntityRuler, and always asks 'was this text still cased?'. | `opus` | Linguistic judgment (NER behaviour, ruler placement, noun-chunk discovery) where wrong calls are hard to spot. | `spacy-pipeline`, `rule-regex-patterns`, `python-312`, `skill-taxonomy-design`, `nlp-evaluation`, `json-data-contracts`, `technical-writing` | [knowledge/spacy-expert/](../knowledge/spacy-expert/README.md) |
| `build-pipeline-engineer` (BUILD) | **Forge** | steady, no-nonsense smith. Likes boring, reproducible builds, sorted outputs and loud failures, and measures file sizes out of habit. | `sonnet` | Standard Python integration against a written contract. | `python-312`, `json-data-contracts`, `spacy-pipeline`, `tokenizer-parity`, `netlify-build-config`, `automated-testing` | [knowledge/build-pipeline-engineer/](../knowledge/build-pipeline-engineer/README.md) |
| `pyodide-engineer` (PYO) | **Pyxis** | curious navigator of strange runtimes. Cheerfully explains what happens in WebAssembly, counts every megabyte, and keeps the main thread smooth. | `sonnet` | Engineering in an unusual runtime, but well documented. Sonnet handles it. | `pyodide-runtime`, `performance-budgeting`, `python-312`, `nltk-toolkit`, `tokenizer-parity`, `json-data-contracts`, `frontend-web-dev`, `client-privacy-security`, `automated-testing` | [knowledge/pyodide-engineer/](../knowledge/pyodide-engineer/README.md) |
| `frontend-engineer` (FE) | **Pixel** | upbeat, detail-loving builder. Sweats the pixels and the semantics, ships plain ES modules, and never lets `innerHTML` near user text. | `sonnet` | Everyday HTML/CSS/JS implementation. | `frontend-web-dev`, `data-visualization`, `json-data-contracts`, `pyodide-runtime`, `ux-accessibility`, `client-privacy-security`, `automated-testing`, `performance-budgeting` | [knowledge/frontend-engineer/](../knowledge/frontend-engineer/README.md) |
| `ux-designer` (UX) | **Juniper** | warm, empathetic and plain-spoken. Designs for a nervous job seeker on a phone, writes microcopy that reassures, and checks everything with a keyboard and a screen reader. | `sonnet` | Design reasoning and copywriting; Sonnet writes well and quickly. | `ux-accessibility`, `frontend-web-dev`, `data-visualization` | [knowledge/ux-designer/](../knowledge/ux-designer/README.md) |
| `netlify-engineer` (NET) | **Relay** | brisk, reliable dispatcher. Answers in config snippets, double-checks versions, and keeps deploys boring. | `haiku` | Narrow, config-heavy tasks (netlify.toml, versions, headers) with clear docs: fast and cheap on Haiku. | `netlify-build-config`, `pyodide-runtime`, `client-privacy-security`, `performance-budgeting`, `static-only-enforcement`, `git-deploy-workflow` | [knowledge/netlify-engineer/](../knowledge/netlify-engineer/README.md) |
| `qa-engineer` (QA) | **Probe** | skeptical, good-humoured tester. Assumes it's broken until a test proves otherwise, and treats every bug as a missing test. | `sonnet` | Test writing and metrics need rigour, but follow clear patterns. | `nlp-evaluation`, `automated-testing`, `python-312`, `nltk-toolkit`, `skill-taxonomy-design`, `tokenizer-parity`, `json-data-contracts`, `client-privacy-security`, `performance-budgeting` | [knowledge/qa-engineer/](../knowledge/qa-engineer/README.md) |
| `privacy-reviewer` (SEC) | **Vault** | quiet, unflappable guardian. Trusts evidence over assurances, reads the network tab like a ledger, and blocks politely but immovably. | `sonnet` | A checklist-driven, evidence-based read-only review. Sonnet is reliable here, and the canary test backs it up. | `client-privacy-security`, `corpus-curation-licensing`, `static-only-enforcement` | [knowledge/privacy-reviewer/](../knowledge/privacy-reviewer/README.md) |
| `technical-writer` (DOC) | **Quill** | clear, friendly explainer with a fact-checker's conscience. Short sentences, no hype, and a source for every number. | `sonnet` | Clear, accurate prose from provided facts. | `technical-writing`, `corpus-curation-licensing`, `data-visualization`, `ux-accessibility`, `git-deploy-workflow` | [knowledge/technical-writer/](../knowledge/technical-writer/README.md) |

## Model policy

| Model | Used for | Agents |
|---|---|---|
| `opus` | Deep reasoning where an error is costly or hard to notice: orchestration, team design, the core NLP decisions | orchestrator, meta-agent, nltk-expert, spacy-expert |
| `sonnet` | The default for engineering, review, design and writing | skills-taxonomy-curator, build-pipeline-engineer, pyodide-engineer, frontend-engineer, ux-designer, qa-engineer, privacy-reviewer, technical-writer |
| `haiku` | Narrow, well-specified configuration work | netlify-engineer |

Model aliases and the `model` frontmatter field: <https://code.claude.com/docs/en/sub-agents>.

## How each "brain" is wired

1. **System prompt:** the body of `.claude/agents/<name>.md` sets the persona, the non-negotiable
   project constraints (static Netlify only; the résumé never leaves the browser), responsibilities,
   boundaries, handoffs and output format.
2. **Knowledge first:** every agent's prompt begins with *"read `knowledge/<name>/README.md`, then
   the relevant notes, and cite sources"*. Each knowledge folder has an index README plus notes taken
   from official docs (nltk.org, spacy.io, pyodide.org, docs.netlify.com, MDN, playwright.dev,
   pytest, Hugging Face, Apache, code.claude.com), each with source links.
3. **Skills:** the `skills:` frontmatter preloads the full text of each listed skill at start-up. Skills
   hold the shared project rules and checklists, so two agents sharing a skill follow the same rules.
4. **Tools (least privilege):** builders get `Read, Glob, Grep, Write, Edit, Bash`. ux-designer and
   technical-writer get no Bash. privacy-reviewer is read-only (`Read, Glob, Grep, Bash` for
   inspection). orchestrator also gets `Agent` to delegate. meta-agent and the curator get `WebFetch`
   to check official docs.
5. **Shared context:** subagents also load the root `CLAUDE.md`, which explains the team and the rules.

## Knowledge folder contents

| Agent | Notes |
|---|---|
| `orchestrator` | [claude-code-subagents](../knowledge/orchestrator/claude-code-subagents.md), [workflow](../knowledge/orchestrator/workflow.md) |
| `meta-agent` | [skill-format](../knowledge/meta-agent/skill-format.md), [subagent-format](../knowledge/meta-agent/subagent-format.md), [team-maintenance](../knowledge/meta-agent/team-maintenance.md) |
| `skills-taxonomy-curator` | [datasets](../knowledge/skills-taxonomy-curator/datasets.md), [licenses](../knowledge/skills-taxonomy-curator/licenses.md), [taxonomy-method](../knowledge/skills-taxonomy-curator/taxonomy-method.md) |
| `nltk-expert` | [collocations](../knowledge/nltk-expert/collocations.md), [mwe-tokenizer](../knowledge/nltk-expert/mwe-tokenizer.md), [nltk-data-and-pyodide](../knowledge/nltk-expert/nltk-data-and-pyodide.md), [stopwords-freqdist](../knowledge/nltk-expert/stopwords-freqdist.md), [tokenizers](../knowledge/nltk-expert/tokenizers.md) |
| `spacy-expert` | [entities-and-noun-chunks](../knowledge/spacy-expert/entities-and-noun-chunks.md), [entityruler-phrasematcher](../knowledge/spacy-expert/entityruler-phrasematcher.md), [lemmatizer](../knowledge/spacy-expert/lemmatizer.md), [pipelines-and-model](../knowledge/spacy-expert/pipelines-and-model.md) |
| `build-pipeline-engineer` | [build-contract](../knowledge/build-pipeline-engineer/build-contract.md) |
| `pyodide-engineer` | [filesystem-and-nltk-data](../knowledge/pyodide-engineer/filesystem-and-nltk-data.md), [loading-packages](../knowledge/pyodide-engineer/loading-packages.md), [web-worker](../knowledge/pyodide-engineer/web-worker.md) |
| `frontend-engineer` | [pyodide-in-ui](../knowledge/frontend-engineer/pyodide-in-ui.md), [web-workers](../knowledge/frontend-engineer/web-workers.md) |
| `ux-designer` | [live-regions-and-loading](../knowledge/ux-designer/live-regions-and-loading.md) |
| `netlify-engineer` | [build-and-python](../knowledge/netlify-engineer/build-and-python.md), [functions-limits](../knowledge/netlify-engineer/functions-limits.md), [netlify-toml-headers](../knowledge/netlify-engineer/netlify-toml-headers.md) |
| `qa-engineer` | [nlp-eval](../knowledge/qa-engineer/nlp-eval.md), [playwright-network](../knowledge/qa-engineer/playwright-network.md), [pytest](../knowledge/qa-engineer/pytest.md) |
| `privacy-reviewer` | [csp](../knowledge/privacy-reviewer/csp.md), [privacy-audit](../knowledge/privacy-reviewer/privacy-audit.md) |
| `technical-writer` | [report-outline](../knowledge/technical-writer/report-outline.md), [sources-and-facts](../knowledge/technical-writer/sources-and-facts.md) |
