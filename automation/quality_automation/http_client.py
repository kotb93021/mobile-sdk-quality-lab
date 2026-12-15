"""Minimal stdlib HTTP helper for owned local training services.

Redirects are refused. System proxies are disabled for these calls so a
training request cannot leave the configured loopback base URL.
"""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from .config import ALLOWED_HOSTS, AutomationConfig


class TransportError(Exception):
    """Network or timeout failure before a usable HTTP response."""


class InvalidResponseBody(Exception):
    """The server returned a body that is not valid JSON when JSON was required."""


@dataclass(frozen=True)
class HttpResponse:
    status: int
    body: Any
    raw: bytes


class _RefuseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        raise urllib.error.HTTPError(
            req.full_url,
            code,
            f"Redirect refused for training client: {newurl}",
            headers,
            fp,
        )


def _opener() -> urllib.request.OpenerDirector:
    # Empty ProxyHandler disables HTTP(S)_PROXY for this opener.
    return urllib.request.build_opener(_RefuseRedirect, urllib.request.ProxyHandler({}))


def _assert_loopback_request_url(url: str) -> None:
    host = (urlsplit(url).hostname or "").lower()
    if host not in ALLOWED_HOSTS:
        raise TransportError(f"Refusing non-loopback request host: {host!r}")


def request_json(
    config: AutomationConfig,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | None = None,
    token: str | None = None,
) -> tuple[int, Any]:
    """Send one JSON request. Returns (status, decoded_body_or_none)."""
    response = request(config, method, path, body=body, token=token, expect_json=True)
    return response.status, response.body


def request(
    config: AutomationConfig,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | None = None,
    token: str | None = None,
    expect_json: bool = True,
) -> HttpResponse:
    """Transport + decode only. Callers own assertions."""
    if not path.startswith("/"):
        raise ValueError("path must start with '/'")
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers: dict[str, str] = {}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    if data is not None:
        headers["Content-Type"] = "application/json"
    url = config.base_url.rstrip("/") + path
    _assert_loopback_request_url(url)
    call = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with _opener().open(call, timeout=config.request_timeout_seconds) as response:
            raw = response.read()
            payload = _decode(raw, expect_json=expect_json and bool(raw))
            return HttpResponse(status=response.status, body=payload, raw=raw)
    except urllib.error.HTTPError as error:
        raw = error.read() if error.fp is not None else b""
        if 300 <= error.code < 400:
            # Redirects are surfaced as HTTPError by _RefuseRedirect.
            return HttpResponse(status=error.code, body=_safe_text(raw), raw=raw)
        try:
            payload = _decode(raw, expect_json=expect_json and bool(raw))
        except InvalidResponseBody:
            payload = _safe_text(raw)
        return HttpResponse(status=error.code, body=payload, raw=raw)
    except urllib.error.URLError as error:
        raise TransportError(f"Transport failure for {method} {path}: {error}") from error
    except TimeoutError as error:
        raise TransportError(f"Timed out for {method} {path}") from error
    except socket.timeout as error:
        raise TransportError(f"Timed out for {method} {path}") from error


def _decode(raw: bytes, *, expect_json: bool) -> Any:
    if not raw:
        return None
    if not expect_json:
        return raw
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise InvalidResponseBody("Response body is not valid JSON.") from error


def _safe_text(raw: bytes) -> str:
    return raw.decode("utf-8", errors="replace")
