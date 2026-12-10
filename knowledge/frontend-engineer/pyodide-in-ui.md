# Pyodide in the UI: loading, data, rendering

Sources:
- MDN Fetch API: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
- MDN `<progress>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/progress
- MDN ARIA live regions: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/ARIA_Live_Regions
- Pyodide getting started: https://pyodide.org/en/stable/usage/quickstart.html

## Loading states
`idle → loading-runtime → loading-nltk → ready → analyzing → done | error`
- Start loading Pyodide **as soon as the page loads** (in the worker) so it's ready by the time the
  user pastes. Disable the Analyze button until `ready`, with a visible reason.
- Show progress with `<progress>` and a polite live region (see the ux-designer notes).

## Static data
- `fetch("data/skills.json")`, `data/stats.json`, `data/postings.json`, same origin, so they're CSP `connect-src 'self'`.
- Check `response.ok` before `.json()`, and show a friendly error if data is missing.

## Rendering
- Top-skills chart from `skills.json` `demand` (top 20, bar chart, sorted, % of postings; see the
  data-visualization skill). The chart must be readable without color alone.
- Results: two lists, **You have** and **Missing (ranked by demand)**, each item showing the skill
  label and its `pct_postings`.
- Insert text with `textContent`, never `innerHTML` with résumé-derived strings (XSS).
- Mobile first. Works without a bundler: plain ES modules are fine on Netlify.
