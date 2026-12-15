# Test plans

This directory will hold risk-based test plans before the matching tests are written.

A plan should state the risk, the condition under test, the expected observation, and the level of the check (JVM contract, HTTP boundary, device, or pipeline). A plan is not a test result. Results belong with the test run that produced them.

`sdk-outcome-decision-table.md` maps HTTP exchange, status, schema, and filtered content to `Success`, empty `Success`, or `Failure`. The HTTP 503 follow-up is not a row that the suite accepts as a requirement.

`advanced-test-design.md` chooses techniques for the existing SDK. `future-video-player-state-model.md` is a planned model. It is not implemented behavior.
