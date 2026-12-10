"""Browser matcher (site/py/matcher.py) under CPython. The same file runs in Pyodide."""
import json
from pathlib import Path

import pytest

import matcher

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"
SNAPSHOT = ROOT / "tests" / "fixtures" / "sample_expected.json"


@pytest.fixture(scope="module", autouse=True)
def loaded():
    n = matcher.init(str(DATA / "skills.json"), str(DATA / "postings.json"))
    assert n >= 50


def run(text):
    return json.loads(matcher.analyze(text))


def test_sample_resume_snapshot():
    r = run((ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8"))
    got = {"have": [h["skill"] for h in r["have"]], "match_score": r["match_score"],
           "missing": [m["skill"] for m in r["missing"]]}
    expected = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert got == expected


def test_result_shape_and_ranges():
    r = run("Python, SQL, Tableau, machine learning, Docker and AWS. Strong communication skills.")
    assert set(r) >= {"match_score", "have", "missing", "families", "top_postings", "n_words", "elapsed_ms"}
    assert 0 <= r["match_score"] <= 100
    have = {h["skill"] for h in r["have"]}
    assert have >= {"python", "sql", "tableau", "machine learning", "docker", "aws", "communication"}
    assert not have & {m["skill"] for m in r["missing"]}
    pcts = [m["pct"] for m in r["missing"]]
    assert pcts == sorted(pcts, reverse=True)
    assert all(h["evidence"] and h["evidence"]["match"] for h in r["have"])
    assert r["families"] == sorted(r["families"], key=lambda f: (-f["fit"], f["family"]))


def test_empty_resume():
    r = run("")
    assert r["have"] == [] and r["match_score"] == 0.0 and len(r["missing"]) == matcher.MISSING_SHOWN


def test_large_resume_is_fast():
    text = (ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8") * 20  # ~6,000 words
    r = run(text)
    assert r["elapsed_ms"] < 1000


def test_matcher_has_no_side_channels():
    src = (ROOT / "site" / "py" / "matcher.py").read_text(encoding="utf-8")
    src += (ROOT / "site" / "py" / "textutils.py").read_text(encoding="utf-8")
    for bad in ("print(", "logging", "urllib", "requests", "socket", "pyodide.http", "js.fetch", "spacy",
                "nltk.corpus", "nltk.download", "open(path_or_json, \"w"):
        assert bad not in src, bad
