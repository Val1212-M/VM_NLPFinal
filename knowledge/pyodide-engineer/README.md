# Knowledge: pyodide-engineer ("Pyxis")

Read this index first, then open the note for the task. These notes come from the official Pyodide
documentation (pyodide.org) and were checked on 2026-12-10 against **Pyodide 314.0.8**, which tracks
Python 3.14. Pyodide runs NLTK on the résumé **in the browser only**. The résumé text must never be
sent over the network.

| Note | Read it when the task involves |
|---|---|
| [loading-packages.md](loading-packages.md) | `loadPyodide`, `loadPackage("nltk")`, micropip, CDN URL, which packages are prebuilt |
| [filesystem-and-nltk-data.md](filesystem-and-nltk-data.md) | Shipping `punkt_tab` / `stopwords` to the browser, `pyodide.FS`, `nltk.data.path` |
| [web-worker.md](web-worker.md) | Running Pyodide off the main thread, module workers, message protocol |

Project context: [docs/04-netlify-and-pyodide.md](../../docs/04-netlify-and-pyodide.md), [docs/05-architecture.md](../../docs/05-architecture.md), and the NLTK side in [knowledge/nltk-expert/nltk-data-and-pyodide.md](../nltk-expert/nltk-data-and-pyodide.md).
