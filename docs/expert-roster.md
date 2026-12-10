# Expert roster: agents to design, build, test and deploy the Résumé ↔ Job Posting Matcher

**Locked decision:** everything runs on **Netlify**, with no outside servers. The architecture is the
one recommended in [05-architecture.md](05-architecture.md):

* **Build time (Netlify, Python):** NLTK and spaCy process the job postings dataset and save static
  JSON: top skills, skill phrases and entities.
* **Run time (browser, Pyodide):** NLTK analyzes the pasted résumé locally. **The résumé never leaves
  the browser.**

So the team only needs roles for a **static site + a Python build step + Pyodide**. It has
**no backend, API, database, server or MLOps roles.**

---

## 1. The roster

| # | Agent | Code | One-line job description |
|---|---|---|---|
| 1 | **Orchestrator** | `ORC` | Leads the project: breaks the work into tasks, assigns them, sequences handoffs, enforces the static-only architecture and decides when a milestone is done. |
| 2 | **Meta agent** | `META` | Designs and improves the team itself: writes each agent's role prompt, tool access and acceptance criteria, reviews how agents perform, and fixes gaps or overlaps between roles. |
| 3 | **Skills-taxonomy & data curator** | `CUR` | Builds the job postings sample and the canonical skill list (names, aliases, categories) from the postings, and keeps them consistent across build and browser. |
| 4 | **NLTK expert** | `NLTK` | Owns every NLTK step: the shared tokenizer, stopwords, `FreqDist` skill demand, bigram/trigram collocations at build time, and the `MWETokenizer` résumé matcher that runs in Pyodide. |
| 5 | **spaCy expert** | `SPACY` | Owns every spaCy step at build time: NER for companies and locations, the EntityRuler for skills, tools and job titles, noun-chunk skill discovery and lemma maps. |
| 6 | **Build-pipeline engineer** | `BUILD` | Combines the NLTK and spaCy steps into `scripts/build_index.py` and produces validated static JSON (`skills.json`, `stats.json`, `postings.json`) that matches the data contracts. |
| 7 | **Pyodide / in-browser Python engineer** | `PYO` | Makes Python run in the browser: loads Pyodide and NLTK in a Web Worker, ships `matcher.py` and the JSON into Pyodide's file system, and keeps it fast and offline-safe. |
| 8 | **Frontend engineer** | `FE` | Builds the static page in HTML, CSS and JS: the market dashboard, charts, the résumé panel, messaging with the worker, and the results view with highlighted skills. |
| 9 | **UX / UI & accessibility designer** | `UX` | Designs the screens, loading states, empty and error states, privacy messaging and the "How it works (NLTK vs spaCy)" explainer, and keeps all of it accessible (WCAG 2.2 AA). |
| 10 | **Netlify deployment engineer** | `NET` | Owns `netlify.toml`, the pinned Python build environment, `requirements.txt`, headers and CSP, Deploy Previews and the production deploy from `main`. |
| 11 | **QA & NLP-evaluation engineer** | `QA` | Writes and runs the pytest, schema, parity and Playwright tests, and measures how accurately skills are extracted (precision/recall) against labelled data. |
| 12 | **Privacy & security reviewer** | `SEC` | Audits that the résumé is never sent anywhere (code, network, storage, third parties), and reviews the CSP, dependencies and dataset licenses. |
| 13 | **Technical writer** | `DOC` | Writes the README, the user-facing help text, the course report and the demo script, and explains clearly which parts are NLTK and which are spaCy. |

**Orchestrator vs. meta agent:** `ORC` runs the *project*: tasks, order, done-ness. `META` runs the
*team*: who the agents are, how they're prompted, and whether the roster still fits the work. `ORC`
asks `META` for a new or changed role; `META` never assigns project tasks.

### Roles left out on purpose

| Role | Why it's excluded |
|---|---|
| Backend / API engineer | No server code. Netlify Functions can't run Python, and calling a function would upload the résumé. |
| Database administrator | No database. All data is static JSON produced at build time. |
| MLOps / model-serving engineer | No model is served. spaCy runs only during the build. |
| Cloud / infrastructure engineer | Netlify is the only platform, and `NET` covers it. |

---

## 2. Skills catalog: what each skill means and who shares it

★ = **lead owner** (accountable for that skill). The other agents listed also use the skill and must
be fluent in it.

| ID | Skill | What it covers in this project | Agents who share it |
|---|---|---|---|
| S01 | **Python 3.12 programming** | Clean, tested, pure-Python modules that run in both CPython (build) and Pyodide (browser) | ★BUILD, NLTK, SPACY, CUR, PYO, QA |
| S02 | **NLTK toolkit** | `RegexpTokenizer`, stopwords, `FreqDist` / `ConditionalFreqDist`, `BigramCollocationFinder` / `TrigramCollocationFinder` (likelihood ratio), `MWETokenizer`, `PorterStemmer`, `edit_distance`; knowing which parts need `nltk_data` | ★NLTK, CUR, PYO, QA |
| S03 | **spaCy pipeline** | `en_core_web_sm`, NER labels, an EntityRuler placed before `ner` with `phrase_matcher_attr: LOWER` and `id`, `Matcher`, `doc.noun_chunks`, `token.lemma_`, `nlp.pipe` batching, displaCy | ★SPACY, CUR, BUILD |
| S04 | **Skill-taxonomy design** | Canonical skill names, alias → canonical maps (`js` → `javascript`), categories (programming, tools, cloud, soft), handling ambiguous short skills (R, Go, C), how the vocabulary is versioned | ★CUR, NLTK, SPACY, QA |
| S05 | **Corpus curation & dataset licensing** | Sourcing postings that need no login, restoring casing, the JSONL sample schema, crediting and checking licenses (Apache-2.0, llama2), keeping real personal data out | ★CUR, SEC, DOC |
| S06 | **Rule & regex pattern authoring** | The tech-token regex (`c++`, `c#`, `node.js`, `ci/cd`), EntityRuler phrase and token patterns, case-sensitive patterns | ★SPACY, NLTK, CUR |
| S07 | **Tokenizer / normalizer parity** | One shared `nlp/textutils.py` used byte-for-byte at build time and in the browser, so the same skill always has the same string | ★NLTK, BUILD, PYO, QA |
| S08 | **Corpus statistics & NLP evaluation** | Document frequency vs. raw counts, association measures, NLTK × spaCy agreement, precision/recall against `lukebarousse/data_jobs` skill labels | ★QA, NLTK, SPACY, CUR |
| S09 | **Static JSON data contracts** | Schemas for `skills.json`, `stats.json` and `postings.json`, versioning, size budgets, validation that fails the build on bad output | ★BUILD, ORC, NLTK, SPACY, PYO, FE, QA |
| S10 | **Netlify build configuration** | `netlify.toml`, `PYTHON_VERSION`, pinned `requirements.txt` (including the spaCy model wheel URL), `NLTK_DATA` and downloads at build time, publish directory, build logs | ★NET, BUILD |
| S11 | **Pyodide runtime** | `loadPyodide` (pinned 314.0.8), `loadPackage("nltk")`, `pyodide.FS`, passing data between JS and Python, Web Workers, no `nltk.download()` in the browser, CDN vs. self-hosting | ★PYO, NLTK, FE, NET |
| S12 | **Frontend web development** | Semantic HTML, CSS, vanilla ES modules, worker `postMessage`, local `FileReader` for `.txt` files, no build framework needed | ★FE, PYO, UX |
| S13 | **Data visualization** | Top-skills bar chart, coverage gauge, have/missing lists, per-family comparison; readable labels and color-blind-safe colors | ★FE, UX, DOC |
| S14 | **UX & accessibility** | Wireframes, a "Python is loading" progress state, empty and error states, keyboard and screen-reader support, contrast, clear privacy wording | ★UX, FE, DOC |
| S15 | **Client-side privacy & web security** | No résumé in any request or storage, no trackers or forms on the résumé field, CSP with `'wasm-unsafe-eval'`, `Referrer-Policy`, checking dependencies and the CDN | ★SEC, PYO, FE, NET, QA |
| S16 | **Automated testing** | pytest (tokenizer, matcher, schema), snapshot parity between CPython and Pyodide, Playwright end-to-end tests that assert **no request after Analyze** | ★QA, BUILD, NLTK, PYO, FE |
| S17 | **Web performance budgeting** | Pyodide load time, JSON payload size, caching headers, starting the worker at page open, under ~100 ms per analysis once Pyodide is loaded | ★PYO, FE, NET, QA |
| S18 | **Static-only architecture enforcement** | Rejecting anything that needs a server, database or outside service; everything must ship as Netlify static files plus the build step | ★ORC, META, NET, SEC |
| S19 | **Git / GitHub & deploy workflow** | Branches, pull requests, reviews, Netlify Deploy Previews per PR, protecting `main` | ★ORC, NET, META, DOC |
| S20 | **Project planning & task decomposition** | Milestones, dependency order (data → NLP → JSON → browser → UI → deploy), acceptance criteria, handoffs, tracking risks | ★ORC, META |
| S21 | **Agent design & prompt engineering** | Role prompts, tool and permission scopes, how much context each agent gets, reviewing agent output, changing the roster | ★META, ORC |
| S22 | **Technical writing** | Docs, the README, the course report, demo script, explaining NLTK vs. spaCy and the privacy design to graders and users | ★DOC, ORC, META, NLTK, SPACY |

---

## 3. Skills matrix (agent × skill)

★ lead · ● shared. Read across a row to see who shares a skill. Read down a column to see an agent's
full skill set.

| Skill | ORC | META | CUR | NLTK | SPACY | BUILD | PYO | FE | UX | NET | QA | SEC | DOC |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S01 Python 3.12 | | | ● | ● | ● | ★ | ● | | | | ● | | |
| S02 NLTK toolkit | | | ● | ★ | | | ● | | | | ● | | |
| S03 spaCy pipeline | | | ● | | ★ | ● | | | | | | | |
| S04 Skill-taxonomy design | | | ★ | ● | ● | | | | | | ● | | |
| S05 Corpus curation & licensing | | | ★ | | | | | | | | | ● | ● |
| S06 Rule & regex patterns | | | ● | ● | ★ | | | | | | | | |
| S07 Tokenizer parity | | | | ★ | | ● | ● | | | | ● | | |
| S08 Corpus stats & NLP eval | | | ● | ● | ● | | | | | | ★ | | |
| S09 JSON data contracts | ● | | | ● | ● | ★ | ● | ● | | | ● | | |
| S10 Netlify build config | | | | | | ● | | | | ★ | | | |
| S11 Pyodide runtime | | | | ● | | | ★ | ● | | ● | | | |
| S12 Frontend web dev | | | | | | | ● | ★ | ● | | | | |
| S13 Data visualization | | | | | | | | ★ | ● | | | | ● |
| S14 UX & accessibility | | | | | | | | ● | ★ | | | | ● |
| S15 Privacy & web security | | | | | | | ● | ● | | ● | ● | ★ | |
| S16 Automated testing | | | | ● | | ● | ● | ● | | | ★ | | |
| S17 Performance budgeting | | | | | | | ★ | ● | | ● | ● | | |
| S18 Static-only enforcement | ★ | ● | | | | | | | | ● | | ● | |
| S19 Git / deploy workflow | ★ | ● | | | | | | | | ● | | | ● |
| S20 Planning & decomposition | ★ | ● | | | | | | | | | | | |
| S21 Agent design & prompting | ● | ★ | | | | | | | | | | | |
| S22 Technical writing | ● | ● | | ● | ● | | | | | | | | ★ |

### Skill set per agent (the matrix read by column)

| Agent | Leads | Also needs |
|---|---|---|
| ORC | S18, S19, S20 | S09, S21, S22 |
| META | S21 | S18, S19, S20, S22 |
| CUR | S04, S05 | S01, S02, S03, S06, S08 |
| NLTK | S02, S07 | S01, S04, S06, S08, S09, S11, S16, S22 |
| SPACY | S03, S06 | S01, S04, S08, S09, S22 |
| BUILD | S01, S09 | S03, S07, S10, S16 |
| PYO | S11, S17 | S01, S02, S07, S09, S12, S15, S16 |
| FE | S12, S13 | S09, S11, S14, S15, S16, S17 |
| UX | S14 | S12, S13 |
| NET | S10 | S11, S15, S17, S18, S19 |
| QA | S08, S16 | S01, S02, S04, S07, S09, S15, S17 |
| SEC | S15 | S05, S18 |
| DOC | S22 | S05, S13, S14, S19 |

---

## 4. Key shared skills and the handoffs they protect

These are the places where two experts must agree, and so where `ORC` schedules joint reviews:

| Shared skill | Agents | Handoff it protects |
|---|---|---|
| S04 Skill taxonomy | CUR ↔ NLTK ↔ SPACY | The same canonical skill names and aliases feed spaCy's EntityRuler `id`s and NLTK's `MWETokenizer` / alias map |
| S07 Tokenizer parity | NLTK ↔ BUILD ↔ PYO | A skill found at build time matches the identical string in the browser |
| S08 NLP evaluation | QA ↔ NLTK ↔ SPACY | Collocations + noun chunks (the merge of both libraries) are measured, not guessed |
| S09 JSON contracts | BUILD ↔ PYO ↔ FE | The build's output is exactly what the browser and UI expect |
| S11 Pyodide runtime | PYO ↔ NLTK ↔ NET | Only data-free NLTK components run in the browser, and the Pyodide files are served and allowed by the CSP |
| S15 Privacy | SEC ↔ PYO ↔ FE ↔ NET ↔ QA | The résumé stays in the tab, verified in code review *and* by a Playwright network assertion |

## 5. Suggested working order

1. **ORC + META:** confirm the roster, write role prompts, set milestones.
2. **CUR:** postings sample + seed skill taxonomy. **UX:** wireframes, in parallel.
3. **NLTK + SPACY:** their halves of the pipeline. **BUILD:** combines them into the JSON contracts.
4. **PYO:** worker + `matcher.py`. **FE:** dashboard + résumé flow on the JSON.
5. **NET:** Netlify build + Deploy Previews. **QA + SEC:** tests, evaluation, privacy audit.
6. **DOC:** README, report, demo script. **ORC:** sign off on the production deploy from `main`.
