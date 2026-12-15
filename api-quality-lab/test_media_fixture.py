"""Checks the loopback media fixture bytes and headers."""

from __future__ import annotations

import socket
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from fixtures.media_fixture_server import INVALID_BODY, MEDIA_FILE, MediaFixtureServer, parse_range


class MediaFixtureTest(unittest.TestCase):
    def setUp(self) -> None:
        self.server = MediaFixtureServer(port=0, delay_s=0.05, gate_bytes=32, flaky_failures=2)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.media = MEDIA_FILE.read_bytes()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def test_full_file_matches_the_synthetic_bytes(self) -> None:
        status, headers, body = self._get("/media/story-motion.mp4")
        self.assertEqual(200, status)
        self.assertEqual("video/mp4", headers["Content-Type"])
        self.assertEqual(str(len(self.media)), headers["Content-Length"])
        self.assertEqual(self.media, body)

    def test_closed_range_returns_those_bytes(self) -> None:
        status, headers, body = self._get("/media/story-motion.mp4", {"Range": "bytes=0-99"})
        self.assertEqual(206, status)
        self.assertEqual(self.media[:100], body)
        self.assertEqual(f"bytes 0-99/{len(self.media)}", headers["Content-Range"])
        self.assertEqual("100", headers["Content-Length"])

    def test_open_and_suffix_ranges(self) -> None:
        status, _, body = self._get("/media/story-motion.mp4", {"Range": "bytes=100-"})
        self.assertEqual(206, status)
        self.assertEqual(self.media[100:], body)
        status, headers, body = self._get("/media/story-motion.mp4", {"Range": "bytes=-10"})
        self.assertEqual(206, status)
        self.assertEqual(self.media[-10:], body)
        self.assertIn(f"{len(self.media) - 10}-{len(self.media) - 1}/{len(self.media)}", headers["Content-Range"])

    def test_unsatisfiable_range_and_multipart_range(self) -> None:
        status, headers, body = self._get("/media/story-motion.mp4", {"Range": "bytes=999999999-999999999"})
        self.assertEqual(416, status)
        self.assertEqual(f"bytes */{len(self.media)}", headers["Content-Range"])
        self.assertEqual(b"", body)
        status, _, body = self._get("/media/story-motion.mp4", {"Range": "bytes=0-1,2-3"})
        self.assertEqual(200, status)
        self.assertEqual(self.media, body)

    def test_flaky_then_missing_and_invalid(self) -> None:
        first = self._status("/media/flaky.mp4")
        second = self._status("/media/flaky.mp4")
        status, headers, body = self._get("/media/flaky.mp4")
        self.assertEqual(503, first)
        self.assertEqual(503, second)
        self.assertEqual(200, status)
        self.assertEqual(self.media, body)
        self.assertEqual("video/mp4", headers["Content-Type"])
        self.assertEqual(404, self._status("/media/missing.mp4"))
        status, headers, body = self._get("/media/invalid.mp4")
        self.assertEqual(200, status)
        self.assertEqual("text/plain", headers["Content-Type"])
        self.assertEqual(INVALID_BODY, body)

    def test_gated_body_continues_after_release(self) -> None:
        box: dict[str, bytes] = {}

        def read() -> None:
            status, _, body = self._get("/media/gated.mp4")
            box["status"] = status
            box["body"] = body

        worker = threading.Thread(target=read)
        worker.start()
        self.assertTrue(self.server.held.wait(2))
        self.assertNotIn("body", box)
        urllib.request.urlopen(self.base + "/control/release", data=b"", timeout=2).read()
        worker.join(timeout=3)
        self.assertEqual(200, box["status"])
        self.assertEqual(self.server.hold_media, box["body"])

    def test_unknown_path_is_not_a_file_read(self) -> None:
        self.assertEqual(404, self._status("/media/../secret.txt"))
        self.assertEqual(404, self._status("/C:/Windows/win.ini"))

    def test_unavailable_port_refuses_the_connection(self) -> None:
        sock = socket.socket()
        sock.bind(( "127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        with self.assertRaises(urllib.error.URLError):
            urllib.request.urlopen(f"http://127.0.0.1:{port}/media/story-motion.mp4", timeout=2)

    def test_range_parser_edges(self) -> None:
        self.assertIsNone(parse_range(None, 20))
        self.assertEqual((0, 4), parse_range("bytes=0-4", 20))
        self.assertEqual("unsatisfiable", parse_range("bytes=20-21", 20))

    def _status(self, path: str) -> int:
        status, _, _ = self._get(path)
        return status

    def _get(self, path: str, headers: dict[str, str] | None = None):
        request = urllib.request.Request(self.base + path, headers=headers or {})
        try:
            with urllib.request.urlopen(request, timeout=3) as response:
                return response.status, dict(response.headers), response.read()
        except urllib.error.HTTPError as error:
            return error.code, dict(error.headers), error.read()


if __name__ == "__main__":
    unittest.main()
