// UI for the Résumé ↔ Job Posting Matcher.
// * Dashboard: renders site/data/stats.json + skills.json (built by spaCy + NLTK on Netlify).
// * Résumé: sends the text to the Pyodide worker with postMessage. No network request, storage
//   or log ever contains it. All dynamic text is inserted with textContent (never innerHTML).

const $ = (sel) => document.querySelector(sel);

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k === "text") node.textContent = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) if (c != null) node.append(c);
  return node;
}

function clear(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

// Horizontal bar list. items: [{label, value, display, tag}]
function bars(container, items, { max } = {}) {
  clear(container);
  const top = max || Math.max(1, ...items.map((i) => i.value));
  for (const item of items) {
    const fill = el("span", { class: "bar-fill" });
    fill.style.width = `${Math.max(2, (100 * item.value) / top)}%`; // CSSOM, allowed by CSP
    const label = el("span", { class: "bar-label", text: item.label });
    if (item.tag) label.append(" ", el("span", { class: "tag", text: item.tag }));
    container.append(
      el("li", {},
        label,
        el("span", { class: "bar-track", "aria-hidden": "true" }, fill),
        el("span", { class: "bar-value", text: item.display ?? String(item.value) })));
  }
}

async function getJSON(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`);
  return res.json();
}

// ------------------------------------------------------------------ dashboard
let skillsData = null;

function renderSkills(family) {
  const items = family ? skillsData.by_family[family] : skillsData.demand;
  bars($("#chart-skills"), items.slice(0, 20).map((d) => ({
    label: d.skill, value: d.pct, display: `${d.pct}%`, tag: skillsData.label[d.skill]?.replace("_", " ").toLowerCase(),
  })), { max: 100 });
}

function renderDashboard(stats, skills) {
  skillsData = skills;
  document.querySelectorAll('[data-bind="n_postings"]').forEach((n) => { n.textContent = String(stats.n_postings); });
  const fams = stats.families.map((f) => `${f.family} (${f.count})`).join(", ");
  $("#dash-meta").textContent =
    `${stats.n_postings} postings across ${stats.families.length} job families: ${fams}. ` +
    `${skills.vocab.length} skills in the vocabulary. Built ${stats.generated_at.replace("T", " ").replace("Z", " UTC")}.`;

  const sel = $("#family-select");
  for (const f of Object.keys(skills.by_family)) sel.append(el("option", { value: f, text: f }));
  sel.addEventListener("change", () => renderSkills(sel.value));
  renderSkills("");

  const sb = stats.collocations.skill_bigrams.concat(stats.collocations.skill_trigrams)
    .sort((a, b) => b.llr - a.llr).slice(0, 15);
  bars($("#chart-colloc"), sb.map((c) => ({
    label: c.phrase === c.skill ? c.phrase : `${c.phrase} → ${c.skill}`, value: c.llr, display: `LLR ${Math.round(c.llr)}`,
  })));
  const raw = $("#list-raw-colloc");
  for (const [p, s, f] of stats.collocations.bigrams.slice(0, 10).concat(stats.collocations.trigrams.slice(0, 5))) {
    raw.append(el("li", { text: `${p} (LLR ${Math.round(s)}, seen ${f}×)` }));
  }
  bars($("#chart-words"), stats.top_words.slice(0, 15).map((w) => ({
    label: w.word, value: w.count, tag: w.is_skill ? "skill" : null,
  })));
  bars($("#chart-ruler"), stats.spacy_skills.slice(0, 15).map((s) => ({
    label: s.skill, value: s.count, tag: s.label.replace("_", " ").toLowerCase(),
  })));
  bars($("#chart-titles"), stats.job_titles.slice(0, 10).map((t) => ({ label: t.title, value: t.count })));
  bars($("#chart-companies"), stats.top_companies.slice(0, 10).map((c) => ({ label: c.name, value: c.count })));
  bars($("#chart-locations"), stats.top_locations.slice(0, 10).map((c) => ({ label: c.name, value: c.count })));
  bars($("#chart-chunks"), stats.noun_chunks.slice(0, 12).map((c) => ({ label: c.chunk, value: c.count })));
  $("#company-check").textContent =
    `Check: the posting's own company name was among its ORG entities in ${stats.ner_checks.company_found_pct}% of postings.`;
  $("#work-modes").textContent = "Work modes (EntityRuler): " +
    stats.work_modes.map((m) => `${m.mode} ${m.count}`).join(", ") + `. Salary mentioned (MONEY) in ${stats.salary_mentions} postings.`;

  const kv = $("#agree-kv");
  const a = stats.agreement;
  kv.append(el("dt", { text: "Mean Jaccard overlap" }), el("dd", { text: a.mean_jaccard.toFixed(3) }),
    el("dt", { text: "Postings with identical skill sets" }), el("dd", { text: `${a.identical_sets_pct}%` }));
  const chips = (ul, list) => {
    if (!list.length) ul.append(el("li", { class: "muted", text: "none" }));
    for (const s of list) ul.append(el("li", { text: `${s.skill} (${s.postings})` }));
  };
  chips($("#agree-nltk"), a.nltk_only);
  chips($("#agree-spacy"), a.spacy_only);

  return getJSON("data/candidates.json").then((c) => {
    const ol = $("#list-cand");
    for (const x of c.candidates.slice(0, 12)) {
      ol.append(el("li", { text: `${x.phrase} (${x.kind}, LLR ${Math.round(x.llr)}, noun chunk in ${x.noun_chunk_postings} postings) · ${x.decision}` }));
    }
  }).then(() => renderExample(stats.example));
}

function renderExample(ex) {
  const p = $("#ent-example");
  clear(p);
  const labels = new Set();
  let pos = 0;
  for (const [start, end, label] of ex.ents) {
    if (start < pos) continue;
    p.append(document.createTextNode(ex.text.slice(pos, start)));
    const mark = el("mark", { class: `ent ent-${label.toLowerCase()}` }, ex.text.slice(start, end));
    mark.append(el("span", { class: "ent-label", text: label }));
    p.append(mark);
    labels.add(label);
    pos = end;
  }
  p.append(document.createTextNode(ex.text.slice(pos)));
  const legend = $("#ent-legend");
  for (const l of [...labels].sort()) legend.append(el("span", { class: `ent ent-${l.toLowerCase()}`, text: l }));
}

Promise.all([getJSON("data/stats.json"), getJSON("data/skills.json")])
  .then(([stats, skills]) => renderDashboard(stats, skills))
  .catch((err) => { $("#dash-meta").textContent = `Could not load the dashboard data (${err.message}).`; });

// ------------------------------------------------------------------ résumé matcher
const statusBox = $("#engine-status");
const errorBox = $("#engine-error");
const analyzeBtn = $("#analyze-btn");
const textarea = $("#resume-text");
let engineReady = false;
let requestId = 0;

function setStatus(msg) { statusBox.textContent = msg; }
function showError(msg) { errorBox.hidden = false; errorBox.textContent = msg; }

const worker = new Worker(new URL("./nlp-worker.mjs", import.meta.url), { type: "module" });
setStatus("Starting Python in your browser… The first visit downloads about 14 MB (Pyodide and NLTK); " +
  "your browser caches it for later visits. The dashboard above works without it.");
const slowTimer = setTimeout(() => {
  if (!engineReady) setStatus(`${statusBox.textContent} Still loading: a slow connection can take a minute.`);
}, 30000);

worker.onmessage = ({ data }) => {
  if (data.type === "status") {
    setStatus(`Loading (step ${{ runtime: 1, nltk: 2, data: 3 }[data.stage] || 1} of 3): ${data.message}`);
  } else if (data.type === "ready") {
    engineReady = true;
    clearTimeout(slowTimer);
    analyzeBtn.disabled = false;
    setStatus(`Python ready: Pyodide ${data.pyodide} with NLTK ${data.nltk}, ${data.vocab} skills loaded in ${data.seconds} s. ` +
      "Paste your résumé or try the sample.");
  } else if (data.type === "result") {
    if (data.id === requestId) renderResults(data.result);
  } else if (data.type === "error") {
    clearTimeout(slowTimer);
    if (!engineReady) {
      setStatus("Python could not start, so the résumé check is unavailable. The dashboard still works.");
      showError(`The in-browser Python engine failed to load (${data.message}). Check your connection or try another browser.`);
    } else {
      showError(data.message);
    }
    analyzeBtn.textContent = "Analyze";
    analyzeBtn.disabled = !engineReady;
  }
};
worker.onerror = () => {
  if (!engineReady) {
    setStatus("Python could not start, so the résumé check is unavailable. The dashboard still works.");
    showError("The in-browser Python engine failed to load. Check your connection or try another browser.");
  }
};

$("#resume-form").addEventListener("submit", (e) => {
  e.preventDefault();
  errorBox.hidden = true;
  const text = textarea.value;
  if (!text.trim()) { showError("Paste some résumé text first, or click “Try a sample résumé”."); textarea.focus(); return; }
  if (!engineReady) return;
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing…";
  requestId += 1;
  worker.postMessage({ type: "analyze", id: requestId, text });
});

$("#sample-btn").addEventListener("click", async () => {
  try {
    const res = await fetch("data/sample_resume.txt");
    textarea.value = await res.text();
    errorBox.hidden = true;
    if (engineReady) $("#resume-form").requestSubmit();
    else setStatus(`${statusBox.textContent} The sample is loaded; it will be ready to analyze when Python finishes loading.`);
  } catch {
    showError("Could not load the sample résumé.");
  }
});

$("#file-input").addEventListener("change", (e) => {
  const file = e.target.files && e.target.files[0];
  if (!file) return;
  const reader = new FileReader(); // local read only, nothing is uploaded
  reader.onload = () => { textarea.value = String(reader.result || ""); };
  reader.readAsText(file);
  e.target.value = "";
});

$("#clear-btn").addEventListener("click", () => {
  textarea.value = "";
  $("#results").hidden = true;
  errorBox.hidden = true;
  textarea.focus();
});

function renderResults(r) {
  analyzeBtn.disabled = false;
  analyzeBtn.textContent = "Analyze";
  const box = $("#results");
  box.hidden = false;
  $("#score-num").textContent = String(Math.round(r.match_score));
  $("#score-meter").value = r.match_score;
  $("#score-n").textContent = String(r.top_n);

  const fit = $("#fit-list");
  clear(fit);
  for (const f of r.families.slice(0, 3)) {
    fit.append(el("li", { text: `${f.family}: ${f.fit}% fit` + (f.missing.length ? ` (to add: ${f.missing.slice(0, 3).join(", ")})` : "") }));
  }

  const have = $("#have-list");
  clear(have);
  if (!r.have.length) have.append(el("li", { class: "muted", text: "No skills from our list were found." }));
  for (const h of r.have) {
    const li = el("li", {}, el("span", { class: "sk", text: `✓ ${h.skill}` }),
      el("span", { class: "pct", text: `${h.pct}% of postings` }));
    if (h.evidence) {
      li.append(el("q", { class: "evidence" }, h.evidence.before, el("mark", { text: h.evidence.match }), h.evidence.after));
    }
    have.append(li);
  }
  const missing = $("#missing-list");
  clear(missing);
  for (const m of r.missing) {
    missing.append(el("li", {}, el("span", { class: "sk", text: m.skill }),
      el("span", { class: "pct", text: `${m.pct}% of postings` })));
  }
  const posts = $("#postings-list");
  clear(posts);
  for (const p of r.top_postings) {
    posts.append(el("li", { text: `${p.title}, ${p.company} (${p.location}): you have ${p.overlap}% of its skills` +
      (p.shared.length ? ` (${p.shared.join(", ")})` : "") }));
  }
  $("#results-meta").textContent =
    `Analysed ${r.n_words} words in ${r.elapsed_ms} ms with NLTK in this browser tab. Nothing was uploaded.`;
  box.focus();
}
