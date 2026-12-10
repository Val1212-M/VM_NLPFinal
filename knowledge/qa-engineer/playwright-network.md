# Playwright: E2E and the network privacy test

Sources:
- Playwright Network (Python): https://playwright.dev/python/docs/network
- Playwright Test assertions: https://playwright.dev/python/docs/test-assertions
- pytest-playwright: https://playwright.dev/python/docs/test-runners

## Facts
- `page.on("request", handler)` sees every request; `page.on("response", ...)` sees responses.
- `page.route(pattern, handler)` intercepts requests: `route.abort()` or `route.continue_()`.
- `with page.expect_response(url_or_predicate) as info: ...` waits for a specific response.
- `expect(locator).to_have_text(...)` auto-waits (web-first assertions).

## The privacy test (must pass before every deploy)
```python
SECRET = "ZEBRA-CANARY-7731"   # unique marker inside the pasted résumé
def test_resume_never_leaves_browser(page, base_url):
    leaked = []
    def check(req):
        body = req.post_data or ""
        if SECRET in req.url or SECRET in body: leaked.append(req.url)
        if req.method != "GET": leaked.append(f"{req.method} {req.url}")
    page.on("request", check)
    page.goto(base_url)
    page.get_by_label("Paste your résumé").fill(f"Python SQL {SECRET}")
    page.get_by_role("button", name="Analyze").click()
    expect(page.get_by_role("heading", name="Skills you have")).to_be_visible(timeout=120_000)
    assert leaked == []
```
- Also assert that all requests go to same-origin or the pinned Pyodide CDN.
- The first Pyodide load is slow: use generous timeouts on the first assertion only.
