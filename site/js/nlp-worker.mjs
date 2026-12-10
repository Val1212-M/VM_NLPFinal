// Web Worker: Pyodide 314.0.8 + NLTK 3.9.4 run the résumé matcher off the main thread.
//
// Privacy: the résumé text arrives only through postMessage, is passed to Python in memory,
// and is never sent over the network, stored or logged. The only network requests this worker
// makes are GETs for static files: the pinned Pyodide runtime + nltk/regex wheels, and our own
// py/*.py and data/*.json. They happen before any résumé text exists.
// Docs: https://pyodide.org/en/stable/usage/webworker.html
//       https://pyodide.org/en/stable/usage/loading-packages.html

const PYODIDE_VERSION = "314.0.8";
const INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;
const APP_DIR = "/home/pyodide/app";
const FILES = [
  ["py/textutils.py", "textutils.py"],
  ["py/matcher.py", "matcher.py"],
  ["data/skills.json", "skills.json"],
  ["data/postings.json", "postings.json"],
];

let analyzeFn = null;
const quiet = () => {};

function status(stage, message) {
  self.postMessage({ type: "status", stage, message });
}

async function fetchText(rel) {
  const res = await fetch(new URL(`../${rel}`, import.meta.url));
  if (!res.ok) throw new Error(`Could not load ${rel} (HTTP ${res.status})`);
  return res.text();
}

async function boot() {
  const t0 = performance.now();
  status("runtime", `Downloading the Python runtime (Pyodide ${PYODIDE_VERSION})…`);
  const { loadPyodide } = await import(`${INDEX_URL}pyodide.mjs`);
  const pyodide = await loadPyodide({ indexURL: INDEX_URL, stdout: quiet, stderr: quiet });
  status("nltk", "Loading NLTK 3.9.4…");
  await pyodide.loadPackage("nltk", { messageCallback: quiet, errorCallback: quiet });
  status("data", "Loading the skill index built from the job postings…");
  const texts = await Promise.all(FILES.map(([rel]) => fetchText(rel)));
  pyodide.FS.mkdirTree(APP_DIR);
  FILES.forEach(([, name], i) => pyodide.FS.writeFile(`${APP_DIR}/${name}`, texts[i]));
  pyodide.runPython(`import sys\nsys.path.insert(0, "${APP_DIR}")`);
  const matcher = pyodide.pyimport("matcher");
  const nVocab = matcher.init(`${APP_DIR}/skills.json`, `${APP_DIR}/postings.json`);
  analyzeFn = matcher.analyze;
  const nltkVersion = pyodide.runPython("import nltk; nltk.__version__");
  self.postMessage({
    type: "ready", vocab: nVocab, nltk: nltkVersion, pyodide: pyodide.version,
    seconds: Math.round((performance.now() - t0) / 100) / 10,
  });
}

const ready = boot().catch((err) => {
  self.postMessage({ type: "error", message: String((err && err.message) || err) });
  throw err;
});

self.onmessage = async (event) => {
  const data = event.data || {};
  if (data.type !== "analyze") return;
  try {
    await ready;
    const json = analyzeFn(String(data.text || ""));
    self.postMessage({ type: "result", id: data.id, result: JSON.parse(json) });
  } catch (err) {
    // Never echo the résumé: report only a generic error message.
    self.postMessage({ type: "error", id: data.id, message: "The analysis failed. Please try again." });
  }
};
