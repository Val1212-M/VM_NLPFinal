"""Shared tokenizer + skill extractor (docs/05-architecture.md §7 testing checklist)."""
import json
from pathlib import Path

import pytest

from nlp.textutils import SkillIndex, case_sensitive_hits, tokenize

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def index():
    return SkillIndex(json.loads((ROOT / "site" / "data" / "skills.json").read_text(encoding="utf-8")))


def test_tokenizer_keeps_tech_tokens(index):
    toks = tokenize("C++, C#, Node.js, scikit-learn, CI/CD and .NET", index.keep)
    for t in ["c++", "c#", "node.js", "scikit-learn", "ci/cd", ".net"]:
        assert t in toks


def test_tokenizer_splits_unknown_compounds(index):
    assert tokenize("Python/SQL and SQL-based reports", index.keep) == ["python", "sql", "and", "sql", "based", "reports"]


@pytest.mark.parametrize("text,skill", [
    ("Built machine learning models", "machine learning"),
    ("machine-learning pipelines", "machine learning"),
    ("We use JS and K8s", "javascript"),
    ("We use JS and K8s", "kubernetes"),
    ("Postgres and Amazon Web Services", "postgresql"),
    ("Postgres and Amazon Web Services", "aws"),
    ("Dashboards in PowerBI", "power bi"),
    ("Ran an A/B test", "a/b testing"),
    ("Golang services", "go"),
    ("Statistics in R, Python and SQL", "r"),
    ("Strong skills in Go.", "go"),
    ("Advanced Excel and VBA", "excel"),
    ("Communicating results to executives", "communication"),
    ("Collaborated with designers", "collaboration"),
])
def test_extract_finds(index, text, skill):
    assert skill in index.extract(text)


@pytest.mark.parametrize("text,skill", [
    ("Help shape our go-to-market strategy.", "go"),
    ("Go to market quickly.", "go"),
    ("Go above and beyond for customers.", "go"),
    ("You will report to the VP of R&D.", "r"),
    ("Present to the C-suite.", "c"),
    ("You will excel in a fast-paced team.", "excel"),
    ("I want to excel at chess.", "excel"),
    ("Build a strong community of users.", "communication"),
    ("I go hiking on weekends.", "go"),
])
def test_extract_rejects_ambiguous(index, text, skill):
    assert skill not in index.extract(text)


def test_pandas_is_not_lemmatised(index):
    assert "pandas" in index.extract("Data wrangling with pandas")


def test_case_sensitive_hits_positions():
    hits = case_sensitive_hits("Skills: R, Python", {"R": "r"})
    assert hits == {"r": [8]}


def test_empty_and_non_english(index):
    assert index.extract("") == []
    assert index.extract("Je suis analyste de données. 我是数据分析师。") == []
