# Future video player state model

Date: 8 December 2026

This is planned architecture. No player, Media3 session, or UI state exists in this repository. None of these names are production types. No test in the suite executes this model.

The current SDK loads a catalog and returns `Success` or `Failure`. It does not remember a playback mode. TC-072 checks that loader sequence. It is not this diagram.

## Planned modes

| Mode | Meaning in a future player |
|---|---|
| Idle | Nothing is selected |
| Loading | A story was selected and media is not ready |
| Ready | Media can start |
| Playing | Media is progressing |
| Paused | Media is ready and not progressing |
| Ended | Playback reached the end |
| Failed | The player reported an error |

## Planned transitions

| From | Event | To |
|---|---|---|
| Idle | Select a story | Loading |
| Loading | Media becomes ready | Ready |
| Loading | Player reports an error | Failed |
| Ready | Start | Playing |
| Playing | Pause | Paused |
| Paused | Resume | Playing |
| Playing | Reach the end | Ended |
| Ended | Replay | Loading |
| Failed | Retry | Loading |
| Playing, Paused, Ready, or Ended | Close | Idle |

A future test of this model would name the event, the previous mode, and the next mode. That test is not written now, because the behavior is not implemented. Adding the code would be a product feature, which this phase does not do.
