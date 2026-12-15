# Investigations

This directory will hold root-cause analyses for defects and unexpected build or test results.

An investigation should separate three things: the observation, the cause supported by evidence, and the correction. Label guesses as hypotheses until a check confirms or rejects them.

`INV-001-silent-source-failure.md` is a simulated investigation of a local mutation. `INV-002-invalid-api-data.md` is a simulated investigation of a missing JSON field. Neither is a production incident.

`INV-003-invalid-json-integer-literals.md` is an actual defect found in this training project on 5 December 2026. The parser accepted `+2000` and `02000`. It is not a simulation, and it is not a production incident. A 9 December section adds the causal chain without new historical timestamps.

`INV-004-http-failure-phase-analysis.md` records timeout and HTTP 504 observations. Its mutation is simulated. It is not a production incident.

`INV-005-http-connection-reuse.md` records the training API's HTTP 501 from an unread POST body, and the later stalled-body check. It is not a production incident.
