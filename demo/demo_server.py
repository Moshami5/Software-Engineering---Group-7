"""Serve the Study-Path Advisor demo page and forward its API calls to the interface server.

The page and the API then share one origin, so the browser needs no CORS headers and the
backend stays unchanged.

    python demo/demo_server.py --port 8090 --interface http://127.0.0.1:8000
    open http://127.0.0.1:8090/?api=http://127.0.0.1:8090
"""
from __future__ import annotations

import argparse
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = Path(__file__).with_name("study_path_advisor_demo.html")


def make_handler(interface: str):
    class Handler(BaseHTTPRequestHandler):
        def _forward(self, method: str) -> None:
            length = int(self.headers.get("content-length") or 0)
            body = self.rfile.read(length) if length else None
            req = urllib.request.Request(interface + self.path, data=body, method=method,
                                         headers={"content-type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    status, data = resp.status, resp.read()
            except urllib.error.HTTPError as err:
                status, data = err.code, err.read()
            except (urllib.error.URLError, OSError):
                status, data = 503, b'{"error": "The interface server is not reachable."}'
            self.send_response(status)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(data)))
            self._cors()
            self.end_headers()
            self.wfile.write(data)

        def _cors(self) -> None:
            # Lets the page call the advisor when it is opened straight from disk (file://).
            self.send_header("access-control-allow-origin", "*")
            self.send_header("access-control-allow-methods", "GET, POST, OPTIONS")
            self.send_header("access-control-allow-headers", "content-type")

        def do_OPTIONS(self) -> None:  # noqa: N802
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_GET(self) -> None:  # noqa: N802
            if self.path.startswith("/advice"):
                self._forward("GET")
                return
            data = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self) -> None:  # noqa: N802
            if self.path.startswith("/advice"):
                self._forward("POST")
            else:
                self.send_error(404)

        def log_message(self, fmt: str, *args) -> None:
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--interface", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(args.interface.rstrip("/")))
    print(f"Demo on http://127.0.0.1:{args.port}/?api=http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
