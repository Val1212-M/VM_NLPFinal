# pytest

Sources:
- pytest parametrize: https://docs.pytest.org/en/stable/how-to/parametrize.html
- pytest fixtures: https://docs.pytest.org/en/stable/how-to/fixtures.html
- Getting started: https://docs.pytest.org/en/stable/getting-started.html

## Facts
- Test files are `test_*.py`; test functions are `test_*`. Plain `assert` statements give
  introspected failure messages.
- `@pytest.mark.parametrize("text,expected", [(...), (...)])` runs one test per case.
- Fixtures (`@pytest.fixture`) provide setup; `scope="session"` loads expensive objects once
  (e.g. the spaCy `nlp`).
- `tmp_path` is a built-in fixture giving a per-test temp directory.

## Project tests
```python
@pytest.mark.parametrize("text,expected", [
    ("Python, C++ and Node.js; CI/CD.", ["python", "c++", "node.js", "ci/cd"]),
    ("Experience with .NET and C#", [".net", "c#"]),
])
def test_tokenizer_handles_tech_names(text, expected):
    assert [t for t in tokenize(text) if t in expected] == expected
```
- **Parity:** one test fixture of ~50 sentences must give identical skill sets from the build
  matcher and the browser matcher (`nlp/textutils.py` is copied byte for byte to `site/py/`; run `site/py/matcher.py` under CPython too).
- **Schemas:** `skills.json` has the required keys, `demand` is sorted descending, and 0 < pct ≤ 100.
- **Determinism:** run the build twice and compare outputs byte for byte (ignoring `generated_at`).
