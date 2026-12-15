# REQ-008 Android lifecycle, state, and cancellation

The debug catalog keeps the Day 016 screen states: Idle, Loading, Content, Empty, and Error. Empty is a successful load with no available stories. Error is a failed load. A failed load is not drawn as Empty.

The catalog body is not cached in the app and is not written into saved state. Each accepted load calls the network again. The SDK error object is unchanged: `StoryLoadResult.Failure` still has no code and no message.

## State owner

The activity draws the latest state. It does not own the load, the executor, or the HTTP call. The owner is a `ViewModel` stored by the activity. The owner does not keep an activity, a view, or a view callback.

## Transitions

| From | Action | To | Result rule |
|---|---|---|---|
| Idle | Load | Loading | New generation. Previous rows are cleared |
| Loading | Another load | Loading | Rejected. The generation does not change |
| Loading | Success with rows | Content | Rows and order come from the SDK result |
| Loading | Success with no rows | Empty | Not an error |
| Loading | Failure | Error | The fixed error sentence. Not Empty |
| Loading | Cancel | Idle | The generation is no longer current. Rows stay clear |
| Loading | Different target | Idle | The old generation is no longer current. Rows stay clear. A new load starts only when the user taps Load |
| Loading | Same target again | Loading | The in-flight load continues |
| Any | Owner closed | no further draw | A later result is dropped |

A new activity in the same process draws the current state, including Loading. It does not start a second load for the operation that is already running.

## Configuration change

Rotating the device creates a new activity. The same owner and the same in-flight generation remain. The visible rows, when the state is Content, are the rows already held by the owner. Rotation does not by itself send another catalog request.

## Background

Leaving the app and coming back, while the process and the owner stay alive, keeps the current state. It does not start another load for the same operation.

## Close

Finishing the activity clears the owner. The owner cancels the call it owns and shuts down the executor it owns. A result that arrives after that close is not drawn. Opening the app again after an explicit finish starts at Idle unless the user loads again.

## Fresh launch and process death

A normal fresh launch, including a launch after force-stop, starts at Idle. Force-stop drops the task's saved state. It is not evidence of system process-death restoration.

If the process is killed while the task remains, and the user had requested a load and had not cancelled it, the new process restores only the selected target and the fact that a load was requested. It then starts a new load. It does not show the previous catalog as if that body had just been retrieved. The new response is the one that is drawn.

These events are different: activity recreation, a configuration change, process death, bringing an existing task back, the user finishing the activity, and force-stop.

## Cancellation

Cancel, a target change during loading, and closing the owner all make the current generation obsolete. A later success or failure for that generation is not drawn.

Cancelling the owned OkHttp call does not mean the training server stopped handling the request. The server may still log the GET and may still finish the response. `Call.cancel` is a separate observation from a dropped result and from a server-side write failure.

The debug catalog client uses a 60 second read timeout and a 75 second call timeout. The SDK client defaults are unchanged. That longer debug wait exists so a held local response can still be the same load after a configuration change.

## Acceptance

- Rotation while Content keeps the same rows, the same operation id, and the same owner, and creates a new activity id, without another load start.
- Rotation during a load keeps the same operation id across the new activity.
- Background and return keep the same process and the same operation while the owner stays alive.
- Repeated rotation during one load does not start a second load.
- Changing the target during loading leaves Idle and does not later draw the old target's rows.
- Cancel returns to Idle and a late body is not drawn.
- Finishing the activity during loading closes the owner. A later launch is Idle.
- After `am kill` of a backgrounded process, restoring the task uses a new process, sees `requested=true`, and draws a freshly loaded catalog.
- Force-stop then launch shows Idle and `requested=false`.
- After an error, a new load can show Content again.
