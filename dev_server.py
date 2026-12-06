#!/usr/bin/env python3
"""Local development server for xStocks on Solana.

Serves the static page and routes ``/api/<name>`` to ``api/<name>.py``, so the
browser can be tested without the Vercel CLI. Every api module exposes
``handle_get(path)``, which returns a status code and a JSON-ready map.

This file is a development tool, not part of the deployment.

Usage::

    python3 dev_server.py
    python3 dev_server.py 8080
"""

from __future__ import annotations

import importlib.util
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parent
API_DIR = PROJECT_ROOT / "api"
DEFAULT_PORT = 8000


class DevHandler(SimpleHTTPRequestHandler):
    """Serve static files, and answer /api/<name> from the matching module."""

    def do_GET(self) -> None:  # noqa: N802 - the base class fixes the name
        route = urlparse(self.path).path
        if route.startswith("/api/"):
            self._answer_api(route)
            return
        super().do_GET()

    def _answer_api(self, route: str) -> None:
        name = route[len("/api/") :].split("/")[0].strip()
        module_path = API_DIR / f"{name}.py"
        if not name or not module_path.is_file():
            self._write_json(404, {"error": f"no api module named {name!r}"})
            return

        spec = importlib.util.spec_from_file_location(f"dev_api_{name}", module_path)
        if spec is None or spec.loader is None:
            self._write_json(500, {"error": f"cannot load {module_path.name}"})
            return

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        handle_get = getattr(module, "handle_get", None)
        if handle_get is None:
            self._write_json(500, {"error": f"{module_path.name} has no handle_get"})
            return

        try:
            status, body = handle_get(self.path)
        except Exception as error:  # noqa: BLE001 - a dev server must answer
            self._write_json(500, {"error": f"{type(error).__name__}: {error}"})
            return
        self._write_json(status, body)

    def _write_json(self, status: int, body: dict[str, object]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        sys.stderr.write(f"{self.address_string()} {format % args}\n")


def main(argv: list[str]) -> int:
    port = int(argv[1]) if len(argv) > 1 else DEFAULT_PORT
    serve = partial(DevHandler, directory=str(PROJECT_ROOT))

    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", port), serve)
    except OSError as error:
        print(f"Port {port} is busy: {error}", file=sys.stderr)
        print(f"Stop the other server, or run: python3 dev_server.py {port + 1}", file=sys.stderr)
        return 1

    print(f"Serving {PROJECT_ROOT} on http://127.0.0.1:{port}", flush=True)
    print("Open that address in the browser. Press Ctrl-C to stop.", flush=True)
    with httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nstopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
