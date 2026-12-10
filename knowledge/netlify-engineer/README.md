# Knowledge: netlify-engineer ("Relay")

Read this index first, then open the note for the task. These notes come from the official Netlify
documentation (docs.netlify.com) and were checked on 2026-12-10. Project rule: **static site only**.
Python runs at build time; there are no functions and no outside servers.

| Note | Read it when the task involves |
|---|---|
| [build-and-python.md](build-and-python.md) | Build image, Python version, `requirements.txt` install, build command |
| [netlify-toml-headers.md](netlify-toml-headers.md) | `netlify.toml` structure, `[build]`, contexts, `[[headers]]` (CSP, caching) |
| [functions-limits.md](functions-limits.md) | Why there are no Python functions, and what to say if someone asks for a backend |

Project context: [docs/04-netlify-and-pyodide.md](../../docs/04-netlify-and-pyodide.md).
