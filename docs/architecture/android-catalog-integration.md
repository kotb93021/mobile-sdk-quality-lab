# Android catalog integration

Day 017 moves the load into a ViewModel. This page describes the Day 016 host that commit `897edac8af722b856523ccd756c0bf3affdae206` accepted. The later owner is `docs/architecture/android-lifecycle-state-management.md`.

The debug host has two jobs. The smoke section calls `isExpired`. The catalog section calls `StoriesSDK.loadAvailableStories`.

```text
MainActivity
  smoke views and the diagnostic cases
  attachCatalog
    DebugCatalogHost          debug source set only
      CatalogLoadGate         one active load
      ExecutorService         synchronous SDK call off the main thread
      TrainingCatalogClient   SDK OkHttp client plus a scoped bearer header
      HttpStorySource         one execute per loadStories
      StoriesSDK              filter at evaluation time 1000
      mapLoadResult           Success, empty Success, or Failure
```

`MainActivity` does not choose a training target and does not hold the executor. `attachCatalog` in the debug source set inflates the catalog section. The release source set shows one sentence, `This build does not load a catalog.`, and removes a `catalog_target` extra if one is present. Catalog labels live in the debug resources. The release compile does not contain `CatalogTarget`, the reader token, or `10.0.2.2`. Mapping types that carry no URL and no token stay in the main source set. Removing the release `INTERNET` permission is a separate restriction from that source-set split.

`10.0.2.2` is the emulator's name for the computer's loopback. The Python process still listens on `127.0.0.1` only. A browser on the computer uses `http://127.0.0.1:8765`. The emulator uses `http://10.0.2.2:8765`.

Catalog reads send the fictional reader token. The header is added only for GET when the scheme, host, port, and path match the selected endpoint. The training server still rejects that token for POST, PATCH, and DELETE. The unauthorized target sends `training-not-a-token`. Fixture preparation uses the editor token because it writes. The application does not.

The fixed targets are Training API port 8765, an unrecognized token on that port, a closed port 8766, a delay fixture on 8767, and a malformed fixture on 8768. The fixtures are not the training API. They exist because the training API does not delay a valid catalog or return a 200 with a broken JSON body.

The main thread draws states and handles the smoke button. The executor thread blocks inside OkHttp. When the activity is destroyed, a finished call may still be sitting in the executor, and the host discards that result. The call itself is not cancelled. Turning the device or killing the process is not handled here. `DebugCatalogHost` keeps an activity reference until `destroy`.

`StoryLoadResult.Failure` has no message. The screen therefore shows one error sentence for authentication failure, a closed port, and malformed JSON. Logcat records `Failure` or the exception class. It does not record the bearer token or the response body.

`HttpStorySource` still accepts an injected client and still exposes `newClient` with the same timeouts: 5 seconds connect, read, and write, and 10 seconds for the call. Redirects stay off. `retryOnConnectionFailure` stays false. ADR-006 stays open. One `execute` is not a one-request contract.
