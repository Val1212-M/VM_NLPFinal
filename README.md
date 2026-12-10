# Résumé ↔ Job Posting Matcher

An NLP final project that uses **NLTK and spaCy** to find the most in-demand skills in job postings,
including multi-word skills like "machine learning". You can paste a résumé (or click **Try a sample
résumé**) to see a match score, the skills you have, and the top in-demand skills you are missing.

**Your résumé never leaves your browser.** Python (Pyodide) and NLTK run inside the page in a Web
Worker. There are no servers, functions, databases or analytics.

- Design docs: [`docs/`](docs/README.md) (architecture and data contracts: [`docs/05-architecture.md`](docs/05-architecture.md))
- Evaluation, with an honest list of mistakes: [`docs/06-evaluation.md`](docs/06-evaluation.md)
- All links the project relies on: [`site/resources.html`](site/resources.html) (the **Resources** page in the app)
- Step-by-step guide: <https://claude.ai/artifact/K55JqCeSxXULMmzki6yv73>

## Why both NLTK and spaCy?

Each library does the part it is best at:

| Step | Library | Where it runs | Output |
|---|---|---|---|
| Companies (`ORG`), locations (`GPE`/`LOC`), salary (`MONEY`) | spaCy `en_core_web_sm` NER | Netlify build | `stats.json` |
| Skills, tools, soft skills, job titles, work mode | spaCy `EntityRuler` placed before `ner` | Netlify build | `stats.json` |
| Noun chunks + lemmas → skill candidates | spaCy | Netlify build | `candidates.json`, lemma map |
| Tokenizing (`RegexpTokenizer`), stopwords, `MWETokenizer`, aliases | NLTK | build **and** browser | — |
| Skill demand (`FreqDist`, document frequency), per job family (`ConditionalFreqDist`) | NLTK | Netlify build | `skills.json` |
| Multi-word skills: bigram/trigram collocations (likelihood ratio) | NLTK | Netlify build | `stats.json` |
| Résumé matching: have / missing / match score | NLTK in Pyodide | **your browser** | shown on the page |

spaCy is not a prebuilt Pyodide package, so it runs only at build time
([Pyodide package list](https://pyodide.org/en/stable/usage/packages-in-pyodide.html)). NLTK 3.9.4
is prebuilt in Pyodide 314.0.8, so the browser runs the **same** tokenizer file the build used
(`nlp/textutils.py`, copied byte for byte to `site/py/textutils.py`).

Every dashboard panel carries an **NLTK**, **spaCy** or **NLTK + spaCy** label.

## Repository layout

```text
data/                      postings sample (252), skill seed (177 skills), title patterns, sample résumé (see data/README.md)
nlp/textutils.py           shared tokenizer + skill extractor (build and browser)
nlp/spacy_pipeline.py      spaCy: NER, EntityRuler, noun chunks, lemmas (build only)
nlp/nltk_stats.py          NLTK: stopwords, collocations, FreqDist (build only)
scripts/build_index.py     the Netlify build step → site/data/*.json
scripts/evaluate.py        precision/recall/F1 and NER checks → reports/eval.json, docs/06-evaluation.md
scripts/generate_postings.py  regenerates the synthetic postings (manual, not part of the build)
site/                      the static site Netlify publishes (index.html, resources.html, css/, js/, py/, data/)
tests/                     pytest suite, gold labels, Playwright end-to-end + privacy canary
netlify.toml               build command, publish folder, Python 3.12, security headers (CSP)
requirements.txt           spacy 3.8.21, en_core_web_sm 3.8.0 (wheel URL), nltk 3.9.4
```

## Run it locally

Requires Python 3.12 or newer.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m nltk.downloader -d nltk_data stopwords   # optional; the build falls back to a vendored copy
python scripts/build_index.py                      # writes site/data/*.json, copies textutils.py to site/py/
python -m http.server -d site 8000                 # open http://localhost:8000
```

The dashboard loads immediately. The résumé box needs to download Pyodide 314.0.8 and NLTK from
`cdn.jsdelivr.net` (about 14 MB on the first visit, then cached). It shows a loading message until
Python is ready, and an error message if the CDN can't be reached.

To serve with the same security headers Netlify sends (CSP and others): `python tests/e2e/serve.py 8000`.

Latest local build (`python scripts/build_index.py`):

- 252 postings, 8 job families, 177 skills in the vocabulary, 152 of them seen in at least one posting
- top skills: python 56.0%, communication 55.6%, sql 50.8%, collaboration 36.1%, aws 31.0% of postings
- NLTK vs spaCy skill sets per posting: mean Jaccard 0.987, identical in 87.7% of postings
- `site/data/`: skills.json 33.8 KB, stats.json 10.6 KB, postings.json 67.3 KB, candidates.json 7.7 KB (119.4 KB total); about 4 s

## Tests

```bash
pytest                       # unit, build-output, determinism, static-only/privacy and end-to-end tests
python scripts/evaluate.py   # regenerates docs/06-evaluation.md
```

- `tests/test_textutils.py`: tokenizer keeps `c++`, `c#`, `node.js`, `scikit-learn`, `ci/cd`; aliases;
  ambiguous words ("go-to-market", "R&D", "C-suite", "excel at") are **not** matched as skills.
- `tests/test_matcher.py`: browser matcher under CPython (snapshot of the sample résumé, edge cases, speed).
- `tests/test_build_outputs.py`, `tests/test_determinism.py`: JSON contracts, sizes, provenance, byte-identical rebuilds.
- `tests/test_static_only.py`: no server code, CSP, no storage/beacon/innerHTML, pinned Pyodide.
- `tests/test_e2e.py` runs `tests/e2e/app.e2e.mjs` (Playwright, Chromium). It checks the dashboard, the
  Resources page and its links, the loading message, and the **privacy canary**: a marker in the pasted
  résumé must not appear in any request, only GET requests to the site or the pinned CDN are allowed, and
  no request may happen after *Analyze*. If the CDN is blocked, the test checks the error state instead.
  Set `PYODIDE_LOCAL_DIR` to a folder with the Pyodide 314.0.8 release files (from
  [GitHub releases](https://github.com/pyodide/pyodide/releases/tag/314.0.8)) to run the real in-browser
  analysis offline; the test then also checks that Pyodide and CPython give identical results.

## Deploy to Netlify

The site is static: Netlify runs the Python build once per deploy and serves `site/` from its CDN.
`netlify.toml` already holds every setting
([file-based configuration](https://docs.netlify.com/configure-builds/file-based-configuration/)):

| Setting | Value |
|---|---|
| Build command | `(python -m nltk.downloader -q -d nltk_data stopwords \|\| echo ...) && python scripts/build_index.py` |
| Publish directory | `site` |
| Python version | `PYTHON_VERSION = "3.12"` (also `runtime.txt`) ([build image software](https://docs.netlify.com/build/configure-builds/available-software-at-build-time/)) |
| Dependencies | `requirements.txt`, installed automatically before the build command ([manage dependencies](https://docs.netlify.com/build/configure-builds/manage-dependencies/)) |
| Headers | Content-Security-Policy, `Referrer-Policy: no-referrer`, `X-Content-Type-Options`, `Permissions-Policy` ([custom headers](https://docs.netlify.com/routing/headers/)) |

Steps:

1. Push this repository to GitHub (already at <https://github.com/Val1212-M/VM_NLPFinal>).
2. In the Netlify dashboard, choose **Add new site → Import an existing project**, connect GitHub and
   pick `VM_NLPFinal`.
3. Choose the `main` branch. Leave the build settings empty or as detected: Netlify reads them from
   `netlify.toml`. Don't add Functions, Forms or analytics.
4. Click **Deploy**. In the deploy log, check for `Python 3.12`, then the `[load]`, `[spaCy]`,
   `[NLTK]` and `[write]` lines from `build_index.py`. The build exits non-zero (and the deploy stops)
   if the data is badly off, for example a vocabulary under 50 skills.
5. Open the site and check that the dashboard renders. Click **Try a sample résumé**, wait for
   "Python ready", and look at the results. In DevTools → Network, clicking **Analyze** makes no requests.
   The Console should show no CSP errors.
6. Later pushes to `main` redeploy automatically. Pull requests get Deploy Previews; check those before
   merging.

Alternative with the [Netlify CLI](https://docs.netlify.com/cli/get-started/): `netlify init`, then
`netlify deploy --build` for a draft, and `netlify deploy --build --prod`.

## Privacy design

- The résumé exists only in the textarea, the `postMessage` to the worker, and Pyodide's in-memory
  file system. `site/py/matcher.py` does no network I/O and no logging.
- The CSP (`connect-src 'self' https://cdn.jsdelivr.net`) stops the page from sending data anywhere
  else, even through a bug. `'wasm-unsafe-eval'` lets Pyodide compile WebAssembly without allowing JS `eval`
  ([MDN CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP)).
- Nothing goes to `localStorage`, `sessionStorage`, cookies or the URL. Results are rendered with
  `textContent`, never `innerHTML`.
- A local `.txt` file is read with `FileReader`; it is not uploaded.

## Known limitations (see [`docs/06-evaluation.md`](docs/06-evaluation.md))

- 240 of the 252 postings are synthetic and template-based, so demand numbers describe this sample,
  not the real job market. Accuracy on them is optimistic (recall about 1.0); on the 12 hand-written
  postings, recall is 0.58, mostly because they name tools that are not in the skill list.
- The matcher finds only skills in its 177-skill vocabulary. Collocation and noun-chunk candidates
  are written to `candidates.json` for review, not added automatically.
- Known false positives: "leadership" in "the leadership team"; skills inside job titles
  ("Computer Vision Engineer").
- spaCy's small model often misses fictional company names as `ORG` (found in 60.7% of postings) and
  sometimes tags tools as `PERSON` or `ORG`.
- The job-family fit is a heuristic; the fictional analyst sample résumé lands closer to Data Scientist.
- The first visit downloads about 14 MB for Pyodide and NLTK.

## Data and licenses

Postings and the skill list were written for this project (`license: project`); see
[`data/README.md`](data/README.md). NLTK is Apache-2.0, spaCy and `en_core_web_sm` are MIT, and
Pyodide is MPL-2.0. The public datasets reviewed in [`docs/03-dataset.md`](docs/03-dataset.md) are
**not** used by the build.
