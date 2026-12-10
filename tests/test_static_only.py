"""Static-only + privacy rules enforced on the source (S18 static-only-enforcement, privacy audit)."""
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _strip_comments(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"(?m)^\s*//.*$|\s//\s.*$", "", src)


JS = {p.name: _strip_comments(p.read_text(encoding="utf-8")) for p in (ROOT / "site" / "js").glob("*.mjs")}
HTML = {p.name: p.read_text(encoding="utf-8") for p in (ROOT / "site").glob("*.html")}
CONFIG = tomllib.loads((ROOT / "netlify.toml").read_text(encoding="utf-8"))


def test_no_server_code():
    for d in ("netlify/functions", "netlify/edge-functions", "functions", "edge-functions", "api"):
        assert not (ROOT / d).exists(), d
    assert "functions" not in CONFIG and "edge_functions" not in CONFIG


def test_netlify_build_config():
    assert CONFIG["build"]["publish"] == "site"
    assert "scripts/build_index.py" in CONFIG["build"]["command"]
    assert CONFIG["build"]["environment"]["PYTHON_VERSION"] == "3.12"
    assert (ROOT / "runtime.txt").read_text() == "3.12"
    req = (ROOT / "requirements.txt").read_text()
    assert "spacy==3.8.21" in req and "nltk==3.9.4" in req and "en_core_web_sm-3.8.0-py3-none-any.whl" in req


def test_csp_header():
    csp = CONFIG["headers"][0]["values"]["Content-Security-Policy"]
    directives = dict(d.strip().split(" ", 1) for d in csp.split(";") if d.strip())
    assert directives["default-src"] == "'self'"
    assert directives["connect-src"] == "'self' https://cdn.jsdelivr.net"
    assert "'wasm-unsafe-eval'" in directives["script-src"] and "'unsafe-eval'" not in csp
    assert "'unsafe-inline'" not in csp
    assert "*" not in csp
    assert directives["form-action"] == "'none'"


def test_no_exfiltration_apis_or_storage():
    for name, src in JS.items():
        for bad in ("sendBeacon", "XMLHttpRequest", "WebSocket", "EventSource", "localStorage", "sessionStorage",
                    "indexedDB", "document.cookie", "innerHTML", "outerHTML", "insertAdjacentHTML", "console.log",
                    "history.pushState", "location.hash", "eval("):
            assert bad not in src, f"{bad} in {name}"


def test_fetch_calls_are_static_gets():
    for name, src in JS.items():
        for call in re.findall(r"fetch\(([^)]*)\)", src):
            assert "method" not in call and "body" not in call, f"{name}: fetch({call})"
    # the résumé textarea value is only ever posted to the worker
    assert JS["app.mjs"].count("textarea.value") >= 1
    assert "postMessage({ type: \"analyze\"" in JS["app.mjs"]


def test_no_third_party_scripts_or_forms():
    for name, html in HTML.items():
        for src in re.findall(r"<script[^>]*src=\"([^\"]+)\"", html):
            assert not src.startswith(("http:", "https:", "//")), f"{name}: {src}"
        assert "action=" not in html, name
        assert "netlify" not in re.findall(r"<form[^>]*>", html)[0] if "<form" in html else True


def test_pyodide_pinned():
    worker = JS["nlp-worker.mjs"]
    assert 'PYODIDE_VERSION = "314.0.8"' in worker
    assert "cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/" in worker
    assert "latest" not in worker


def test_privacy_statement_present():
    assert "Your résumé is analysed in your browser. It is never uploaded." in HTML["index.html"]
    assert 'href="resources.html"' in HTML["index.html"]
