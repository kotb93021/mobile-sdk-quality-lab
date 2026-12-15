"""Bounded loopback checks for request-body alignment.

These checks use one training server process and raw sockets.
They do not call a production API.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HOST = "127.0.0.1"
READER = "training-reader-token"
EDITOR = "training-editor-token"


def start_server(database: Path) -> tuple[subprocess.Popen[str], int]:
    process = subprocess.Popen(
        [sys.executable, "server.py", "--port", "0", "--database", str(database)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert process.stdout is not None
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        line = process.stdout.readline()
        if line.startswith("LISTENING "):
            host, port = line.split()[1:]
            if host != HOST:
                raise SystemExit(f"server bound {host}")
            return process, int(port)
        if process.poll() is not None:
            raise SystemExit("server exited before listening")
    raise SystemExit("server did not listen")


def stop_server(process: subprocess.Popen[str]) -> None:
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def read_response(sock: socket.socket, deadline: float) -> bytes:
    sock.settimeout(0.2)
    chunks: list[bytes] = []
    while time.monotonic() < deadline:
        try:
            chunk = sock.recv(4096)
        except socket.timeout:
            if chunks:
                break
            continue
        if not chunk:
            break
        chunks.append(chunk)
    return b"".join(chunks)


def pipelined_reject_then_get(port: int) -> str:
    body = b'{"id":"story-reader-pipeline","expiresAtMillis":10}'
    request = (
        "POST /v1/stories HTTP/1.1\r\n"
        f"Host: {HOST}\r\n"
        f"Authorization: Bearer {READER}\r\n"
        "Content-Type: application/json\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: keep-alive\r\n"
        "\r\n"
    ).encode("ascii") + body + (
        "GET /v1/stories/story-001 HTTP/1.1\r\n"
        f"Host: {HOST}\r\n"
        f"Authorization: Bearer {EDITOR}\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("ascii")
    with socket.create_connection((HOST, port), timeout=3) as sock:
        sock.sendall(request)
        raw = read_response(sock, time.monotonic() + 3)
    text = raw.decode("utf-8", errors="replace")
    if "HTTP/1.1 403" not in text or "HTTP/1.1 200" not in text:
        print("CHECK pipeline status=FAIL")
        print(text[:500])
        return "fail"
    if "501" in text.split("HTTP/1.1 200", 1)[0]:
        print("CHECK pipeline status=FAIL code=501")
        return "fail"
    print("CHECK pipeline first=403 second=200")
    return "pass"


def stalled_body(port: int) -> str:
    request = (
        "POST /v1/stories HTTP/1.1\r\n"
        f"Host: {HOST}\r\n"
        f"Authorization: Bearer {EDITOR}\r\n"
        "Content-Type: application/json\r\n"
        "Content-Length: 200\r\n"
        "Connection: close\r\n"
        "\r\n"
        '{"id":"partial"'
    ).encode("ascii")
    started = time.monotonic()
    with socket.create_connection((HOST, port), timeout=3) as sock:
        sock.sendall(request)
        raw = read_response(sock, time.monotonic() + 3)
    elapsed = time.monotonic() - started
    text = raw.decode("utf-8", errors="replace")
    print(f"CHECK stall elapsed={elapsed:.2f}s bytes={len(raw)}")
    if not text.startswith("HTTP/1.1 "):
        print("CHECK stall status=NO_RESPONSE")
        return "no-response"
    status = text.split(" ", 2)[1]
    print(f"CHECK stall status={status}")
    if status != "400":
        return "fail"
    return "pass"


def slow_drip(port: int) -> str:
    # Bytes keep arriving, so an inactivity timeout would not fire.
    # The declared body is never completed. The client stops at 3.5 seconds.
    request = (
        "POST /v1/stories HTTP/1.1\r\n"
        f"Host: {HOST}\r\n"
        f"Authorization: Bearer {EDITOR}\r\n"
        "Content-Type: application/json\r\n"
        "Content-Length: 80\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("ascii")
    started = time.monotonic()
    deadline = started + 3.5
    got = b""
    sent = 0
    next_send = started
    with socket.create_connection((HOST, port), timeout=3) as sock:
        sock.sendall(request)
        sock.settimeout(0.2)
        while time.monotonic() < deadline and not got.startswith(b"HTTP/"):
            now = time.monotonic()
            if now >= next_send:
                try:
                    sock.sendall(b"x")
                except OSError:
                    break
                sent += 1
                next_send = now + 0.4
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                continue
            if not chunk:
                break
            got += chunk
            if b"\r\n\r\n" in got:
                break
    elapsed = time.monotonic() - started
    print(f"CHECK drip elapsed={elapsed:.2f}s sent_bytes={sent} bytes={len(got)}")
    if not got.startswith(b"HTTP/1.1 "):
        print("CHECK drip status=NO_RESPONSE")
        return "fail"
    status = got.decode("utf-8", errors="replace").split(" ", 2)[1]
    print(f"CHECK drip status={status}")
    if status != "400" or elapsed >= 3.5:
        return "fail"
    return "pass"


def main() -> int:
    with tempfile.TemporaryDirectory() as directory:
        process, port = start_server(Path(directory) / "checks.sqlite")
        try:
            pipeline = pipelined_reject_then_get(port)
            stall = stalled_body(port)
            drip = slow_drip(port)
        finally:
            stop_server(process)
    if pipeline != "pass" or stall != "pass" or drip != "pass":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
