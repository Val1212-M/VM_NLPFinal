# Web Workers (main-thread side)

Sources:
- MDN, Using Web Workers: https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers
- MDN, Worker() constructor: https://developer.mozilla.org/en-US/docs/Web/API/Worker/Worker
- Pyodide in a web worker: https://pyodide.org/en/stable/usage/webworker.html

## Facts (MDN)
- `new Worker(url, { type: "module" })` creates a module worker that can use `import`. Pyodide's
  current ESM build requires this.
- `worker.postMessage(data)`: data is copied by the **structured clone** algorithm (not shared).
- Receive with `worker.onmessage = (e) => e.data`. Handle failures with `worker.onerror` and
  `worker.onmessageerror`.
- `worker.terminate()` kills the worker immediately; it doesn't finish its current operation.
- Workers have no DOM access.

## Project pattern
```js
const worker = new Worker(new URL("./nlp-worker.mjs", import.meta.url), { type: "module" });
let nextId = 0; const pending = new Map();
worker.onmessage = ({ data }) => {
  if (data.type === "progress") return showProgress(data.stage, data.pct);
  const p = pending.get(data.id); if (!p) return; pending.delete(data.id);
  data.type === "error" ? p.reject(new Error(data.message)) : p.resolve(data);
};
export function analyze(text) {
  const id = ++nextId;
  return new Promise((resolve, reject) => { pending.set(id, { resolve, reject }); worker.postMessage({ id, type: "analyze", text }); });
}
```
- Résumé text goes only to the worker via `postMessage`. Never into `fetch`, `localStorage`, the URL,
  analytics or console logs.
