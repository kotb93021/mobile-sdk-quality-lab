"""HTTP client redirect and proxy safety for training loopback calls."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from pathlib import Path

import pytest

from quality_automation.config import load_config
from quality_automation.http_client import TransportError, request, request_json


class _RedirectHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/leave":
            self.send_response(302)
            self.send_header("Location", "https://example.com/escaped")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/loopback-target":
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/bounce-local":
            self.send_response(302)
            self.send_header("Location", "/loopback-target")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


@pytest.fixture
def redirect_service(tmp_path: Path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _RedirectHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    config = load_config(
        {
            "base_url": f"http://127.0.0.1:{port}",
            "request_timeout_seconds": 3,
            "artifact_dir": tmp_path / "out",
            "execution_id": "http-safety",
        }
    )
    try:
        yield config
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.mark.unit
def test_external_redirect_is_refused(redirect_service, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("http_proxy", "http://127.0.0.1:9")
    status, body = request_json(redirect_service, "GET", "/leave")
    assert status == 302
    assert "escaped" in str(body) or body is not None


@pytest.mark.unit
def test_local_redirect_is_also_refused(redirect_service) -> None:
    # Training client does not follow redirects of any destination.
    response = request(redirect_service, "GET", "/bounce-local")
    assert response.status == 302


@pytest.mark.unit
def test_proxy_env_does_not_block_loopback_get(redirect_service, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("http_proxy", "http://127.0.0.1:9")
    status, payload = request_json(redirect_service, "GET", "/loopback-target")
    assert status == 200
    assert payload == {"ok": True}


@pytest.mark.unit
def test_non_loopback_url_refused_before_socket() -> None:
    from types import SimpleNamespace

    from quality_automation import http_client

    config = SimpleNamespace(base_url="http://example.com", request_timeout_seconds=1)
    with pytest.raises(TransportError, match="non-loopback"):
        http_client.request(config, "GET", "/v1/stories")  # type: ignore[arg-type]
