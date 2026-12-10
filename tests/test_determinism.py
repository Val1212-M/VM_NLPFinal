"""The build is deterministic: two runs give byte-identical JSON (with a pinned timestamp)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_build_twice_identical(tmp_path):
    env = {**os.environ, "SOURCE_DATE_EPOCH": "1796860800"}
    outs = []
    for name in ("a", "b"):
        out = tmp_path / name
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_index.py"), "--out", str(out)],
                       check=True, env=env, capture_output=True)
        outs.append({p.name: p.read_bytes() for p in sorted(out.iterdir())})
    assert outs[0] == outs[1]
    assert set(outs[0]) == {"skills.json", "stats.json", "postings.json", "candidates.json", "sample_resume.txt"}


def test_committed_snapshot_matches_build(tmp_path):
    """site/data is committed; it must equal a fresh build (ignoring the timestamp)."""
    import json
    out = tmp_path / "fresh"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_index.py"), "--out", str(out)],
                   check=True, capture_output=True)
    for name in ("skills.json", "stats.json", "postings.json", "candidates.json"):
        a = json.loads((out / name).read_text(encoding="utf-8"))
        b = json.loads((ROOT / "site" / "data" / name).read_text(encoding="utf-8"))
        a.pop("generated_at", None)
        b.pop("generated_at", None)
        assert a == b, name
