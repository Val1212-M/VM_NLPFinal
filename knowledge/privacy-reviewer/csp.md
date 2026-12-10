# Content Security Policy

Sources:
- MDN CSP guide: https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP
- MDN `script-src` (incl. `'wasm-unsafe-eval'`): https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/script-src
- MDN `connect-src`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/connect-src
- MDN `worker-src`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/worker-src
- Netlify custom headers: https://docs.netlify.com/routing/headers/

## Facts (MDN)
- `'wasm-unsafe-eval'` allows compiling WebAssembly **without** allowing JS `eval`. Pyodide needs
  it whenever `script-src` (or the `default-src` fallback) is set.
- `connect-src` restricts `fetch`, XHR, WebSocket and EventSource destinations. This is our
  **exfiltration guard**: with `connect-src 'self'` plus the pinned CDN, the page can't post the
  résumé anywhere else, even through a bug or a malicious dependency.
- `worker-src` controls Worker sources. It falls back to `child-src`, then `script-src`, then
  `default-src`.
- `default-src` is the fallback for fetch directives that aren't set.
- `form-action 'none'` blocks form submissions.

## Project policy (served from netlify.toml `[[headers]]`)
```
default-src 'self';
script-src 'self' 'wasm-unsafe-eval' https://cdn.jsdelivr.net;
connect-src 'self' https://cdn.jsdelivr.net;
worker-src 'self' blob:;
style-src 'self'; img-src 'self' data:;
form-action 'none'; base-uri 'none'; object-src 'none'
```
- If Pyodide is self-hosted, drop `https://cdn.jsdelivr.net` from both directives.
- No `'unsafe-eval'` and no `'unsafe-inline'` scripts. Test in the deploy preview: CSP violations show
  in the browser console.
