# Functions: why this project has none

Sources:
- Functions overview: https://docs.netlify.com/build/functions/overview/
- Edge Functions overview: https://docs.netlify.com/edge-functions/overview/

## Facts
- Netlify Functions support **TypeScript/JavaScript and Go** (Lambda-compatible). **Python is not
  supported** for Netlify Functions.
- Edge Functions run on **Deno** (TS/JS).
- Functions default to 1024 MB memory and have execution time limits. Not relevant here.

## Project position
- The résumé is analysed in the browser (Pyodide). Job-posting analysis happens at build time.
  So **no function is needed**, and adding one would break the "résumé never leaves the browser"
  promise.
- If someone asks for a server feature, answer: "Out of scope: static-only (see CLAUDE.md). Can it
  be precomputed at build time, or run in the browser?"
