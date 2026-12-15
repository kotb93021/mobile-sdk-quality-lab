"""Loopback probes that a text collection runner does not send.

The tokens are the same fictional fixtures documented in the contract.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

EDITOR = "training-editor-token"


def call(base_url: str, method: str, path: str, body: bytes | None, token: str | None) -> tuple[int, bytes]:
    headers = {}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(base_url + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def main() -> int:
    base_url = sys.argv[1]
    status, raw = call(base_url, "POST", "/v1/stories", b"\xff\xfe", EDITOR)
    payload = json.loads(raw.decode("utf-8"))
    if status != 400 or payload["error"]["code"] != "invalid_utf8":
        print(f"PROBE utf8 status={status} code={payload.get('error', {}).get('code')}")
        return 1
    print("PROBE utf8 status=400 code=invalid_utf8")

    oversized = b'{"id":"too-big","expiresAtMillis":1,"pad":"' + (b"a" * 9000) + b'"}'
    status, raw = call(base_url, "POST", "/v1/stories", oversized, EDITOR)
    payload = json.loads(raw.decode("utf-8"))
    if status != 400 or payload["error"]["code"] != "payload_too_large":
        print(f"PROBE size status={status} code={payload.get('error', {}).get('code')}")
        return 1
    print("PROBE size status=400 code=payload_too_large")

    status, raw = call(base_url, "GET", "/v1/stories/story-001", None, EDITOR)
    story = json.loads(raw.decode("utf-8"))
    if status != 200 or story != {"id": "story-001", "expiresAtMillis": 5000}:
        print(f"PROBE seed status={status}")
        return 1
    print("PROBE seed status=200 expiresAtMillis=5000")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
