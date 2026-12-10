"""Browser-side résumé matcher (runs in Pyodide 314.0.8 with nltk 3.9.4, and in CPython for tests).

The résumé text only ever exists in this process's memory. This module does no I/O except
reading the two build files passed to ``init`` (from Pyodide's in-memory file system), and it
never prints or logs résumé text.

Skill extraction is ``textutils.SkillIndex.extract``: the exact function the Netlify build
used to count skill demand (tokenizer parity, docs/05-architecture.md §1 and §4).
"""

import json
import re
import time

from textutils import SkillIndex, normalise

TOP_N = 30          # coverage is measured against the 30 most in-demand skills
MISSING_SHOWN = 15  # how many missing skills to return
FAMILY_TOP = 15     # per-family fit uses that family's 15 most in-demand skills

_state = {}


def _load(path_or_json):
    if path_or_json.lstrip().startswith(("{", "[")):
        return json.loads(path_or_json)
    with open(path_or_json, encoding="utf-8") as f:
        return json.load(f)


def init(skills_path, postings_path=None):
    """Load skills.json (and optionally postings.json) produced by scripts/build_index.py."""
    data = _load(skills_path)
    index = SkillIndex(data)
    surfaces = {}
    for alias, sid in data.get("aliases", {}).items():
        surfaces.setdefault(sid, []).append(alias)
    for sid in data["vocab"]:
        surfaces.setdefault(sid, []).insert(0, sid)
    _state.update(
        data=data,
        index=index,
        demand=data["demand"],
        pct={d["skill"]: d["pct"] for d in data["demand"]},
        by_family=data.get("by_family", {}),
        surfaces=surfaces,
        cs_surface={sid: s for s, sid in data.get("case_sensitive", {}).items()},
        postings=_load(postings_path)["postings"] if postings_path else [],
    )
    return len(index.vocab)


def _evidence(text, sid):
    """Return a short snippet of the résumé around the first mention of ``sid`` (for display
    in this browser tab only)."""
    patterns = []
    if sid in _state["cs_surface"]:
        patterns.append(re.compile(r"(?<![A-Za-z0-9])" + re.escape(_state["cs_surface"][sid]) + r"(?![A-Za-z0-9])"))
    for form in sorted(_state["surfaces"].get(sid, []), key=len, reverse=True):
        if sid in _state["index"].ambiguous and form == sid:
            continue
        words = [re.escape(w) for w in re.split(r"[ /\-]", form) if w]
        if words:
            patterns.append(re.compile(r"(?<![a-z0-9])" + r"[\s/\-]+".join(words) + r"(?![a-z0-9])", re.I))
    if _state["index"].category.get(sid) == "soft":
        stem = sid.split(" ")[0][:5]
        patterns.append(re.compile(r"\b" + re.escape(stem) + r"\w*", re.I))
    for pat in patterns:
        m = pat.search(text)
        if m:
            a, b = max(0, m.start() - 40), min(len(text), m.end() + 40)
            return {
                "before": ("…" if a > 0 else "") + text[a:m.start()].replace("\n", " "),
                "match": text[m.start():m.end()],
                "after": text[m.end():b].replace("\n", " ") + ("…" if b < len(text) else ""),
            }
    return None


def _weighted_cov(have, items):
    total = sum(i["pct"] for i in items)
    if not total:
        return 0.0
    return round(100.0 * sum(i["pct"] for i in items if i["skill"] in have) / total, 1)


def analyze(text):
    """Analyse résumé text. Returns a JSON string (easy to pass from Pyodide to JavaScript)."""
    t0 = time.perf_counter()
    text = normalise(text)
    index, pct = _state["index"], _state["pct"]
    have = set(index.extract(text))
    cat = index.category
    have_list = sorted(have, key=lambda s: (-pct.get(s, 0.0), s))
    top = _state["demand"][:TOP_N]
    missing = [d for d in _state["demand"] if d["skill"] not in have][:MISSING_SHOWN]
    families = []
    for fam, items in sorted(_state["by_family"].items()):
        items = items[:FAMILY_TOP]
        families.append({"family": fam, "fit": _weighted_cov(have, items),
                         "missing": [i["skill"] for i in items if i["skill"] not in have][:5]})
    families.sort(key=lambda f: (-f["fit"], f["family"]))
    ranked = []
    for p in _state["postings"]:
        ps = set(p["skills"])
        if ps:
            ranked.append((round(100.0 * len(ps & have) / len(ps), 1), p))
    ranked.sort(key=lambda x: (-x[0], x[1]["id"]))
    result = {
        "match_score": _weighted_cov(have, top),
        "top_n": len(top),
        "have": [{"skill": s, "pct": pct.get(s, 0.0), "category": cat.get(s, ""),
                  "evidence": _evidence(text, s)} for s in have_list],
        "missing": [{"skill": d["skill"], "pct": d["pct"], "category": cat.get(d["skill"], "")} for d in missing],
        "families": families,
        "top_postings": [{"id": p["id"], "title": p["title"], "company": p["company"],
                          "location": p["location"], "overlap": o,
                          "shared": sorted(set(p["skills"]) & have)} for o, p in ranked[:5]],
        "n_words": len(text.split()),
        "elapsed_ms": round(1000 * (time.perf_counter() - t0), 1),
    }
    return json.dumps(result, ensure_ascii=False)
