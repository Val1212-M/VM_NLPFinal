# Research docs: Résumé ↔ Job Posting Matcher (NLTK + spaCy, on Netlify)

This is background for the agent team that will build the app. Researched on **2026-12-10**. Versions
and platform facts were checked against the official docs; the code snippets in 01 and 02 were run
for real.

**The app:** analyze a collection of job postings to find the most in-demand skills, including
multi-word ones like "machine learning". Then let a user paste a résumé and see which skills they
**have** and which they're **missing**, ranked by market demand. **The résumé is analyzed in the
browser and never uploaded.**

## Index

| # | File | What's in it |
|---|---|---|
| 01 | [01-nltk.md](01-nltk.md) | NLTK's role: regex tokenizing for tech terms, stopwords, `FreqDist` document frequency, bigram/trigram collocations, `MWETokenizer` résumé matching, which NLTK parts need no downloaded data (and so run in Pyodide) |
| 02 | [02-spacy.md](02-spacy.md) | spaCy's role: NER (ORG/GPE/MONEY), EntityRuler for SKILL/TOOL/JOB_TITLE with canonical ids, noun chunks for skill discovery, lemmas; tested output and gotchas |
| 03 | [03-dataset.md](03-dataset.md) | Data plan: curated sample committed to the repo (primary), plus two public Hugging Face datasets downloadable without login (one with full text, one with Apache-2.0 skill labels); schema of the sample |
| 04 | [04-netlify-and-pyodide.md](04-netlify-and-pyodide.md) | What Netlify can and can't run (build-time Python ✅, Python Functions ❌), Pyodide 314.0.8 package support (nltk ✅, spaCy ❌), options compared, privacy/CSP |
| 05 | [05-architecture.md](05-architecture.md) | Recommended architecture, repo layout, JSON data contracts, build and matcher steps, UI, agent roles, tests, risks |
| 06 | [06-evaluation.md](06-evaluation.md) | Generated evaluation of the built app: precision/recall/F1 for NLTK vs spaCy, NER checks, and an honest list of mistakes |
| — | [expert-roster.md](expert-roster.md) | The 13 expert agents (incl. orchestrator, meta, NLTK, spaCy, skills-taxonomy curator), one-line job descriptions, 22-skill catalog and agent × skill matrix showing shared skills |
| — | [agent-brains.md](agent-brains.md) | Persona name, personality, model (opus/sonnet/haiku) and rationale, preloaded skills and knowledge folder for each agent; how the agents in `.claude/agents/`, skills in `.claude/skills/` and notes in `knowledge/` are wired together |

## Key findings (TL;DR)

1. **Netlify Functions cannot run Python.** They support TypeScript/JavaScript, Go (Lambda-compatible)
   and Deno-based Edge Functions. **Netlify builds *can* run Python** (Ubuntu 24.04 image, any
   official 3.x through `PYTHON_VERSION`), so spaCy and NLTK can run during the build.
2. **Pyodide 314.0.8 ships `nltk 3.9.4` prebuilt, but not spaCy.** spaCy's compiled dependencies
   (thinc, blis, cymem, preshed…) aren't in Pyodide and can't be installed from PyPI with micropip.
   The only community build (`liu-nlp/spacy-pyodide`, spaCy 3.7.5) targets the old Pyodide 0.27
   ABI.
3. **Recommended architecture: build-time spaCy + NLTK → static JSON → browser-side NLTK in
   Pyodide.**
   * *Build (Netlify, Python):* spaCy extracts companies, locations, job titles and skills
     (EntityRuler), plus noun-chunk candidates. NLTK computes skill demand (`FreqDist`, document
     frequency) and multi-word skills (collocations). Skills confirmed by both go into the
     vocabulary.
   * *Browser (Pyodide + NLTK, in a Web Worker):* tokenize the résumé with the **same** tokenizer
     code, merge multi-word skills with `MWETokenizer`, apply aliases → have / missing / coverage.
     **No Netlify Functions, no upload.**
4. **Data:** Kaggle needs a login, so it's out. Commit a **curated, properly cased sample** of 40–80
   postings (spaCy NER needs capital letters). Optional no-login sources on Hugging Face:
   `jacob-hugging-face/job-descriptions` (853 full-text postings, but lowercased) and
   `lukebarousse/data_jobs` (≈786k rows, Apache-2.0, pre-extracted `job_skills`; good for the skill
   vocabulary and for evaluating extraction).
5. **Each library does what it's best at:** NLTK handles statistics and transparent matching that
   also run in the browser; spaCy handles linguistic structure (NER, parsing, lemmas, rules) at
   build time.

## Pinned versions

| Component | Version |
|---|---|
| Python (Netlify build) | 3.12 (`PYTHON_VERSION`) |
| spaCy / model | 3.8.21 / `en_core_web_sm` 3.8.0 |
| NLTK (build) | 3.9.4 (matches the browser) |
| Pyodide (browser) | 314.0.8 → nltk 3.9.4 |

## Open items for the build team

* Download the two Hugging Face CSVs once to confirm they need no login. The research sandbox
  couldn't reach `huggingface.co` directly; the dataset pages show they're public with no gating
  notice.
* Decide whether to self-host Pyodide (more privacy, no CDN dependency) or use jsDelivr (simpler).
* Optional stretch: an experimental in-browser spaCy page on Pyodide 0.27.x with the liu-nlp wheels.

## Sources

* Netlify: available software at build time: <https://docs.netlify.com/build/configure-builds/available-software-at-build-time/>
* Netlify: Functions overview / get started: <https://docs.netlify.com/build/functions/overview/>, <https://docs.netlify.com/build/functions/get-started/>
* Netlify: Functions usage and billing: <https://docs.netlify.com/build/functions/usage-and-billing/>
* Netlify blog: configurable Python versions: <https://www.netlify.com/blog/announcing-configurable-python-versions-in-netlify-builds>
* Netlify forum: Python in functions: <https://answers.netlify.com/t/python-lambda-functions/3423>
* Pyodide: packages built in Pyodide: <https://pyodide.org/en/stable/usage/packages-in-pyodide.html>
* Pyodide: downloading and deploying: <https://pyodide.org/en/stable/usage/downloading-and-deploying.html>
* micropip API: <https://micropip.pyodide.org/en/latest/project/api.html>
* spaCy in Pyodide (community): <https://github.com/liu-nlp/spacy-pyodide>
* spaCy: rule-based matching / EntityRuler: <https://spacy.io/usage/rule-based-matching>; linguistic features: <https://spacy.io/usage/linguistic-features>
* NLTK collocations HOWTO: <https://www.nltk.org/howto/collocations.html>
* Datasets: <https://huggingface.co/datasets/jacob-hugging-face/job-descriptions>, <https://huggingface.co/datasets/lukebarousse/data_jobs>
