"""Runs the Playwright end-to-end checks (tests/e2e/app.e2e.mjs) against a local server.

Skipped if Node or the Playwright package is unavailable. Set PYODIDE_LOCAL_DIR to a folder with the
Pyodide 314.0.8 release files to exercise the real in-browser analysis where the CDN is blocked.
"""
import json
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_e2e_playwright(tmp_path):
    probe = subprocess.run(["node", "-e", "try{require('playwright')}catch(e){require(require('path').join("
                            "require('child_process').execSync('npm root -g').toString().trim(),'playwright'))}"],
                           capture_output=True)
    if probe.returncode:
        pytest.skip("playwright (Node) not available")
    sys.path.insert(0, str(ROOT / "site" / "py"))
    import matcher
    matcher.init(str(ROOT / "site" / "data" / "skills.json"), str(ROOT / "site" / "data" / "postings.json"))
    r = json.loads(matcher.analyze((ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8")))
    expected = tmp_path / "expected.json"
    expected.write_text(json.dumps({"have": [h["skill"] for h in r["have"]], "match_score": r["match_score"]}))
    port = free_port()
    server = subprocess.Popen([sys.executable, str(ROOT / "tests" / "e2e" / "serve.py"), str(port)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        time.sleep(0.8)
        report = tmp_path / "e2e.json"
        proc = subprocess.run(["node", str(ROOT / "tests" / "e2e" / "app.e2e.mjs"), f"http://127.0.0.1:{port}", str(expected)],
                              capture_output=True, text=True, timeout=400,
                              env={**__import__("os").environ, "E2E_REPORT": str(report)})
        print(proc.stdout[-4000:])
        assert proc.returncode == 0, proc.stdout[-3000:] + proc.stderr[-2000:]
    finally:
        server.terminate()
        server.wait(timeout=5)
