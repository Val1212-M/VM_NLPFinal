# netlify.toml and headers

Sources:
- File-based configuration: https://docs.netlify.com/build/configure-builds/file-based-configuration/
- Custom headers: https://docs.netlify.com/routing/headers/

## Structure (from the docs)
```toml
"$schema" = "https://open-api.netlify.com/netlify.schema.json"   # optional, editor validation

[build]
  base    = ""                  # directory to change into before building
  publish = "site"               # directory to deploy (relative to base)
  command = "python scripts/build_index.py"
  [build.environment]
    PYTHON_VERSION = "3.12"

[context.deploy-preview]        # overrides for PR previews; also production, branch-deploy, <branch name>
  [context.deploy-preview.environment]
    BUILD_LOG_LEVEL = "debug"     # example: more verbose build output on previews

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
```
- Settings in `netlify.toml` override the UI settings for the same keys.
- **`[[headers]]` rules aren't context-aware**: they apply to every deploy context.
- Header rules match paths with `for`; `*` splat wildcards are allowed. Several matching rules
  combine their headers.

## Project headers
```toml
[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "no-referrer"
    Content-Security-Policy = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval' https://cdn.jsdelivr.net; connect-src 'self' https://cdn.jsdelivr.net; worker-src 'self' blob:; style-src 'self'; img-src 'self' data:; form-action 'none'"

[[headers]]
  for = "/data/*"
  [headers.values]
    Cache-Control = "public, max-age=3600"
```
- The CSP is owned by privacy-reviewer (knowledge/privacy-reviewer/csp.md). Coordinate before changing it.
