"""Build outputs: schema, sorting, size, parity file, data provenance (docs/05 §2, §7)."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"


@pytest.fixture(scope="module")
def skills():
    return json.loads((DATA / "skills.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def stats():
    return json.loads((DATA / "stats.json").read_text(encoding="utf-8"))


def test_skills_schema(skills):
    for key in ("generated_at", "n_postings", "vocab", "multiword", "aliases", "case_sensitive", "category",
                "demand", "by_family", "stopwords", "lemma_map"):
        assert key in skills, key
    assert skills["n_postings"] >= 200
    assert len(skills["vocab"]) >= 150
    assert skills["vocab"] == sorted(set(skills["vocab"]))
    assert sorted(" ".join(m) for m in skills["multiword"]) == sorted(v for v in skills["vocab"] if " " in v)
    assert all(v in skills["vocab"] for v in skills["aliases"].values())
    assert set(skills["case_sensitive"].values()) <= set(skills["vocab"])
    assert {"machine learning", "power bi", "c++", "node.js"} <= set(skills["vocab"])
    assert len(skills["stopwords"]) > 198


def test_demand_sorted_and_in_range(skills):
    d = skills["demand"]
    assert [x["postings"] for x in d] == sorted((x["postings"] for x in d), reverse=True)
    assert all(0 <= x["pct"] <= 100 for x in d)
    for fam, items in skills["by_family"].items():
        assert items and all(0 <= x["pct"] <= 100 for x in items), fam


def test_stats_sections(stats):
    for key in ("top_companies", "top_locations", "job_titles", "collocations", "noun_chunks", "spacy_skills",
                "top_words", "agreement", "salary_mentions"):
        assert stats[key], key
    assert stats["collocations"]["skill_bigrams"] and stats["collocations"]["bigrams"]
    assert stats["pipeline"]["spacy_pipes"].index("entity_ruler") < stats["pipeline"]["spacy_pipes"].index("ner")
    assert 0 <= stats["agreement"]["mean_jaccard"] <= 1


def test_total_size_under_budget():
    total = sum(p.stat().st_size for p in DATA.glob("*.json"))
    assert total < 1_000_000


def test_tokenizer_parity_file_is_identical():
    assert (ROOT / "nlp" / "textutils.py").read_bytes() == (ROOT / "site" / "py" / "textutils.py").read_bytes()


def test_postings_provenance_and_no_personal_data():
    lines = (ROOT / "data" / "postings_sample.jsonl").read_text(encoding="utf-8").splitlines()
    assert 200 <= len(lines) <= 400
    for line in lines:
        p = json.loads(line)
        assert p["source"] in {"synthetic", "handwritten"} and p["license"] == "project"
        assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", p["text"]), p["id"]
        assert not re.search(r"\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}", p["text"]), p["id"]
    resume = (ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8")
    assert "fictional" in resume.lower() and "@example.com" in resume
