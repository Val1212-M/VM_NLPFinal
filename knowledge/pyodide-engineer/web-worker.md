# Pyodide in a Web Worker

Sources:
- Using Pyodide in a web worker: https://pyodide.org/en/stable/usage/webworker.html
- MDN, Using Web Workers: https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers

## Facts
- Run Pyodide in a worker so the UI stays responsive during the multi-second load and analysis.
- Pyodide 0.26+ ships `pyodide.asm.mjs` as an **ES module**. Create the worker as a module worker:
  `new Worker(new URL("./nlp-worker.mjs", import.meta.url), { type: "module" })`, and inside it
  `import { loadPyodide } from "<indexURL>/pyodide.mjs"`. The classic worker's `importScripts` is
  not supported for current versions.
- `postMessage` uses structured clone: data is **copied**, not shared (MDN).
- Handle `worker.onerror` / `onmessageerror`. `worker.terminate()` stops it immediately.

## Project message protocol
```
main → worker: { id, type: "analyze", text }        // résumé text, stays in-browser
worker → main: { type: "progress", stage, pct }     // loading-runtime | loading-nltk | ready
worker → main: { id, type: "result", have:[...], missing:[...], tokens:n }
worker → main: { id, type: "error", message }
```
- Load once (a promise singleton), then serve many `analyze` messages.
- Never `fetch` with résumé data. The worker fetches only static assets (runtime, nltk data,
  `site/py/matcher.py`, `site/data/skills.json`).
