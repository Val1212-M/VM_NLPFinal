"""Serve site/ locally with the same headers Netlify would add (parsed from netlify.toml).

    python tests/e2e/serve.py [port]

Like ``python -m http.server -d site``, but also sends the CSP and other headers, so the
Playwright tests exercise the real Content-Security-Policy.
"""

import fnmatch
import functools
import http.server
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = tomllib.loads((ROOT / "netlify.toml").read_text(encoding="utf-8"))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".mjs": "text/javascript", ".js": "text/javascript", ".json": "application/json",
                      ".py": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8"}

    def end_headers(self):
        path = self.path.split("?", 1)[0]
        for rule in CONFIG.get("headers", []):
            if fnmatch.fnmatch(path, rule["for"]):  # fnmatch's * also matches "/", like Netlify's splat
                for k, v in rule["values"].items():
                    self.send_header(k, v)
        super().end_headers()

    def log_message(self, *args):  # keep test output quiet
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    handler = functools.partial(Handler, directory=str(ROOT / CONFIG["build"]["publish"]))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"serving site/ with netlify.toml headers on http://127.0.0.1:{port}", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
