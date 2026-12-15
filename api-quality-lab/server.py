"""Local training API for story-catalog exercises.

This process is not the Android SDK and it is not a Storyteller service.
It listens on 127.0.0.1 only. Stories are stored in the SQLite file given
by --database. A new file receives the seed catalog. An existing catalog
file keeps its rows, including deletions. The bearer tokens below are
fictional classroom fixtures, not secrets.
"""

from __future__ import annotations

import argparse
import json
import socket
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from repository import DuplicateStoryId, StoryRepository

HOST = "127.0.0.1"
MAX_BODY_BYTES = 8192
BODY_READ_TIMEOUT_SECONDS = 2
SAFE_INTEGER_MAX = 9007199254740991
# Synthetic Story Catalog Administration Dashboard (training UI only).
DASHBOARD_ROOT = Path(__file__).resolve().parent / "web" / "catalog-admin"
DASHBOARD_FILES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/app.css": "app.css",
    "/app.js": "app.js",
}

# Non-secret educational fixtures. They are not production credentials.
READER_TOKEN = "training-reader-token"
EDITOR_TOKEN = "training-editor-token"

def json_bytes(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def valid_story_id(value: Any) -> bool:
    if not isinstance(value, str) or value == "" or len(value) > 128:
        return False
    return not any(character == "/" or ord(character) < 32 for character in value)


def expires_error(value: Any) -> str | None:
    if value is None:
        return None
    # bool is a subclass of int. True must not be stored as 1.
    if isinstance(value, bool) or not isinstance(value, int):
        return "expiresAtMillis must be an integer or null."
    if value < -SAFE_INTEGER_MAX or value > SAFE_INTEGER_MAX:
        return "expiresAtMillis is outside the safe integer range."
    return None


class CatalogHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "TrainingCatalog/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Method and path only. Do not write headers or bodies.
        try:
            method = str(args[0]).split(" ", 1)[0]
            path = urlsplit(self.path).path
            print(f"{method} {path} {args[1]}", flush=True)
        except Exception:
            print("request completed", flush=True)

    def do_GET(self) -> None:
        self.route("GET")

    def do_POST(self) -> None:
        self.route("POST")

    def do_PATCH(self) -> None:
        self.route("PATCH")

    def do_DELETE(self) -> None:
        self.route("DELETE")

    def do_PUT(self) -> None:
        self.route("PUT")

    def do_HEAD(self) -> None:
        self.route("HEAD")

    def route(self, method: str) -> None:
        try:
            self.dispatch(method)
        except Exception:
            self.respond(
                500,
                {"error": {"code": "internal_error", "message": "The request could not be completed."}},
            )

    def dispatch(self, method: str) -> None:
        self._body_consumed = False
        parts = urlsplit(self.path)
        path = unquote(parts.path)
        if path != "/" and path.endswith("/"):
            path = path[:-1]

        if path == "/health":
            if method != "GET":
                self.method_not_allowed("GET")
                return
            self.respond(200, {"status": "ok"})
            return

        if path in DASHBOARD_FILES:
            if method != "GET":
                self.method_not_allowed("GET")
                return
            self.serve_dashboard(DASHBOARD_FILES[path])
            return

        if path == "/v1/stories":
            if method not in {"GET", "POST"}:
                self.method_not_allowed("GET, POST")
                return
            if not self.authorize(method):
                return
            if method == "GET":
                self.respond(200, {"stories": self.repository.list_stories()})
                return
            self.create_story()
            return

        prefix = "/v1/stories/"
        if path.startswith(prefix) and path.count("/") == 3:
            story_id = path[len(prefix) :]
            if method not in {"GET", "PATCH", "DELETE"}:
                self.method_not_allowed("GET, PATCH, DELETE")
                return
            if not self.authorize(method):
                return
            if not valid_story_id(story_id):
                self.respond(400, error_body("validation_error", "id must be a non-empty string."))
                return
            if method == "GET":
                self.read_story(story_id)
                return
            if method == "PATCH":
                self.patch_story(story_id)
                return
            self.delete_story(story_id)
            return

        self.respond(404, error_body("not_found", "The resource was not found."))

    def authorize(self, method: str) -> bool:
        header = self.headers.get("Authorization")
        if header is None:
            self.respond(401, error_body("unauthorized", "Authentication is required."))
            return False
        scheme, _, token = header.partition(" ")
        if scheme != "Bearer" or token == "" or " " in token:
            self.respond(401, error_body("unauthorized", "The bearer token is not recognized."))
            return False
        if token == EDITOR_TOKEN:
            return True
        if token == READER_TOKEN:
            if method in {"POST", "PATCH", "DELETE"}:
                self.respond(403, error_body("forbidden", "This token cannot change stories."))
                return False
            return True
        self.respond(401, error_body("unauthorized", "The bearer token is not recognized."))
        return False

    def create_story(self) -> None:
        payload, failed = self.read_json_object(("id", "expiresAtMillis"))
        if failed or payload is None:
            return
        story_id = payload["id"]
        if not valid_story_id(story_id):
            self.respond(400, error_body("validation_error", "id must be a non-empty string."))
            return
        expires_message = expires_error(payload["expiresAtMillis"])
        if expires_message is not None:
            self.respond(400, error_body("validation_error", expires_message))
            return
        expires_at_millis = payload["expiresAtMillis"]
        story = {"id": story_id, "expiresAtMillis": expires_at_millis}
        try:
            self.repository.insert_story(story_id, expires_at_millis)
        except DuplicateStoryId:
            self.respond(409, error_body("conflict", "A story with this id already exists."))
            return
        self.respond(201, story)

    def read_story(self, story_id: str) -> None:
        story = self.repository.get_story(story_id)
        if story is None:
            self.respond(404, error_body("not_found", "Story not found."))
            return
        self.respond(200, story)

    def patch_story(self, story_id: str) -> None:
        if self.repository.get_story(story_id) is None:
            self.respond(404, error_body("not_found", "Story not found."))
            return
        payload, failed = self.read_json_object(("expiresAtMillis",))
        if failed or payload is None:
            return
        expires_at_millis = payload["expiresAtMillis"]
        expires_message = expires_error(expires_at_millis)
        if expires_message is not None:
            self.respond(400, error_body("validation_error", expires_message))
            return
        stored = self.repository.update_expiration(story_id, expires_at_millis)
        if not stored:
            self.respond(404, error_body("not_found", "Story not found."))
            return
        self.respond(200, {"id": story_id, "expiresAtMillis": expires_at_millis})

    def delete_story(self, story_id: str) -> None:
        if not self.repository.delete_story(story_id):
            self.respond(404, error_body("not_found", "Story not found."))
            return
        self.respond(204, None)

    @property
    def repository(self) -> StoryRepository:
        return self.server.repository  # type: ignore[attr-defined]

    def read_json_object(self, allowed: tuple[str, ...]) -> tuple[dict[str, Any] | None, bool]:
        raw, failed = self.read_limited_body()
        if failed:
            return None, True
        content_type = self.headers.get("Content-Type", "")
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type != "application/json":
            self.respond(400, error_body("unsupported_media_type", "Content-Type must be application/json."))
            return None, True
        if raw is None or raw == b"":
            self.respond(400, error_body("malformed_json", "The request body is not valid JSON."))
            return None, True
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            self.respond(400, error_body("invalid_utf8", "The request body is not valid UTF-8."))
            return None, True
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            self.respond(400, error_body("malformed_json", "The request body is not valid JSON."))
            return None, True
        if not isinstance(payload, dict):
            self.respond(400, error_body("validation_error", "The request body must be a JSON object."))
            return None, True
        unknown = sorted(key for key in payload if key not in allowed)
        if unknown:
            self.respond(400, error_body("validation_error", f"Unknown field '{unknown[0]}'."))
            return None, True
        missing = [key for key in allowed if key not in payload]
        if missing:
            self.respond(400, error_body("validation_error", f"{missing[0]} is required."))
            return None, True
        return payload, False

    def read_limited_body(self) -> tuple[bytes | None, bool]:
        self._body_consumed = True
        length, invalid = self.content_length()
        if invalid:
            self.close_connection = True
            self.respond(400, error_body("validation_error", "Content-Length is not an integer."))
            return None, True
        if length is None:
            return b"", False
        if length > MAX_BODY_BYTES:
            self.discard_bounded(length)
            self.close_connection = True
            self.respond(400, error_body("payload_too_large", "The request body exceeds the limit."))
            return None, True
        body = self.read_exact(length)
        if body is None:
            self.close_connection = True
            self.respond(400, error_body("malformed_json", "The request body is not valid JSON."))
            return None, True
        return body, False

    def content_length(self) -> tuple[int | None, bool]:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            return None, False
        try:
            length = int(raw_length)
        except ValueError:
            return None, True
        if length < 0:
            return None, True
        return length, False

    def read_exact(self, length: int) -> bytes | None:
        # One limit for this read. A byte that arrives during the read does
        # not start the 2 seconds again. The socket timeout is only how this
        # limit is applied to each recv.
        deadline = time.monotonic() + BODY_READ_TIMEOUT_SECONDS
        chunks: list[bytes] = []
        remaining = length
        try:
            while remaining > 0:
                remaining_time = deadline - time.monotonic()
                if remaining_time <= 0:
                    return None
                self.connection.settimeout(remaining_time)
                # read() would wait until the whole count arrived and would
                # let each new byte postpone that wait. read1 returns after
                # one socket read so the deadline above still applies.
                chunk = self.rfile.read1(min(65536, remaining))
                if not chunk:
                    return None
                chunks.append(chunk)
                remaining -= len(chunk)
        except (TimeoutError, socket.timeout):
            return None
        self.connection.settimeout(BODY_READ_TIMEOUT_SECONDS)
        return b"".join(chunks)

    def discard_bounded(self, length: int) -> None:
        # Read enough of a modest oversize body for the client to receive the
        # 400. Stop at one megabyte, and always close afterwards.
        self.read_exact(min(length, 1_000_000))

    def method_not_allowed(self, allow: str) -> None:
        self.discard_unread_body()
        body = json_bytes(error_body("method_not_allowed", "This method is not supported."))
        self.send_response(405)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Allow", allow)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def discard_unread_body(self) -> None:
        if getattr(self, "_body_consumed", False):
            return
        self._body_consumed = True
        length, invalid = self.content_length()
        if invalid:
            self.close_connection = True
            return
        if length is None or length <= 0:
            return
        if length > MAX_BODY_BYTES:
            self.discard_bounded(length)
            self.close_connection = True
            return
        if self.read_exact(length) is None:
            self.close_connection = True

    def respond(self, status: int, payload: dict[str, Any] | None) -> None:
        self.discard_unread_body()
        body = b"" if payload is None else json_bytes(payload)
        self.send_response(status)
        if payload is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def serve_dashboard(self, relative_name: str) -> None:
        """Serve the training dashboard from an allow-listed relative file name."""
        self.discard_unread_body()
        target = (DASHBOARD_ROOT / relative_name).resolve()
        try:
            target.relative_to(DASHBOARD_ROOT.resolve())
        except ValueError:
            self.respond(404, error_body("not_found", "The resource was not found."))
            return
        if not target.is_file():
            self.respond(404, error_body("not_found", "The resource was not found."))
            return
        body = target.read_bytes()
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
        }.get(target.suffix.lower(), "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def error_body(code: str, message: str) -> dict[str, Any]:
    return {"error": {"code": code, "message": message}}


class CatalogServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], repository: StoryRepository):
        self.repository = repository
        super().__init__(server_address, CatalogHandler)


def main() -> None:
    parser = argparse.ArgumentParser(description="Loopback story-catalog training API")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--database",
        default=str(Path(__file__).resolve().parent / "data" / "catalog.sqlite"),
        help="SQLite file for this catalog. A new file is seeded. An existing catalog file is kept.",
    )
    args = parser.parse_args()
    if args.port < 0 or args.port > 65535:
        raise SystemExit("Port must be from 0 through 65535.")
    repository = StoryRepository(Path(args.database))
    server = CatalogServer((HOST, args.port), repository)
    host, port = server.server_address[:2]
    print(f"LISTENING {host} {port}", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
