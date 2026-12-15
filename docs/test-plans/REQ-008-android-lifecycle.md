# Test plan — REQ-008

JVM tests call `CatalogLoadCoordinator` and `OwnedCall` directly. They do not create an activity and they do not prove that Android kept a ViewModel across rotation. Device checks use `app/verify_lifecycle.py` on `emulator-5554`. That script is not an AndroidJUnitRunner test.

## JVM

The coordinator tests publish results in an order the test chooses. They do not sleep for a race.

| Check | Expected |
|---|---|
| Load | The published state is Loading and the generation is 1 |
| Success | The supplied stories stay in the supplied order |
| Empty success | The last state is Empty |
| Failure | The last state is Error and not Empty |
| Second load | Returns null and does not publish another Loading |
| Cancel | The last state is Idle |
| Late result after cancel | `publishResult` returns false and the state list is unchanged |
| Older success | An older Content is rejected after a newer Content |
| Older failure | An older Error is rejected after a newer Content |
| Target change | The generation increases, the state is Idle, and the old result is rejected |
| Same target | The in-flight result is still accepted |
| Close | A later result is rejected and a new load returns null |

`OwnedCall` binds one OkHttp call. Cancel before bind marks that call cancelled. Cancelling that call does not stop a second client from reading a 200 response.

## Device

| Case | What to do | What shows it passed |
|---|---|---|
| AND-015 | Load mixed content, then rotate | New activity id, same owner id, same operation, same two rows, no extra load-start log |
| AND-016 | Rotate while the hold fixture has accepted the request and has not sent the body | The hierarchy is still Loading, the operation id matches, a new activity id appears, and only one load started. After release, Content shows the held story |
| AND-017 | Home, then bring the app back during a load | Same pid, same operation, one load start |
| AND-018 | Rotate more than once during one load | More than one activity id and one load start |
| AND-019 | Change the spinner while the hold fixture is still blocking the response | Idle, call cancel with `callCanceled=true`, the result-dropped log, and no delayed row after release |
| AND-020 | Tap Cancel load while the response is held | Idle and operation none. The log shows `Call.cancel` on a bound call and a dropped result. A missing `FIXTURE_CLIENT_CLOSED` line is not server-side proof |
| AND-021 | Back while Loading | The owner-closed log while the process pid is still present, then a new launch is Idle |
| AND-022 | Home, `am kill`, change the catalog, restore the task | Old pid is gone, new pid, `requested=true`, rows match the updated catalog |
| AND-023 | Force-stop, then launch | Idle and `requested=false`. This is not the AND-022 proof |
| AND-024 | Unauthorized load, then mixed load | Error, then Content with the filtered rows |

Landscape dumps on this emulator omit catalog rows that are below the visible fold. The script scrolls before it reads those rows. A missing row in an unscrolled landscape dump is not evidence that the state was lost.

`am kill` is the process-death check. Force-stop is only the cold-start check. Don't keep activities is not used.
