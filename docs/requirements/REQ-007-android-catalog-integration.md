# REQ-007 — Android catalog integration

Status: exercised on one emulator against the local training API. Not an Android release requirement.

The debug host keeps the REQ-006 smoke check and adds a story catalog. The catalog is loaded through `StoriesSDK.loadAvailableStories`. The application does not reimplement filtering or HTTP.

## REQ-007.1 States

The catalog section shows one of these states: Idle, Loading, Content, Empty, or Error.

Idle is the state before the first load in that activity instance. Loading is shown while a load is in progress, and the previous rows are cleared. Content lists the stories returned by the SDK. Empty is a successful load whose filtered list is empty. Error is a failed load. Error removes the previous rows. It does not keep showing the last success.

## REQ-007.2 Values

The evaluation instant for this phase is the lab constant `1000` milliseconds. The screen shows `Evaluation timestamp: 1000`. That number is not the device clock.

Rows show the SDK story id and `expiresAtMillis`, including the text `null` when the SDK value is null. Order is the SDK list order. The available count is the number of rows in Content, or 0 in Empty.

A story is available when its expiration is null or when `isExpired(1000, expiresAtMillis)` is false. The application calls the SDK for that decision.

## REQ-007.3 Behavior

Each load calls the SDK again. The OkHttp client used here has no response cache.

Only one catalog load is active for an activity instance. The Load Stories button is disabled during that load, and `CatalogLoadGate` rejects a second acquire. A result that arrives after `onDestroy` is not drawn. This requirement does not restore state across rotation or process death.

Unexpected exceptions are shown as Error. They are not turned into Empty. `StoryLoadResult.Failure` is also Error. The public failure object has no code, so the screen uses one message: `The catalog could not be loaded.` The UI does not claim to distinguish authentication, parsing, and transport.

## REQ-007.4 Network

The debug application may use cleartext HTTP only for `10.0.2.2`, `127.0.0.1`, and `localhost`. The training API keeps binding to `127.0.0.1`. The emulator reaches it at `http://10.0.2.2:8765/v1/stories`. Catalog reads use the fictional reader token `training-reader-token`. The unauthorized target uses `training-not-a-token`. The header is added only for GET when the scheme, host, port, and path match the selected endpoint. Writes stay on the editor token inside the training server's own tools, not in the app. Release builds do not compile the catalog selector, the URLs, or the tokens. The release manifest also removes OkHttp's merged `INTERNET` permission and does not add a cleartext policy. Removing that permission is not the same thing as omitting the debug code.

The target selector is a fixed list. It is not a text field for an arbitrary URL.

## REQ-007.5 Out of scope

Media playback, caching, a general retry policy, rotation, process death, API 24, a physical device, and a release-signed build are out of scope. ADR-006 stays open: one load is one `execute` call, not a proof of one physical HTTP request.
