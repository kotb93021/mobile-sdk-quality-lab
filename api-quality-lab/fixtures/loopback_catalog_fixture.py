"""Loopback stand-in for conditions the training API does not produce.

Binds to 127.0.0.1 only. This is not the story catalog contract.
"""

from __future__ import annotations

import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"


class Hold:
    event = threading.Event()


class Handler(BaseHTTPRequestHandler):
    delay_seconds = 0.0
    body = b""
    hold = False

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/v1/release":
            Hold.event.set()
            self._send(b"released")
            print("FIXTURE_RELEASE_ACCEPTED", flush=True)
            return
        if Handler.hold and path == "/v1/stories":
            Hold.event.clear()
            print("FIXTURE_HELD", flush=True)
            released = Hold.event.wait(70)
            print("FIXTURE_RELEASED" if released else "FIXTURE_HOLD_TIMEOUT", flush=True)
        elif Handler.delay_seconds:
            time.sleep(Handler.delay_seconds)
        self._send(Handler.body)

    def _send(self, payload: bytes) -> None:
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except OSError as exc:
            closed = isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError))
            winerror = getattr(exc, "winerror", None)
            if closed or winerror in (10053, 10054, 10058):
                print("FIXTURE_CLIENT_CLOSED", flush=True)
            else:
                print(f"FIXTURE_WRITE_ERROR {type(exc).__name__}", flush=True)

    def log_message(self, fmt: str, *args) -> None:
        print(f"FIXTURE {self.command} {self.path}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Loopback catalog fixture")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--mode", choices=("delay", "malformed", "hold"), required=True)
    parser.add_argument("--delay-seconds", type=float, default=2.5)
    args = parser.parse_args()
    if args.mode == "delay":
        Handler.delay_seconds = args.delay_seconds
        Handler.body = json.dumps(
            {"stories": [{"id": "story-delayed", "expiresAtMillis": 5000}]}
        ).encode("utf-8")
    elif args.mode == "hold":
        Handler.hold = True
        Handler.body = json.dumps(
            {"stories": [{"id": "story-delayed", "expiresAtMillis": 5000}]}
        ).encode("utf-8")
    else:
        Handler.delay_seconds = 0.0
        Handler.body = b"{"
    server = ThreadingHTTPServer((HOST, args.port), Handler)
    print(f"FIXTURE_LISTENING {HOST} {args.port} {args.mode}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
