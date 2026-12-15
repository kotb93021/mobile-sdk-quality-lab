"""Prepare a disposable training catalog through its HTTP API.

The server must already be listening. This script does not choose the database file.
"""

from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request

EDITOR = "training-editor-token"
KNOWN_IDS = (
    "story-001",
    "story-002",
    "story-active",
    "story-expired",
    "story-boundary",
    "story-open",
    "story-kept",
    "story-created",
    "story-null",
)


def request(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, bytes]:
    data = None if body is None else json.dumps(body).encode("utf-8")
    headers = {"Authorization": f"Bearer {EDITOR}"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    call = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(call, timeout=5) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def delete_known(base: str) -> None:
    status, raw = request(base, "GET", "/v1/stories")
    if status != 200:
        raise SystemExit(f"list failed {status} {raw!r}")
    present = [story["id"] for story in json.loads(raw.decode("utf-8"))["stories"]]
    for story_id in present:
        status, raw = request(base, "DELETE", f"/v1/stories/{story_id}")
        if status not in (204, 404):
            raise SystemExit(f"delete {story_id} failed {status} {raw!r}")


def create(base: str, story_id: str, expires) -> None:
    status, raw = request(
        base,
        "POST",
        "/v1/stories",
        {"id": story_id, "expiresAtMillis": expires},
    )
    if status != 201:
        raise SystemExit(f"create {story_id} failed {status} {raw!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--mode", choices=("mixed", "empty", "expired", "update"), required=True)
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    if args.mode == "update":
        status, raw = request(base, "PATCH", "/v1/stories/story-active", {"expiresAtMillis": 8000})
        if status != 200:
            raise SystemExit(f"update failed {status} {raw!r}")
    else:
        delete_known(base)
        if args.mode == "mixed":
            create(base, "story-active", 5000)
            create(base, "story-expired", 500)
            create(base, "story-boundary", 1000)
            create(base, "story-open", None)
        elif args.mode == "expired":
            create(base, "story-expired", 500)
            create(base, "story-boundary", 1000)
    status, raw = request(base, "GET", "/v1/stories")
    print(status)
    print(raw.decode("utf-8"))


if __name__ == "__main__":
    main()
