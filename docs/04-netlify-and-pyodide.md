# 04 · What Netlify can and cannot run (and where Pyodide fits)

Hard requirements for this app:

1. It **must be deployed on Netlify**.
2. **The résumé is analyzed in the browser** and is never uploaded anywhere.
3. It must visibly use **both NLTK and spaCy**.

Facts below were checked against Netlify's and Pyodide's own docs on 2026-12-10.

---

## 1. Netlify at build time: Python ✅

From *Available software at build time*
(<https://docs.netlify.com/build/configure-builds/available-software-at-build-time/>):

* The build image is **Ubuntu 24.04 (Noble)**.
* **Python 3.x is available, and any official Python version can be selected** with the
  `PYTHON_VERSION` build environment variable, a `Pipfile`, or a `runtime.txt`. `pip` and Pipenv
  match the installed Python.
  * `runtime.txt` takes the bare version (`3.12`), **not** the Heroku form `python-3.12`. The Heroku
    form breaks the build, according to Netlify forum reports.
* Node.js 24 is the default (any version through `nvm`), plus Go, Ruby, Rust, Deno, Bun, Hugo and
  others.
* Builds run with internet access, so `pip install` from PyPI and the spaCy model wheel from GitHub
  releases both work.

**So spaCy and NLTK can run in the Netlify build.** The build command runs a Python script that
processes the job postings and writes static JSON into the publish folder. Netlify then serves those
files from its CDN. **Python is not available after the build**: nothing Python runs on Netlify's
servers at request time.

```toml
# netlify.toml (sketch)
[build]
  command = "pip install -r requirements.txt && python -m nltk.downloader -d ./nltk_data stopwords punkt_tab && python scripts/build_index.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"
  NLTK_DATA = "./nltk_data"
```

(Confirmed in Netlify's *Manage dependencies* doc: Netlify installs `requirements.txt` automatically
before the build command runs, and it takes precedence over a Pipfile. Keeping the explicit
`pip install` is harmless and makes the build self-describing.
<https://docs.netlify.com/build/configure-builds/manage-dependencies/>)

## 2. Netlify Functions: no Python ❌ (and we don't want them anyway)

From *Functions overview* and *Get started with functions*
(<https://docs.netlify.com/build/functions/overview/>,
<https://docs.netlify.com/build/functions/get-started/>):

* Function languages: **TypeScript and JavaScript** (modern `Request` → `Response` API), and **Go**
  (through the Lambda-compatible API).
* **Python is not a supported Functions runtime.** Community forum threads have confirmed this for
  years. Python works only at build time. Vercel offers Python functions; Netlify does not.
* Default memory: 1024 MB (configurable up to 4 GB on credit-based Pro/Enterprise plans). Billed in
  GB-hours on credit-based plans and per request on legacy plans.
* **Edge Functions** run TypeScript/JavaScript on Deno. Also no Python.

Even with a JS function, sending the résumé to a function would **upload it**, which breaks
requirement 2. **Decision: the app uses no Netlify Functions at all.** It's a pure static site:
a build step plus browser-side computation.

## 3. Python in the browser with Pyodide ✅ (NLTK yes, spaCy no)

Pyodide is CPython compiled to WebAssembly. It's just static files (`pyodide.mjs`,
`pyodide.asm.wasm`, `python_stdlib.zip`, `pyodide-lock.json` and package wheels), so **any static
host works, Netlify included**. The Pyodide docs say any host that serves the right WASM MIME type
and CORS headers will do.

* **Current release: Pyodide 314.0.8.** The version numbering changed after 0.29.x; "314" tracks
  Python 3.14.
* CDN `indexURL`: `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/` (jsDelivr; browsers cache it).
  Self-hosting means downloading `pyodide-core-314.0.8.tar.bz2` and the wheels you need from
  GitHub releases. The full distribution is 200+ MB, so copy only what's needed.

### What's prebuilt in Pyodide 314.0.8 (relevant packages)

| Package | In Pyodide? | Notes |
|---|---|---|
| **nltk** | ✅ **3.9.4** | `await pyodide.loadPackage("nltk")`. Pure-Python modules work; corpora such as stopwords, punkt and wordnet are **not** included |
| regex | ✅ 2026.3.32 | nltk dependency |
| numpy, pandas, scikit-learn | ✅ | Available if needed, e.g. TF-IDF cosine similarity in the browser |
| micropip | ✅ 0.11.1 | Installs pure-Python wheels from PyPI at runtime |
| **spacy**, thinc, blis, cymem, preshed, murmurhash, srsly | ❌ **not included** | Compiled C/Cython extensions; cannot come from PyPI through micropip |

### Why spaCy in the browser is a stretch goal, not the plan

* micropip can install only **pure-Python wheels** or **wasm32/emscripten wheels built for that
  exact Pyodide ABI**. PyPI doesn't host emscripten wheels.
* The only public spaCy build found, **`liu-nlp/spacy-pyodide`**
  (<https://github.com/liu-nlp/spacy-pyodide>), ships wheels for spacy 3.7.5, thinc 8.2.3,
  blis 0.7.11, cymem, preshed, murmurhash and srsly. They're tagged
  **`cp312-pyodide_2024_0_wasm32`** (Python 3.12, the Pyodide 0.27.x ABI). The last commit was
  Nov 2024, with 1 star.
  * It **won't load on Pyodide 314.x** (Python 3.14, different ABI). Using it means **pinning an old
    Pyodide (0.27.x)**, giving up current NLTK fixes, and also shipping `en_core_web_sm` (~12 MB)
    plus several MB of wheels to every visitor.
  * Rebuilding spaCy for the current ABI with `pyodide build` is a project of its own.
* **Conclusion:** spaCy runs at **build time**, where it's fast, fully supported and free. The
  browser uses its output (skill patterns, aliases, lemma map, entity stats). An optional
  "experimental: spaCy in your browser" page pinned to Pyodide 0.27.x with the liu-nlp wheels can
  be a stretch goal. Test it before promising it.

### Loading Pyodide and NLTK in the browser

Run Pyodide in a **Web Worker** so the page doesn't freeze while about 10 MB of WASM loads (cached
by the browser after the first visit):

```js
// site/js/nlp-worker.mjs   (created with: new Worker("js/nlp-worker.mjs", { type: "module" }))
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const ready = (async () => {
  const pyodide = await loadPyodide();
  await pyodide.loadPackage("nltk");                          // prebuilt nltk 3.9.4
  const code = await (await fetch("../py/matcher.py")).text();
  pyodide.FS.writeFile("/home/pyodide/matcher.py", code);
  const skills = await (await fetch("../data/skills.json")).text();
  pyodide.FS.writeFile("/home/pyodide/skills.json", skills);  // produced by the Netlify build
  pyodide.runPython("import matcher; matcher.init('/home/pyodide/skills.json')");
  return pyodide;
})();

self.onmessage = async ({ data }) => {
  const pyodide = await ready;
  pyodide.globals.set("resume_text", data.resumeText);       // stays in this tab's memory
  const json = pyodide.runPython("matcher.analyze(resume_text)");  // returns a JSON string
  self.postMessage(JSON.parse(json));
};
```

NLTK's corpora aren't in Pyodide. Avoid `nltk.download()` in the browser (it would hit the network
and needs a writable data directory). Use only data-free components (`RegexpTokenizer`,
`MWETokenizer`, `PorterStemmer`, `FreqDist`, `edit_distance`) and load everything else (stopwords,
skills, aliases, lemma map) from the build's JSON.

## 4. Options compared

| Option | Runs on Netlify? | Résumé stays local? | NLTK + spaCy? | Verdict |
|---|---|---|---|---|
| **A. Build-time Python (spaCy + NLTK) → static JSON; browser Pyodide + NLTK matches the résumé** | ✅ | ✅ | ✅ both, each where it's strongest | **Recommended** |
| B. Same as A, plus a spaCy-in-browser page (Pyodide 0.27.x + liu-nlp wheels) | ✅ | ✅ | ✅✅ | Stretch goal only; heavy and fragile |
| C. Netlify Function analyzes the résumé | ❌ no Python functions | ❌ upload | — | Rejected |
| D. External Python API (Render/Fly/Vercel) | Partly | ❌ upload | ✅ | Rejected: breaks privacy and the "deployed on Netlify" requirement |
| E. Pure JS in the browser (no Pyodide) | ✅ | ✅ | ❌ no Python NLTK in the browser | Fallback only if Pyodide fails |

## 5. Privacy hardening (cheap, worth stating in the report)

* No `fetch`/`XMLHttpRequest` carries résumé text. Code review rule: résumé text exists only in the
  `<textarea>`, the worker message, and Pyodide memory.
* No analytics or third-party trackers. Don't enable Netlify Forms on the résumé field.
* Optional: don't persist the résumé in `localStorage` unless the user opts in.
* A Content-Security-Policy in `netlify.toml` shows the browser only talks to the site itself and
  the Pyodide CDN:

```toml
[[headers]]
  for = "/*"
  [headers.values]
    Content-Security-Policy = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval' https://cdn.jsdelivr.net; connect-src 'self' https://cdn.jsdelivr.net; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'"
    Referrer-Policy = "no-referrer"
```

(If Pyodide is self-hosted under `/pyodide/`, drop jsdelivr from the CSP entirely. Test the CSP in
a Deploy Preview: Pyodide needs `'wasm-unsafe-eval'` and may need `'unsafe-eval'` depending on the
version.)

* Explain it in the UI: "Your résumé is analyzed by Python running in this browser tab. Nothing is
  uploaded." Users can confirm in the DevTools Network tab: after Pyodide loads, clicking
  *Analyze* makes no network requests.
