# Android lifecycle and catalog state

Day 016 kept the load inside the debug activity binder. That binder held the activity until destroy, and it did not cancel the OkHttp call. A new activity after rotation started at Idle. This page is the Day 017 owner.

```text
MainActivity                         draws smoke and the catalog slot
  ComponentActivity                  ViewModel store and saved-state registry
  DebugCatalogHost                   observers and view updates only
    CatalogViewModel                 survives a new activity in the same process
      CatalogLoadCoordinator         one generation for the active load
      ExecutorService                one background thread for the blocking SDK call
      OwnedCall                      cancels that load's Call only
      trainingCatalogClient          new client from HttpStorySource.newClient
      SavedStateHandle               target wire name and requested flag
```

The release activity still shows `This build does not load a catalog.` The lifecycle classes that talk to the training API stay in the debug source set. `CatalogLoadCoordinator` has no URL and no token, so it lives in the main source set and can be tested on the JVM.

## What is UI state and what is the operation

The UI state is Idle, Loading, Content, Empty, or Error. Content holds the story id and the expiration the SDK returned, in that order. The operation id is the generation number. The selected target wire name and the requested flag are the only values written into saved state. The executor, the client, the call, and the catalog body are not saved.

## Threads

Button clicks and result publication run on the main thread. `loadAvailableStories` runs on the owner's single-thread executor. LiveData delivers observer calls on the main thread, and the host updates views there. The host removes its observers in `destroy`. The ViewModel does not keep those observers.

## Request identity

`load` increments the generation and publishes Loading. A second `load` while that generation is active returns null. `publishResult` draws a success or a failure only when the generation is still the active one and the owner is not closed. Cancel and a different target increment the generation, clear the active load, and publish Idle. The same target does not invalidate the load.

## Cancellation

Each load builds a client with `HttpStorySource.newClient().newBuilder()`. The debug builder sets a 60 second read timeout and a 75 second call timeout. The `newClient()` defaults stay 5 seconds for connect, read, and write, and 10 seconds for the call. One interceptor adds the reader token only for the matching GET. A second interceptor binds `chain.call()` to an `OwnedCall`. `cancel` calls `Call.cancel` on that call and reports whether a call was bound and whether that call is canceled. It does not call `cancelAll` on a shared dispatcher. A second OkHttpClient is a different set of calls. The JVM test reads a 200 from that second client after the owned call is cancelled. Cancelling the call does not by itself prove the server closed the socket.

Cancel can happen before `bind`, while `execute` is running, or after a result was posted. The generation check still drops a late result when the call has already finished. `Executor.shutdownNow` and `Future.cancel` are not treated as proof that the HTTP call stopped. Closing the owner does both: it cancels the owned call and it shuts down the executor.

The training server can still print `FIXTURE GET` or `GET /v1/stories` after the client has dropped the result. Client cancellation is not a server abort.

## Saved state

`catalog_target` is the wire name. `catalog_requested` is true after the user starts a load and false after cancel. A new ViewModel with `catalog_requested=true` starts a new load. A new ViewModel without that flag stays Idle. Configuration change does not create a new ViewModel, so it does not apply this rule again.

## Dependencies

The app pins `androidx.activity:activity:1.9.3` so the activity can be a `ComponentActivity` without AppCompat. It pins `androidx.lifecycle:lifecycle-viewmodel-savedstate:2.8.7` for `ViewModel` and `SavedStateHandle`, and `androidx.lifecycle:lifecycle-livedata:2.8.7` so observation stops when the activity is destroyed. The test compile adds `mockwebserver3:5.4.0`, the same OkHttp line the SDK tests already use. No coroutine library and no toolchain upgrade were added.

## What this does not prove

Repeated rotation without a crash does not prove there is no leak. A JVM test does not prove the activity was recreated. One API 37 emulator does not prove API 24 or a physical device. ADR-006 stays open.
