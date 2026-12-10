# Loading Pyodide and packages

Sources:
- Getting started: https://pyodide.org/en/stable/usage/quickstart.html
- Loading packages: https://pyodide.org/en/stable/usage/loading-packages.html
- Packages built in Pyodide: https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- micropip API: https://micropip.pyodide.org/en/stable/project/api.html

## Loading the runtime
- Version **314.0.8**. CDN: `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/`.
- `const pyodide = await loadPyodide({ indexURL: "<cdn or self-hosted path>" });`
- `await pyodide.runPythonAsync(code)` runs code that may `await`. Pass values in with
  `pyodide.globals.set("resume_text", text)`, or by calling a Python function proxy.
- The full distribution is 200+ MB (every package). Users download only the runtime plus the
  packages they load. A smaller `pyodide-core` tarball exists for self-hosting.

## Packages
- **`nltk` (3.9.4) and `regex` are prebuilt** in the Pyodide distribution:
  `await pyodide.loadPackage("nltk")` also pulls in its dependencies.
- **spaCy is NOT prebuilt.** The community `liu-nlp/spacy-pyodide` wheels target cp312 /
  `pyodide_2024_0` and don't load on 314.x. Project decision: spaCy runs only at build time.
- `pyodide.loadPackage(names)`: for packages in the Pyodide repodata (lockfile). Fast and
  version-matched.
- `micropip.install(spec)`: installs pure-Python wheels (`py3-none-any`) from PyPI or a URL, or
  emscripten wheels built for the same Pyodide ABI. The server must send **CORS** headers. It
  validates hashes when the index provides them.
- `pyodide.loadPackagesFromImports(code)` scans the imports in `code` and loads what it finds.

## Project rules
- Load only `nltk` (and its dependencies). Prefer `loadPackage`; no micropip from PyPI at runtime.
- **Pin** the version in the URL (`v314.0.8`). Never use `latest`.
- Self-hosting the runtime on Netlify is optional. If you use the CDN, CSP needs `cdn.jsdelivr.net`
  in `script-src`/`connect-src` (see knowledge/privacy-reviewer/csp.md).
- Show loading progress: the first load downloads several MB.
