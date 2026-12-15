# INV-005 — HTTP connection reuse after a rejected body

Date: 9 December 2026

This is a defect in the local training API. It is not a production incident, and it is not an Android SDK defect. No customer traffic was involved.

## Historical failure

The first Postman CLI run of the story-catalog collection, on 9 December 2026, executed 27 requests and 105 assertions. Three assertions failed, all in `API-018`. The runner exit code was 1.

`API-017` was a reader `POST` and correctly returned `403`. The next request on that connection, `GET /v1/stories`, was reported as:

`501 Unsupported method ('{"id":"story-reader-must-not-create","expiresAtMillis":10}GET')`

The response content type was `text/html`, so the JSON assertions failed as well. The later requests in the collection still ran. This record is the CLI output from that run. It was not reconstructed from a guessed log.

## Cause

The server decided the reader token was forbidden and wrote the `403` before it read the `Content-Length` body. HTTP keep-alive then treated the unread body bytes as the start of the next request. The parser saw the JSON text followed by `GET` and returned `501`.

A complete body that is drained before the response does not leave that misalignment. A raw socket check on 9 December 2026 sent the reader `POST` and the editor `GET` on one connection. The server returned `403` and then `200` for `story-001`.

## Further defect, same read

Draining the body with a blocking `read` has no deadline. A second socket check declared `Content-Length: 200`, sent only `{"id":"partial"`, and waited. Before the correction below, the client waited 3.11 seconds and received 0 bytes. The handler was still blocked inside the body read. That is the same stream: bytes that have not arrived yet cannot be skipped, and a later request on that connection would be read from the wrong offset.

## Correction

The body read now has a 2 second deadline and must return exactly `Content-Length` bytes. A rejected request with a complete body still discards those bytes and may reuse the connection. A short read, a timeout, or a body larger than 8192 bytes sets the connection to close. An oversized body is drained only up to one megabyte so the client can still read the `400`, and the connection is then closed.

After that change, the same stalled socket received HTTP `400` in 2.02 seconds, 284 bytes. The pipelined reader `POST` still received `403` and then `200`.

## What this does not prove

The training client sends `Content-Length`. A chunked body is treated as an empty body. Extra bytes after a correct `Content-Length` can still sit in front of the next request; this suite does not send those bytes. After a finished read, the socket is given a 2 second inactivity timeout, so an idle keep-alive that waits longer than that for its next request ends. The collection requests are closer together than that. This is not a general production HTTP server.

## Independent review, 9 December 2026

The stalled-body check sends part of the body and then sends nothing. That check cannot tell an inactivity timeout from one deadline for the whole read. Before the correction below, `read_exact` called `settimeout(2)` once. A review probe declared `Content-Length: 40`, sent one byte about every 0.4 seconds, and stopped after 8 bytes. The server answered HTTP 400 at 5.08 seconds. That is about 2 seconds after the last byte, not 2 seconds after the read started. The contract's 2 second body limit is the stronger rule.

`read_exact` now stores one monotonic deadline at the start of the read and passes only the time still left to each socket read. It uses `read1`, because `rfile.read(count)` waits until that many bytes arrive and would let each new byte postpone the wait. A later byte does not move the deadline. The same probe shape is now `slow_drip` in `connection_checks.py`: the client keeps sending and gives up at 3.5 seconds if no response has arrived. On the restored run, that check printed `elapsed=2.02s`, `sent_bytes=5`, HTTP 400, and the script exited 0. Five bytes had been sent and the declared length was 80, so the response arrived while the body was still incomplete. An indefinitely slow upload that continues past the deadline is closed for this read. This still does not bound every future socket, a chunked body, or bytes that arrive after a correct `Content-Length`.
