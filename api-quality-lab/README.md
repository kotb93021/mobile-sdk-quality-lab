# API quality lab

This folder is a separate training API and a Postman collection. It does not change the Android SDK, and it does not call a real Storyteller service.

The server uses the Python standard library. It keeps stories in memory and listens on `127.0.0.1`. Stopping the process throws that memory away. The next start loads the same seed.

The bearer tokens in the environment file are fictional classroom fixtures. They are not secrets.

## Run the API

From this folder, a persistent catalog file:

```text
python server.py --port 8765 --database data/catalog.sqlite
```

Open `http://127.0.0.1:8765/health`. Stop the process with Ctrl+C in that same terminal. Start the same command again to keep the rows. Do not stop unrelated Python processes.

`run-collection.ps1` creates a different database file for that run only and deletes it afterwards. It does not delete `data/catalog.sqlite`.

## Run the collection

`run-collection.ps1` starts the server on a free loopback port, waits until `/health` returns 200, runs the collection, writes a local report, and stops the server process it started.

The runner is the Postman CLI, Collection format v2.1. Node.js was not installed on this machine, so Newman was not installed. The CLI binary is downloaded under `.tools/`, which is gitignored. The script passes `--no-report-events` and does not sign in.

## Documents

| File | What it answers |
|---|---|
| `docs/api-contract.md` | Status codes, bodies, errors, and the fixture tokens |
| `docs/test-plan.md` | API-001 through API-023 and the request order |
| `docs/verification.md` | Commands that were actually run |
| `docs/postman-walkthrough.md` | How to repeat the work in the desktop app |
