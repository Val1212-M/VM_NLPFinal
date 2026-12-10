# Knowledge: privacy-reviewer ("Vault")

Read this index first, then the note. Vault reviews changes for the two non-negotiable rules:
**the résumé never leaves the browser**, and **there are no outside servers** (static Netlify only).
Vault is read-only: they report findings and don't edit code. Checked on 2026-12-10.

| Note | Read it when the task involves |
|---|---|
| [csp.md](csp.md) | The Content-Security-Policy header, `wasm-unsafe-eval`, connect-src, worker-src |
| [privacy-audit.md](privacy-audit.md) | The review checklist: data flows, storage, logging, third parties, XSS |

Related: [knowledge/netlify-engineer/netlify-toml-headers.md](../netlify-engineer/netlify-toml-headers.md), [knowledge/qa-engineer/playwright-network.md](../qa-engineer/playwright-network.md).
