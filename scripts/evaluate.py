"""Evaluate skill extraction and NER against the gold labels (run after build_index.py).

    python scripts/evaluate.py          # prints a summary, writes reports/eval.json + docs/06-evaluation.md

Gold sets (knowledge/qa-engineer/nlp-eval.md):
* tests/gold/postings_gold.jsonl     240 synthetic postings; gold = the skills the generator inserted
* tests/gold/handwritten_gold.jsonl  12 hand-written postings, hand-labelled (includes skills that are
                                     NOT in our vocabulary, so recall is measured honestly)
* tests/gold/resumes_gold.json       5 fictional résumés, hand-labelled

Systems compared: NLTK matcher (textutils.SkillIndex, the code the browser runs), spaCy EntityRuler,
their union and their intersection. Precision/recall/F1 are micro-averaged over (document, skill)
pairs with nltk.metrics.scores (https://www.nltk.org/api/nltk.metrics.scores.html).
"""

import json
import sys
from collections import Counter
from pathlib import Path

from nltk.metrics.scores import f_measure, precision, recall

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "site" / "py"))

from nlp import spacy_pipeline  # noqa: E402
from nlp.textutils import SkillIndex, normalise  # noqa: E402


def read_jsonl(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def prf(gold_pairs, pred_pairs):
    p, r = precision(gold_pairs, pred_pairs), recall(gold_pairs, pred_pairs)
    f = f_measure(gold_pairs, pred_pairs)
    return {"precision": round(p or 0.0, 3), "recall": round(r or 0.0, 3), "f1": round(f or 0.0, 3),
            "tp": len(gold_pairs & pred_pairs), "fp": len(pred_pairs - gold_pairs), "fn": len(gold_pairs - pred_pairs)}


def pairs(docs):
    return {(d, s) for d, skills in docs.items() for s in skills}


def main():
    skills = json.loads((ROOT / "site" / "data" / "skills.json").read_text(encoding="utf-8"))
    index = SkillIndex(skills)
    vocab = set(skills["vocab"])
    postings = {p["id"]: p for p in read_jsonl(ROOT / "data" / "postings_sample.jsonl")}
    gold_syn = {g["id"]: g for g in read_jsonl(ROOT / "tests" / "gold" / "postings_gold.jsonl")}
    gold_hand = {g["id"]: g for g in read_jsonl(ROOT / "tests" / "gold" / "handwritten_gold.jsonl")}
    gold_res = json.loads((ROOT / "tests" / "gold" / "resumes_gold.json").read_text(encoding="utf-8"))
    res_text = {"sample_resume": (ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8")}
    for f in sorted((ROOT / "tests" / "fixtures" / "resumes").glob("*.txt")):
        res_text[f.stem] = f.read_text(encoding="utf-8")

    docs = {}  # id -> (text, gold set, subset)
    for i, g in gold_syn.items():
        docs[i] = (postings[i]["text"], set(g["skills"]), "synthetic postings")
    for i, g in gold_hand.items():
        docs[i] = (postings[i]["text"], set(g["skills"]), "hand-written postings")
    for i, g in gold_res.items():
        docs[i] = (res_text[i], set(g), "résumés")

    seed = read_jsonl(ROOT / "data" / "skills_seed.jsonl")
    titles = read_jsonl(ROOT / "data" / "job_titles.jsonl")
    nlp = spacy_pipeline.build_nlp(seed + titles)
    ids = sorted(docs)
    texts = [normalise(docs[i][0]) for i in ids]
    forms = vocab | set(skills["aliases"])
    sp, _, _ = spacy_pipeline.analyse(nlp, texts, skills["case_sensitive"], {f.lower() for f in forms},
                                      set(), set(), set())
    sp_docs = list(nlp.pipe(texts))
    pred = {
        "NLTK matcher (browser)": {i: set(index.extract(t)) for i, t in zip(ids, texts)},
        "spaCy EntityRuler": {i: set(s["skills"]) for i, s in zip(ids, sp)},
    }
    pred["union"] = {i: pred["NLTK matcher (browser)"][i] | pred["spaCy EntityRuler"][i] for i in ids}
    pred["intersection"] = {i: pred["NLTK matcher (browser)"][i] & pred["spaCy EntityRuler"][i] for i in ids}

    subsets = ["synthetic postings", "hand-written postings", "résumés"]
    table = {}
    for system, p in pred.items():
        table[system] = {}
        for sub in subsets + ["all"]:
            sel = [i for i in ids if sub == "all" or docs[i][2] == sub]
            g = pairs({i: docs[i][1] for i in sel})
            g_in = pairs({i: docs[i][1] & vocab for i in sel})
            pp = pairs({i: p[i] for i in sel})
            row = prf(g, pp)
            row["recall_in_vocab"] = round(recall(g_in, pp) or 0.0, 3)
            row["docs"] = len(sel)
            table[system][sub] = row

    # Error analysis for the system the user sees (NLTK matcher).
    main_sys = pred["NLTK matcher (browser)"]
    fp, fn, examples = Counter(), Counter(), {}
    for i in ids:
        for s in main_sys[i] - docs[i][1]:
            fp[s] += 1
            examples.setdefault(("FP", s), []).append(i)
        for s in docs[i][1] - main_sys[i]:
            fn[s] += 1
            examples.setdefault(("FN", s), []).append(i)
    oov = sorted({s for i in ids for s in docs[i][1] - vocab})

    # NER checks on the 252 postings (company name in ORG, city in GPE/LOC, a JOB_TITLE found).
    post_ids = [i for i in ids if docs[i][2] != "résumés"]
    gold_all = {**gold_syn, **gold_hand}
    ner = Counter()
    misses = {"company": [], "city": [], "title": []}
    for i, s, d in zip(ids, sp, sp_docs):
        if i not in gold_all:
            continue
        g = gold_all[i]
        ok_c = g["company"] in s["orgs"]
        ok_l = g["city"] in s["places"] or g["city"] == "Remote"
        ok_t = any(e.label_ == "JOB_TITLE" and e.text.lower() in g["title"].lower() for e in d.ents)
        ner["company"] += ok_c
        ner["city"] += ok_l
        ner["title"] += ok_t
        if not ok_c:
            misses["company"].append(f"{i}: {g['company']} -> ORG {s['orgs'][:3]}")
        if not ok_l:
            misses["city"].append(f"{i}: {g['city']} -> GPE {s['places'][:3]}")
        if not ok_t:
            misses["title"].append(f"{i}: {g['title']}")
    n_post = len(post_ids)
    ner_out = {k: round(100.0 * ner[k] / n_post, 1) for k in ("company", "city", "title")}

    # Résumé -> best-fit family sanity check.
    import matcher  # site/py/matcher.py
    matcher.init(str(ROOT / "site" / "data" / "skills.json"), str(ROOT / "site" / "data" / "postings.json"))
    expected_family = {"sample_resume": "Data Analyst", "r1_ml_engineer": "Machine Learning Engineer",
                       "r2_frontend": "Frontend Engineer", "r3_marketing": "Marketing Analyst",
                       "r4_devops": "DevOps Engineer"}
    fam_rows = []
    for rid, fam in expected_family.items():
        r = json.loads(matcher.analyze(res_text[rid]))
        fam_rows.append({"resume": rid, "expected": fam, "predicted": r["families"][0]["family"],
                         "fit": r["families"][0]["fit"], "match_score": r["match_score"],
                         "ok": r["families"][0]["family"] == fam})

    out = {
        "skill_extraction": table,
        "nltk_matcher_top_false_positives": [{"skill": s, "count": c, "docs": examples[("FP", s)][:5]} for s, c in fp.most_common(12)],
        "nltk_matcher_top_false_negatives": [{"skill": s, "count": c, "in_vocab": s in vocab, "docs": examples[("FN", s)][:5]} for s, c in fn.most_common(15)],
        "gold_skills_not_in_vocabulary": oov,
        "ner_postings_pct": ner_out,
        "ner_misses_sample": {k: v[:8] for k, v in misses.items()},
        "resume_family": fam_rows,
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "eval.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_markdown(out)
    for system, rows in table.items():
        a = rows["all"]
        print(f"{system:24s} P {a['precision']:.3f}  R {a['recall']:.3f}  F1 {a['f1']:.3f}  "
              f"(in-vocab R {a['recall_in_vocab']:.3f}; TP {a['tp']} FP {a['fp']} FN {a['fn']})")
    print("NER:", ner_out, "| résumé family correct:", sum(r["ok"] for r in fam_rows), "/", len(fam_rows))
    return out


def write_markdown(out):
    t = out["skill_extraction"]
    lines = [
        "# 06 · Evaluation: where the matcher is right and where it is wrong",
        "",
        "Generated by `python scripts/evaluate.py` from the current build (`site/data/skills.json`). "
        "Raw numbers: [`reports/eval.json`](../reports/eval.json). Do not edit by hand; rerun the script.",
        "",
        "## Gold data",
        "",
        "| Set | Documents | How the gold labels were made |",
        "|---|---|---|",
        f"| Synthetic postings | {t['union']['synthetic postings']['docs']} | The skills `scripts/generate_postings.py` inserted. Easy: same templates and surface forms the matcher knows. |",
        f"| Hand-written postings | {t['union']['hand-written postings']['docs']} | Hand-labelled, free prose, includes skills **not** in our vocabulary. |",
        f"| Résumés | {t['union']['résumés']['docs']} | Hand-labelled fictional résumés (`data/sample_resume.txt`, `tests/fixtures/resumes/`). |",
        "",
        "Precision, recall and F1 are micro-averaged over (document, skill) pairs with `nltk.metrics.scores`. "
        "\"In-vocab recall\" ignores gold skills that are not in the skill list at all.",
        "",
        "## Skill extraction",
        "",
        "| System | Subset | Precision | Recall | F1 | In-vocab recall | TP | FP | FN |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for system, rows in t.items():
        for sub, r in rows.items():
            lines.append(f"| {system} | {sub} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} | "
                         f"{r['recall_in_vocab']:.3f} | {r['tp']} | {r['fp']} | {r['fn']} |")
    lines += ["", "## Most frequent mistakes of the NLTK matcher (the one the browser runs)", "",
              "False positives (reported as a skill, but not in the gold labels):", ""]
    for e in out["nltk_matcher_top_false_positives"]:
        lines.append(f"- `{e['skill']}`: {e['count']} (e.g. {', '.join(e['docs'][:3])})")
    lines += ["", "False negatives (in the gold labels, but missed):", ""]
    for e in out["nltk_matcher_top_false_negatives"]:
        lines.append(f"- `{e['skill']}`: {e['count']}{'' if e['in_vocab'] else ' (not in the vocabulary)'} (e.g. {', '.join(e['docs'][:3])})")
    lines += ["", "Gold skills that are not in the vocabulary at all: " + ", ".join(f"`{s}`" for s in out["gold_skills_not_in_vocabulary"]) + ".",
              "", "## spaCy NER on the postings", "",
              "| Check | Postings where it was right |", "|---|---|",
              f"| The posting's company name is one of its `ORG` entities | {out['ner_postings_pct']['company']}% |",
              f"| The posting's city is one of its `GPE`/`LOC` entities | {out['ner_postings_pct']['city']}% |",
              f"| A `JOB_TITLE` (EntityRuler) span matches the posting's title | {out['ner_postings_pct']['title']}% |",
              "", "Sample misses:", ""]
    for k, v in out["ner_misses_sample"].items():
        for m in v[:5]:
            lines.append(f"- {k}: {m}")
    lines += ["", "## Résumé → closest job family", "", "| Résumé | Expected | Predicted | Fit | Match score | Correct |",
              "|---|---|---|---|---|---|"]
    for r in out["resume_family"]:
        lines.append(f"| {r['resume']} | {r['expected']} | {r['predicted']} | {r['fit']}% | {r['match_score']} | {'yes' if r['ok'] else 'no'} |")
    lines += ["", "## Reading these numbers honestly", "",
              "- **The synthetic postings flatter the matcher.** Their gold labels are the exact skills the generator "
              "inserted, written in surface forms the vocabulary already knows, so recall there is close to 1.0. "
              "The hand-written postings are the realistic test: recall falls sharply, mostly because they mention "
              "tools that are not in the 177-skill vocabulary (listed above). A skill list can only find what it lists.",
              "- **Some false positives are real errors, some are gaps in the gold labels.** \"leadership\" is matched "
              "in \"the leadership team\" (a real error). \"computer vision\", \"business intelligence\" and "
              "\"machine learning\" are matched inside job titles such as \"Computer Vision Engineer\" (arguably right, "
              "but not in the gold labels). \"data quality\" and \"observability\" appear in template duty sentences "
              "that the generator did not record as skills (the matcher is right; the gold set is incomplete).",
              "- **Soft skills are matched by Porter stems**, so \"Communicate results\" counts as communication, and "
              "phrases such as \"comfortable presenting\" do not count as presentation skills (missed).",
              "- **NLTK and spaCy agree closely because they share one vocabulary.** The union equals the NLTK result: "
              "spaCy's EntityRuler found nothing the NLTK matcher missed. spaCy misses \"R.\" at the end of a sentence "
              "unless a separate \"R.\" pattern is added (its tokenizer treats it like an initial), which the build now does.",
              "- **spaCy NER on fictional company names is weak.** `en_core_web_sm` recognised the hiring company as ORG in "
              "only the share shown above; it also tags tools such as Alteryx or Power Query as PERSON, and tags tool names "
              "(ONNX, NLTK) as ORG. City detection is reliable because the cities are real and capitalised.",
              "- **Lemmas can be wrong**: spaCy lemmatises \"learning budget\" to \"learn budget\" in the noun-chunk panel.",
              "- **Job-family fit is a heuristic.** The fictional sample résumé is a data analyst, but it lands closer to "
              "Data Scientist because it lists Python, pandas and NumPy, which score higher in that family.",
              "- **Collocations are dominated by boilerplate** (benefits, equal-opportunity text) until a domain stoplist "
              "is applied, and even then most candidates confirmed by both libraries are template phrases, not skills. "
              "That is why candidates are never added to the vocabulary automatically.",
              "- **Small, synthetic corpus.** 252 postings, 240 of them generated from templates with fictional "
              "companies. Demand percentages describe this sample, not the real job market.",
              ""]
    (ROOT / "docs" / "06-evaluation.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
