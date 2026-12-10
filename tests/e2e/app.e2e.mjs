// End-to-end checks with Playwright (Node API, Chromium).
//
//   node tests/e2e/app.e2e.mjs <baseURL> [expected-sample.json]
//
// Environment:
//   PYODIDE_LOCAL_DIR  optional. A folder holding the Pyodide 314.0.8 release files (pyodide.mjs,
//                      pyodide.asm.mjs/.wasm, python_stdlib.zip, pyodide-lock.json and the nltk +
//                      regex wheels). Requests to the pinned jsDelivr URL are then answered from that
//                      folder, so the real in-browser path runs even where the CDN is blocked.
//                      Without it, the CDN is used as-is (on Netlify it works; in a sandbox that
//                      blocks it, the test checks the graceful error state instead).
//   CHROME_PATH        optional Chromium/Chrome executable (default: Playwright's bundled browser,
//                      falling back to /usr/bin/google-chrome).
//
// Privacy canary (knowledge/qa-engineer/playwright-network.md): a unique marker inside the pasted
// résumé must never appear in any request URL or body; no request may use a method other than GET;
// every request must go to the site itself or the pinned Pyodide CDN path; and no request at all
// may happen after the Analyze click.

import fs from "node:fs";
import path from "node:path";
import { execSync } from "node:child_process";
import { createRequire } from "node:module";

// Use a local or global Playwright install (no `npx playwright install` needed).
const require = createRequire(import.meta.url);
let playwright;
try { playwright = require("playwright"); } catch {
  playwright = require(path.join(execSync("npm root -g").toString().trim(), "playwright"));
}
const { chromium } = playwright;

const BASE = process.argv[2] || "http://127.0.0.1:8765";
const EXPECTED = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], "utf8")) : null;
const LOCAL = process.env.PYODIDE_LOCAL_DIR || "";
const CDN = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const CANARY = "ZEBRA-CANARY-7731";

const results = [];
function check(name, ok, detail = "") {
  results.push({ name, ok: !!ok, detail });
  console.log(`${ok ? "PASS" : "FAIL"}  ${name}${detail ? `  (${detail})` : ""}`);
}

async function launch() {
  const opts = { headless: true };
  if (process.env.CHROME_PATH) return chromium.launch({ ...opts, executablePath: process.env.CHROME_PATH });
  try { return await chromium.launch(opts); } catch { return chromium.launch({ ...opts, executablePath: "/usr/bin/google-chrome" }); }
}

const browser = await launch();
const context = await browser.newContext();
const requests = [];
const cspViolations = [];
const consoleTexts = [];
context.on("request", (req) => requests.push({ url: req.url(), method: req.method(), body: req.postData() || "", t: Date.now() }));

if (LOCAL) {
  const types = { ".mjs": "text/javascript", ".js": "text/javascript", ".wasm": "application/wasm", ".json": "application/json", ".zip": "application/zip", ".whl": "application/zip" };
  await context.route(`${CDN}**`, async (route) => {
    const name = route.request().url().slice(CDN.length).split("?")[0];
    const file = path.join(LOCAL, name);
    if (!fs.existsSync(file)) return route.fulfill({ status: 404, body: "not found" });
    await route.fulfill({ status: 200, body: fs.readFileSync(file), headers: {
      "content-type": types[path.extname(file)] || "application/octet-stream", "access-control-allow-origin": "*" } });
  });
}

const page = await context.newPage();
page.on("console", (m) => { const t = m.text(); consoleTexts.push(t); if (/Content Security Policy/i.test(t)) cspViolations.push(t); });
page.on("pageerror", (e) => consoleTexts.push(`pageerror: ${e.message}`));

// 1. Dashboard renders from the static JSON ---------------------------------------------------
await page.goto(BASE + "/");
const status = page.locator("#engine-status");
const firstStatus = await status.textContent();
check("loading message is shown while Pyodide starts", /Starting Python|Loading/.test(firstStatus || ""), (firstStatus || "").slice(0, 70));
await page.waitForFunction(() => document.querySelectorAll("#chart-skills li").length >= 10, null, { timeout: 15000 });
for (const id of ["chart-skills", "chart-colloc", "chart-words", "chart-ruler", "chart-titles", "chart-companies", "chart-locations", "chart-chunks"]) {
  const n = await page.locator(`#${id} li`).count();
  check(`dashboard panel #${id} has rows`, n >= 3, `${n} rows`);
}
const panelBadges = await page.$$eval("article.panel", (ps) => ps.map((p) => p.querySelector("header .badge")?.textContent || ""));
check("every dashboard panel carries an NLTK / spaCy source badge", panelBadges.length >= 10 && panelBadges.every((b) => /NLTK|spaCy/.test(b)), panelBadges.join(" | "));
check("panels from both libraries are present", panelBadges.some((b) => b === "NLTK") && panelBadges.some((b) => b === "spaCy"));
await page.selectOption("#family-select", { index: 1 });
check("job-family selector updates the skills chart", (await page.locator("#chart-skills li").count()) >= 5);
check("spaCy entity example rendered", (await page.locator("#ent-example mark").count()) >= 5);

// 2. Resources page linked from header and footer --------------------------------------------
check("Resources link in header", (await page.locator('header nav a[href="resources.html"]').count()) === 1);
check("Resources link in footer", (await page.locator('footer a[href="resources.html"]').count()) === 1);
const rp = await context.newPage();
await rp.goto(BASE + "/resources.html");
const hrefs = await rp.$$eval("main a", (as) => as.map((a) => a.href));
const required = {
  "NLTK docs": /nltk\.org/, "spaCy docs": /spacy\.io\/usage/, "en_core_web_sm model page": /spacy\.io\/models\/en/,
  "Pyodide docs": /pyodide\.org/, "Netlify build config": /docs\.netlify\.com\/configure-builds/, "Netlify Python": /available-software-at-build-time/,
  "dataset source": /postings_sample\.jsonl/, "GitHub repo": /^https:\/\/github\.com\/Val1212-M\/VM_NLPFinal\/?$/,
  "step-by-step guide": /^https:\/\/claude\.ai\/artifact\/K55JqCeSxXULMmzki6yv73$/,
};
for (const [name, re] of Object.entries(required)) check(`Resources lists ${name}`, hrefs.some((h) => re.test(h)));
await rp.close();

// 3. Live résumé box ------------------------------------------------------------------------------
let ready = false;
try {
  await page.waitForFunction(() => /Python ready|could not start/.test(document.querySelector("#engine-status").textContent), null, { timeout: 120000 });
  ready = /Python ready/.test(await status.textContent());
} catch { /* timeout */ }
const statusText = (await status.textContent()) || "";
if (!ready) {
  const errVisible = await page.locator("#engine-error").isVisible();
  check("Pyodide failed to load: error state is shown and Analyze stays disabled",
    errVisible && (await page.locator("#analyze-btn").isDisabled()), statusText.slice(0, 90));
  console.log("NOTE  Pyodide did not load (CDN unreachable?). The in-browser analysis was not exercised in this run.");
} else {
  check("Pyodide + NLTK loaded in the browser", true, statusText.slice(0, 90));
  check("Analyze button enabled when Python is ready", await page.locator("#analyze-btn").isEnabled());

  // Sample résumé button
  await page.click("#sample-btn");
  await page.locator("#results").waitFor({ state: "visible", timeout: 30000 });
  const sampleHave = await page.$$eval("#have-list .sk", (xs) => xs.map((x) => x.textContent.replace("✓ ", "")));
  const sampleScore = Number(await page.locator("#score-num").textContent());
  check("Try a sample résumé shows results", sampleHave.length >= 5, `${sampleHave.length} skills, score ${sampleScore}`);
  check("missing-skills list shown", (await page.locator("#missing-list li").count()) >= 5);
  if (EXPECTED) {
    const same = JSON.stringify(sampleHave) === JSON.stringify(EXPECTED.have) && sampleScore === Math.round(EXPECTED.match_score);
    check("browser (Pyodide) result equals CPython result for the sample résumé (parity)", same,
      same ? "identical" : `browser ${JSON.stringify(sampleHave)} vs cpython ${JSON.stringify(EXPECTED.have)}`);
  }

  // Privacy canary
  const before = requests.length;
  await page.fill("#resume-text", `Data analyst. Python, SQL, Tableau and machine learning. Secret marker ${CANARY}.`);
  await page.click("#analyze-btn");
  await page.waitForFunction(() => document.querySelector("#results-meta").textContent.includes("Analysed 11 words"), null, { timeout: 30000 });
  const haveCanary = await page.$$eval("#have-list .sk", (xs) => xs.map((x) => x.textContent.replace("✓ ", "")));
  check("pasted résumé analysed ('Skills you have' populated)", haveCanary.includes("python") && haveCanary.includes("machine learning"), haveCanary.join(", "));
  await page.waitForTimeout(1500);
  check("no network request after clicking Analyze", requests.length === before, `${requests.length - before} new requests`);
}

// 4. Global privacy / static-only assertions over every request of the session -----------------
const origin = new URL(BASE).origin;
const leaks = requests.filter((r) => r.url.includes(CANARY) || r.body.includes(CANARY));
const nonGet = requests.filter((r) => r.method !== "GET");
const foreign = requests.filter((r) => !r.url.startsWith(origin + "/") && !r.url.startsWith(CDN));
check("canary never appears in any request URL or body", leaks.length === 0, `${requests.length} requests checked`);
check("only GET requests", nonGet.length === 0, nonGet.map((r) => `${r.method} ${r.url}`).join(", "));
check("requests go only to this site or the pinned Pyodide CDN", foreign.length === 0, foreign.map((r) => r.url).join(", "));
check("no CSP violations reported", cspViolations.length === 0, cspViolations.join(" | ").slice(0, 200));
check("browser console never contains the résumé text", !consoleTexts.some((t) => t.includes(CANARY)));
const storage = await page.evaluate(() => JSON.stringify({ l: { ...localStorage }, s: { ...sessionStorage }, c: document.cookie, u: location.href }));
check("résumé text not in localStorage, sessionStorage, cookies or URL", !storage.includes(CANARY) && !storage.includes("Secret marker"));

await browser.close();
const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length}/${results.length} checks passed; Pyodide ${ready ? "loaded" : "NOT loaded"}.`);
fs.writeFileSync(process.env.E2E_REPORT || "/dev/null", JSON.stringify({ ready, results }, null, 2));
process.exit(failed.length ? 1 : 0);
