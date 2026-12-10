# Privacy audit checklist

Sources:
- MDN Web Storage: https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API
- OWASP XSS Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html
- Netlify Functions overview (no Python functions): https://docs.netlify.com/build/functions/overview/

## Checklist (answer every item PASS/FAIL with file:line evidence)
1. **Network:** no `fetch`/XHR/`sendBeacon`/WebSocket/form post carries résumé text. Grep for
   `fetch(`, `sendBeacon`, `XMLHttpRequest`, `WebSocket`, `<form`.
2. **Storage:** résumé text isn't written to `localStorage`, `sessionStorage`, IndexedDB, cookies or
   the URL/hash. (An explicit, opt-in "remember my résumé" would need a separate decision.)
3. **Logging:** no `console.log` of résumé text or results; no analytics or third-party scripts.
4. **Third parties:** the only external origin is the pinned Pyodide CDN (or none if self-hosted).
5. **Server code:** no `netlify/functions/`, `edge-functions/` or server frameworks (static-only rule).
6. **CSP** present and matches csp.md; `connect-src` contains no wildcard.
7. **XSS:** résumé-derived strings render with `textContent`, never `innerHTML`.
8. **Copy:** the UI privacy statement matches actual behaviour.
9. **Tests:** the Playwright canary test (qa-engineer) exists and passes.
10. **Data licensing:** committed postings have source/license fields (see knowledge/skills-taxonomy-curator/licenses.md).

## Output
A table `# | Check | PASS/FAIL | Evidence | Fix owner`, then a verdict: **APPROVE** or **BLOCK**.
