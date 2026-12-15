# ADR-010: ViewModel-owned catalog load

- Status: Accepted for the debug host
- Date: 12 December 2026

## Context

The Day 016 debug host stored the catalog load in the activity binder. Rotation created a new activity at Idle. The running OkHttp call was not cancelled. The activity reference lived until `destroy`. Saved state was not used. ADR-006 is still open and the SDK timeouts stay as they are.

## Decision

`MainActivity` extends `ComponentActivity`. The debug catalog state lives in `CatalogViewModel`. The activity only observes `LiveData` and updates views on the main thread. The ViewModel does not retain the activity.

Each load has a generation in `CatalogLoadCoordinator`. Results for any other generation are dropped. Explicit cancel and a target change during loading publish Idle. Closing the ViewModel drops later results, cancels the owned call, and shuts down the owned executor.

The HTTP client for a load comes from `HttpStorySource.newClient()`. The debug builder then sets a 60 second read timeout and a 75 second call timeout so one local fixture can keep a response unsent across activity recreation. `newClient()` defaults stay 5 seconds for connect, read, and write, and 10 seconds for the whole call. An `OwnedCall` cancels that load's `Call` and reports whether a call was bound and whether that call is canceled. Shared `cancelAll` is not used. The no-cache policy stays. The reader-token rule stays. ADR-006 stays open.

Saved state stores the target wire name and whether a load was requested. It does not store the catalog. A restored process starts a new load when that flag is true. A fresh launch stays Idle.

The pinned AndroidX artifacts are `androidx.activity:activity:1.9.3`, `androidx.lifecycle:lifecycle-viewmodel-savedstate:2.8.7`, and `androidx.lifecycle:lifecycle-livedata:2.8.7`.

## Consequences

Rotation in the same process keeps the owner and the in-flight generation. Process death does not display the previous body as a new response. A cancelled or obsolete result can still be produced by the server. The release variant still does not load a catalog. This ADR does not accept an Android release and does not choose an HTTP retry policy.

## Not chosen

Disabling activity recreation, storing the catalog in saved state, a coroutine library, and `OkHttpClient.dispatcher.cancelAll` on a shared client were rejected.
