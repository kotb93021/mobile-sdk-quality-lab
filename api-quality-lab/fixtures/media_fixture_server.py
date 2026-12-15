"""Loopback media fixture for progressive playback tests.

Binds to 127.0.0.1 only. Serves one synthetic file from this repository.
It does not accept a caller-chosen filesystem path. This is not the story
catalog API and it does not read catalog credentials.
"""

from __future__ import annotations

import argparse
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
ROOT = Path(__file__).resolve().parents[2]
MEDIA_FILE = ROOT / "app" / "src" / "debug" / "assets" / "story-motion.mp4"
HOLD_FILE = ROOT / "app" / "src" / "debug" / "assets" / "story-hold.mp4"
INVALID_BODY = b"this file is not a video"


class MediaFixtureServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def __init__(
        self,
        port: int = 0,
        delay_s: float = 2.0,
        gate_bytes: int = 160_000,
        flaky_failures: int = 2,
        media_path: Path = MEDIA_FILE,
        hold_path: Path = HOLD_FILE,
    ) -> None:
        self.media = media_path.read_bytes()
        self.hold_media = hold_path.read_bytes()
        self.delay_s = delay_s
        self.gate_bytes = gate_bytes
        self.flaky_failures = flaky_failures
        self.flaky_count = 0
        self.lock = threading.Lock()
        self.gate = threading.Event()
        self.held = threading.Event()
        super().__init__((HOST, port), self._handler_type())

    def _handler_type(self):
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_GET(self) -> None:  # noqa: N802
                owner.route_get(self)

            def do_POST(self) -> None:  # noqa: N802
                owner.route_post(self)

            def log_message(self, format: str, *args) -> None:
                return

        return Handler

    def route_post(self, handler: BaseHTTPRequestHandler) -> None:
        path = handler.path.split("?", 1)[0]
        self._note(handler, path)
        if path == "/control/release":
            self.gate.set()
            self._write(handler, 200, b"released", "text/plain")
            print("MEDIA_RELEASE_ACCEPTED", flush=True)
            return
        if path == "/control/reset":
            with self.lock:
                self.flaky_count = 0
            self.gate.clear()
            self._write(handler, 200, b"reset", "text/plain")
            print("MEDIA_RESET", flush=True)
            return
        self._write(handler, 404, b"not found", "text/plain")

    def route_get(self, handler: BaseHTTPRequestHandler) -> None:
        path = handler.path.split("?", 1)[0]
        self._note(handler, path)
        if path == "/health":
            self._write(handler, 200, b"ok", "text/plain")
            return
        if path == "/media/missing.mp4":
            self._write(handler, 404, b"missing", "text/plain")
            print("MEDIA_STATUS 404 /media/missing.mp4", flush=True)
            return
        if path == "/media/invalid.mp4":
            self._write(handler, 200, INVALID_BODY, "text/plain")
            print("MEDIA_STATUS 200 /media/invalid.mp4", flush=True)
            return
        if path == "/media/delayed.mp4":
            import time

            time.sleep(self.delay_s)
            print("MEDIA_DELAY_DONE", flush=True)
            self._serve_media(handler, path)
            return
        if path == "/media/flaky.mp4":
            with self.lock:
                self.flaky_count += 1
                attempt = self.flaky_count
            if attempt <= self.flaky_failures:
                self._write(handler, 503, b"unavailable", "text/plain")
                print(f"MEDIA_STATUS 503 /media/flaky.mp4 attempt={attempt}", flush=True)
                return
            print(f"MEDIA_STATUS 200 /media/flaky.mp4 attempt={attempt}", flush=True)
            self._serve_media(handler, path)
            return
        if path == "/media/gated.mp4":
            self._serve_gated(handler)
            return
        if path == "/media/story-motion.mp4":
            self._serve_media(handler, path)
            return
        self._write(handler, 404, b"not found", "text/plain")
        print(f"MEDIA_STATUS 404 {path}", flush=True)

    def _serve_media(self, handler: BaseHTTPRequestHandler, path: str) -> None:
        decision = parse_range(handler.headers.get("Range"), len(self.media))
        if decision == "unsatisfiable":
            self._write_range_error(handler)
            print(f"MEDIA_RANGE {path} status=416", flush=True)
            return
        if decision is None:
            body = self.media
            status = 200
            extra = None
        else:
            start, end = decision
            body = self.media[start : end + 1]
            status = 206
            extra = f"bytes {start}-{end}/{len(self.media)}"
        self._write(handler, status, body, "video/mp4", extra)
        shown = handler.headers.get("Range") or "none"
        print(f"MEDIA_RANGE {path} range={shown} status={status} bytes={len(body)}", flush=True)

    def _serve_gated(self, handler: BaseHTTPRequestHandler) -> None:
        data = self.hold_media
        prelude = data[: min(self.gate_bytes, len(data))]
        try:
            handler.send_response(200)
            handler.send_header("Content-Type", "video/mp4")
            handler.send_header("Content-Length", str(len(data)))
            handler.send_header("Accept-Ranges", "bytes")
            handler.send_header("Connection", "close")
            handler.end_headers()
            handler.wfile.write(prelude)
            handler.wfile.flush()
            print(f"MEDIA_GATED_HELD bytes={len(prelude)}", flush=True)
            self.held.set()
            released = self.gate.wait(22)
            print("MEDIA_GATED_RELEASED" if released else "MEDIA_GATED_TIMEOUT", flush=True)
            handler.wfile.write(data[len(prelude) :])
            handler.wfile.flush()
        except Exception:
            print("MEDIA_CLIENT_CLOSED", flush=True)

    def _note(self, handler: BaseHTTPRequestHandler, path: str) -> None:
        raw = str(handler.headers).lower()
        auth = "present" if "authorization:" in raw else "absent"
        secret = "present" if "training-reader-token" in raw else "absent"
        print(f"MEDIA_PRIVACY path={path} authorization={auth} token={secret}", flush=True)

    def _write(
        self,
        handler: BaseHTTPRequestHandler,
        status: int,
        body: bytes,
        content_type: str,
        content_range: str | None = None,
    ) -> None:
        handler.send_response(status)
        handler.send_header("Content-Type", content_type)
        handler.send_header("Content-Length", str(len(body)))
        handler.send_header("Accept-Ranges", "bytes")
        handler.send_header("Connection", "close")
        if content_range is not None:
            handler.send_header("Content-Range", content_range)
        handler.end_headers()
        handler.wfile.write(body)

    def _write_range_error(self, handler: BaseHTTPRequestHandler) -> None:
        handler.send_response(416)
        handler.send_header("Content-Range", f"bytes */{len(self.media)}")
        handler.send_header("Content-Length", "0")
        handler.send_header("Connection", "close")
        handler.end_headers()


def parse_range(header: str | None, size: int):
    """Return a byte span, None for a full response, or 'unsatisfiable'.

    One range is supported: bytes=start-end, bytes=start-, or bytes=-suffix.
    A comma means more than one range. That request is answered with the full
    body. A range that starts past the file is 416.
    """
    if not header:
        return None
    if "," in header or not header.startswith("bytes="):
        return None
    spec = header[6:].strip()
    try:
        if spec.startswith("-"):
            suffix = int(spec[1:])
            if suffix <= 0:
                return "unsatisfiable"
            start = max(size - suffix, 0)
            return start, size - 1
        start_text, end_text = spec.split("-", 1)
        start = int(start_text)
        end = size - 1 if end_text == "" else int(end_text)
    except ValueError:
        return None
    if start < 0 or start >= size or end < start:
        return "unsatisfiable"
    return start, min(end, size - 1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--delay", type=float, default=2.0)
    parser.add_argument("--gate-bytes", type=int, default=160_000)
    parser.add_argument("--flaky-failures", type=int, default=2)
    args = parser.parse_args()
    server = MediaFixtureServer(
        port=args.port,
        delay_s=args.delay,
        gate_bytes=args.gate_bytes,
        flaky_failures=args.flaky_failures,
    )
    print(f"MEDIA_READY port={server.server_address[1]}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
