# Postman walkthrough

This session ran the collection with the Postman CLI. It did not click through the Postman desktop window. The desktop application is installed on this machine, and the steps below are the manual path that matches the files in this folder.

1. Choose one startup. A persistent catalog keeps the file between restarts:

```text
python server.py --port 8765 --database data/catalog.sqlite
```

Stopping that process with Ctrl+C and starting the same command again keeps every create, update, and delete. A deleted seed story stays deleted.

A repeatable collection run uses a new database file and deletes that file when it finishes:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File run-collection.ps1
```

That script does not delete `data/catalog.sqlite`. Use it when the collection must see the original seed.

The first line from the server prints `LISTENING 127.0.0.1` and the port. Leave a manually started server running.
2. Open the Postman desktop application.
3. Import `postman/story-catalog.postman_collection.json`. Import `postman/local-loopback.postman_environment.json`. Use Import, not a cloud workspace upload.
4. Select the environment named `Story Catalog Local Loopback`. Its `base_url` is `http://127.0.0.1:8765`. If you chose another port, change only `base_url`.
5. Open `API-001 Health`. The URL is `{{base_url}}/health`. It has no Authorization header. Send it.
6. The response pane shows status `200`, header `Content-Type: application/json; charset=utf-8`, and body `{"status":"ok"}`. The Test Results tab shows the `pm.test` lines for that request.
7. Use the collection runner on the local collection. Do not send the run to Postman Cloud. The folders run in order: health and reads, authentication, payload checks, then the CRUD lifecycle.
8. A successful lifecycle shows `API-005` as `201` for `story-created`, `API-008` as `200` with expiration `12000`, and `API-010` as `204` with an empty body.
9. Negative examples in the same run: `API-004` is `404`, `API-014` is `400` for `{`, `API-015` is `401`, and `API-017` is `403` for the reader token.
10. Return to the server terminal and press Ctrl+C. That stops only the server you started.

Schema checks and value checks are different. A schema check accepts any story object with a string `id` and an integer or null `expiresAtMillis`. The value check for `API-006` requires the id `story-created` and the expiration `9000`, which is written in the test. The test does not read the expiration back out of the response and then compare it with itself.

The collection is v2.1 JSON. Current Postman documentation says Newman runs that format and does not run Collection v3. The Postman CLI runs both. This project uses the CLI because Node.js and Newman were not available, and because the CLI can run the v2.1 file locally without an account.
