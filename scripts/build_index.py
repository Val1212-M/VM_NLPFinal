"""Build step: spaCy + NLTK over the postings -> static JSON in site/data/.

Runs on Netlify at build time (Python 3.12, see netlify.toml) and locally:

    python scripts/build_index.py            # writes site/data/*.json, copies textutils.py
    python scripts/build_index.py --out DIR  # write the JSON somewhere else (tests)

Pipeline (docs/05-architecture.md §3):
 1. load postings + skill seed + job-title patterns
 2. spaCy: NER (ORG, GPE/LOC, MONEY), EntityRuler (SKILL/TOOL/SOFT_SKILL/JOB_TITLE/WORK_MODE),
    noun chunks + lemmas
 3. NLTK: shared RegexpTokenizer, stopwords, bigram/trigram collocations (likelihood ratio)
 4. merge: collocation AND noun chunk -> candidates.json (for human review)
 5. NLTK FreqDist / ConditionalFreqDist demand with the final vocabulary (MWETokenizer + aliases),
    cross-checked against the spaCy EntityRuler per posting (agreement)
 6. write skills.json, stats.json, postings.json, candidates.json; copy nlp/textutils.py to site/py/
 7. validate; exit non-zero if anything is badly off so a broken build never deploys
"""

import argparse
import json
import os
import shutil
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from nlp import nltk_stats, spacy_pipeline  # noqa: E402
from nlp.textutils import SkillIndex, normalise, tokenize  # noqa: E402

DATA = ROOT / "data"
SITE = ROOT / "site"
MAX_TOTAL_BYTES = 1_000_000
# Candidates are never auto-added: on our synthetic sample the only phrases that cleared an
# automatic threshold were template artefacts ("frontend architecture"), so every candidate goes
# to candidates.json for human review. "suggest" marks phrases whose last word is a typical skill
# head; "review" marks the rest (often benefits boilerplate or company names NER missed).
SKILL_HEADS = {"analysis", "analytics", "modeling", "modelling", "learning", "engineering", "testing",
               "design", "development", "processing", "visualization", "architecture", "automation",
               "optimization", "forecasting", "security", "research", "management"}
MIN_CANDIDATE_POSTINGS = 5


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_json(path, obj):
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)
    path.write_text(text + "\n", encoding="utf-8")
    return len(text.encode("utf-8")) + 1


def generated_at():
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    when = datetime.fromtimestamp(int(epoch), timezone.utc) if epoch else datetime.now(timezone.utc)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ")


def fail(msg):
    print(f"BUILD FAILED: {msg}", file=sys.stderr)
    sys.exit(1)


def seed_dictionary(seed):
    """From skills_seed.jsonl: vocab ids, aliases, categories, labels, case-sensitive surfaces."""
    vocab, aliases, category, label, case_sensitive = set(), {}, {}, {}, {}
    for p in seed:
        sid = p["id"]
        vocab.add(sid)
        category[sid] = p["category"]
        label[sid] = p["label"]
        if isinstance(p["pattern"], list):
            case_sensitive[p["case_sensitive"]] = sid
        elif p["pattern"] != sid:
            aliases[p["pattern"]] = sid
    return vocab, aliases, category, label, case_sensitive


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=SITE / "data")
    args = ap.parse_args(argv)
    t0 = time.perf_counter()

    # 1. Load -----------------------------------------------------------------------------
    postings = read_jsonl(DATA / "postings_sample.jsonl")
    seed = read_jsonl(DATA / "skills_seed.jsonl")
    titles_patterns = read_jsonl(DATA / "job_titles.jsonl")
    if not postings:
        fail("no postings")
    for p in postings:
        for key in ("id", "title", "company", "location", "family", "source", "license", "text"):
            if not p.get(key):
                fail(f"posting {p.get('id')} lacks '{key}'")
    vocab, aliases, category, label, case_sensitive = seed_dictionary(seed)
    texts = [normalise(p["text"]) for p in postings]
    families = [p["family"] for p in postings]
    n = len(postings)

    # Aliases are matched on the shared token form; canonical ids must already be in that form.
    base = SkillIndex({"vocab": sorted(vocab), "aliases": aliases})
    for sid in sorted(vocab):
        if " ".join(tokenize(sid, base.keep)) != sid:
            fail(f"skill id '{sid}' is not in shared-tokenizer form")
    aliases = {" ".join(tokenize(a, base.keep)): sid for a, sid in aliases.items()}
    forms = set(vocab) | set(aliases)
    vocab_words = {w for f in forms for w in f.split(" ")}
    lemma_targets = {w for f in forms if " " in f for w in f.split(" ")} - {f for f in forms if " " not in f}
    print(f"[load] {n} postings, {len(vocab)} seed skills, {len(aliases)} aliases, "
          f"{len(titles_patterns)} title/work-mode patterns")

    # 2. spaCy ------------------------------------------------------------------------------
    nlp = spacy_pipeline.build_nlp(seed + titles_patterns)
    print(f"[spaCy] pipeline: {nlp.pipe_names}")
    sp, lemma_map, word_lemma = spacy_pipeline.analyse(
        nlp, texts, case_sensitive, {f.lower() for f in forms} | {s.lower() for s in case_sensitive},
        vocab_words, vocab_words, lemma_targets)
    print(f"[spaCy] done in {time.perf_counter() - t0:.1f}s; lemma map {len(lemma_map)} entries")

    # 3. NLTK collocations -----------------------------------------------------------------
    english, stop_source = nltk_stats.load_stopwords()
    domain = [w.strip() for w in (DATA / "domain_stopwords.txt").read_text(encoding="utf-8").splitlines() if w.strip()]
    stop = set(english) | set(domain)
    docs_tokens = [tokenize(t, base.keep) for t in texts]
    bigrams, trigrams = nltk_stats.collocations(docs_tokens, stop, n_bigrams=400, n_trigrams=250)
    words = nltk_stats.top_words(docs_tokens, stop)
    print(f"[NLTK] stopwords: {len(english)} English ({stop_source}) + {len(domain)} domain; "
          f"{len(bigrams)} bigrams, {len(trigrams)} trigrams kept for the merge")

    # 4. Merge: collocation AND noun chunk -> candidates --------------------------------------
    def lemma_form(phrase):
        return " ".join(word_lemma.get(w, w) for w in phrase.split(" "))

    chunk_df = Counter(c for s in sp for c in s["chunks"])
    known = {lemma_form(f) for f in forms} | forms
    candidates = []
    for kind, items in (("bigram", bigrams), ("trigram", trigrams)):
        for phrase, score, freq in items:
            lf = lemma_form(phrase)
            if phrase in forms or lf in known:
                continue
            chunk_postings = chunk_df.get(lf, 0)
            if not chunk_postings:
                continue
            head = phrase.split(" ")[-1]
            likely = chunk_postings >= MIN_CANDIDATE_POSTINGS and (head in SKILL_HEADS or word_lemma.get(head) in SKILL_HEADS)
            candidates.append({"phrase": phrase, "kind": kind, "llr": score, "ngram_freq": freq,
                               "noun_chunk_postings": chunk_postings,
                               "decision": "suggest" if likely else "review"})
    candidates.sort(key=lambda c: (c["decision"] != "suggest", -c["llr"], c["phrase"]))
    print(f"[merge] {len(candidates)} candidates confirmed by both NLTK and spaCy "
          f"({sum(c['decision'] == 'suggest' for c in candidates)} suggested); none auto-added")

    # 5. NLTK demand with the final vocabulary ------------------------------------------------
    multiword = sorted([s.split(" ") for s in vocab if " " in s])
    skills_doc = {
        "vocab": sorted(vocab), "multiword": multiword, "aliases": dict(sorted(aliases.items())),
        "case_sensitive": dict(sorted(case_sensitive.items())), "category": dict(sorted(category.items())),
        "lemma_map": lemma_map,
    }
    index = SkillIndex(skills_doc)
    nltk_sets = [index.extract(t) for t in texts]
    fd = nltk_stats.skill_demand(nltk_sets)
    demand = [{"skill": s, "postings": c, "pct": round(100.0 * c / n, 1)}
              for s, c in sorted(fd.items(), key=lambda kv: (-kv[1], kv[0]))]
    cfd = nltk_stats.family_demand(families, nltk_sets)
    fam_n = Counter(families)
    by_family = {}
    for fam in sorted(cfd.conditions()):
        items = sorted(cfd[fam].items(), key=lambda kv: (-kv[1], kv[0]))[:25]
        by_family[fam] = [{"skill": s, "postings": c, "pct": round(100.0 * c / fam_n[fam], 1)} for s, c in items]

    # Agreement: NLTK (MWE + aliases) vs spaCy EntityRuler, on the seed vocabulary only.
    seed_vocab = set(vocab)
    jacc, exact, only_n, only_s = [], 0, Counter(), Counter()
    for ns, s in zip(nltk_sets, sp):
        a, b = set(ns) & seed_vocab, set(s["skills"])
        jacc.append(len(a & b) / len(a | b) if a | b else 1.0)
        exact += a == b
        only_n.update(a - b)
        only_s.update(b - a)
    agreement = {
        "mean_jaccard": round(sum(jacc) / n, 3), "identical_sets_pct": round(100.0 * exact / n, 1),
        "nltk_only": [{"skill": k, "postings": v} for k, v in sorted(only_n.items(), key=lambda kv: (-kv[1], kv[0]))[:10]],
        "spacy_only": [{"skill": k, "postings": v} for k, v in sorted(only_s.items(), key=lambda kv: (-kv[1], kv[0]))[:10]],
    }
    print(f"[agree] NLTK vs spaCy skill sets: mean Jaccard {agreement['mean_jaccard']}, "
          f"identical in {agreement['identical_sets_pct']}% of postings")

    # Collocations that are multi-word skills (a vocabulary or alias form, after lemmatising).
    def skill_collocations(items, k):
        out, seen = [], set()
        for phrase, score, freq in items:
            sid = index.canonical(phrase)
            if sid not in vocab:
                sid = index.canonical(lemma_form(phrase))
            if sid in vocab and sid not in seen:
                seen.add(sid)
                out.append({"phrase": phrase, "skill": sid, "llr": score, "freq": freq})
        return out[:k]

    # spaCy dashboard stats -------------------------------------------------------------------
    def top(counter, key, k=15):
        return [{key: name, "count": c} for name, c in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]

    orgs = Counter(o for s in sp for o in s["orgs"])
    places = Counter(pl for s in sp for pl in s["places"])
    titles = Counter(t for s in sp for t in s["titles"])
    modes = Counter(m for s in sp for m in s["modes"])
    spacy_skills = Counter(k for s in sp for k in s["skills"])
    spacy_label = {k: v for s in sp for k, v in s["skills"].items()}
    ner_company = sum(p["company"] in s["orgs"] for p, s in zip(postings, sp))
    ner_city = sum(p["location"].split(",")[0] in s["places"] for p, s in zip(postings, sp))
    ex_i = next(i for i, p in enumerate(postings) if p["source"] == "handwritten")
    example = {"id": postings[ex_i]["id"], "text": texts[ex_i],
               "ents": [[a, b, lab] for a, b, lab in sp[ex_i]["ents"]]}
    stats = {
        "generated_at": generated_at(),
        "n_postings": n,
        "families": [{"family": f, "count": c} for f, c in sorted(fam_n.items())],
        "top_companies": top(orgs, "name"),
        "top_locations": top(places, "name"),
        "job_titles": top(titles, "title"),
        "work_modes": top(modes, "mode", 5),
        "salary_mentions": sum(1 for s in sp if s["money"]),
        "spacy_skills": [{"skill": k, "label": spacy_label[k], "count": c}
                         for k, c in sorted(spacy_skills.items(), key=lambda kv: (-kv[1], kv[0]))[:25]],
        "noun_chunks": top(chunk_df, "chunk", 20),
        "collocations": {"bigrams": [[p, s, f] for p, s, f in bigrams[:25]],
                         "trigrams": [[p, s, f] for p, s, f in trigrams[:15]],
                         "skill_bigrams": skill_collocations(bigrams, 20),
                         "skill_trigrams": skill_collocations(trigrams, 10)},
        "top_words": [{"word": w, "count": c, "is_skill": index.canonical(w) in vocab} for w, c in words],
        "agreement": agreement,
        "ner_checks": {"company_found_pct": round(100.0 * ner_company / n, 1),
                       "city_found_pct": round(100.0 * ner_city / n, 1)},
        "example": example,
        "pipeline": {"spacy_model": spacy_pipeline.MODEL, "spacy_pipes": nlp.pipe_names,
                     "stopwords_source": stop_source},
    }
    skills_json = {
        "generated_at": stats["generated_at"], "n_postings": n, **skills_doc,
        "label": dict(sorted(label.items())), "demand": demand, "by_family": by_family,
        "stopwords": sorted(stop),
    }
    postings_json = {"postings": [{"id": p["id"], "title": p["title"], "company": p["company"],
                                   "location": p["location"], "family": p["family"], "skills": s}
                                  for p, s in zip(postings, nltk_sets)]}

    # 7. Validate before writing -----------------------------------------------------------------
    if len(vocab) < 50:
        fail(f"vocabulary too small ({len(vocab)})")
    if any(not 0 <= d["pct"] <= 100 for d in demand):
        fail("demand pct out of range")
    if [d["postings"] for d in demand] != sorted((d["postings"] for d in demand), reverse=True):
        fail("demand not sorted")
    if not demand or not stats["top_companies"] or not stats["top_locations"] or not stats["job_titles"]:
        fail("empty dashboard section")

    # 6. Write ----------------------------------------------------------------------------------
    args.out.mkdir(parents=True, exist_ok=True)
    sizes = {
        "skills.json": write_json(args.out / "skills.json", skills_json),
        "stats.json": write_json(args.out / "stats.json", stats),
        "postings.json": write_json(args.out / "postings.json", postings_json),
        "candidates.json": write_json(args.out / "candidates.json", {"candidates": candidates}),
    }
    shutil.copyfile(DATA / "sample_resume.txt", args.out / "sample_resume.txt")
    (SITE / "py").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "nlp" / "textutils.py", SITE / "py" / "textutils.py")
    total = sum(sizes.values())
    if total > MAX_TOTAL_BYTES:
        fail(f"site/data too large: {total} bytes")
    print("[write] " + ", ".join(f"{k} {v / 1024:.1f} KB" for k, v in sizes.items()) + f" (total {total / 1024:.1f} KB)")
    print(f"[done] vocab {len(vocab)}, {len(demand)} skills seen in postings, "
          f"top 5: {[(d['skill'], d['pct']) for d in demand[:5]]} in {time.perf_counter() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
