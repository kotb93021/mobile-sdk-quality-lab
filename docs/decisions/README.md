# Decisions

Architecture decision records for choices that constrain later work.

Use a new ADR when a direction is accepted, reversed, or replaced. Record the context, the decision, the alternatives, and the consequences. An accepted ADR authorizes a direction. It does not mean the related code has been written.

ADR-006 is open. It lists three alternatives for HTTP request cardinality and does not select one.

ADR-008 accepts a debug native host activity. It does not accept an Android release.

ADR-009 accepts debug-only cleartext to the emulator loopback alias and a background catalog load. It does not close ADR-006 and it does not accept an Android release.

ADR-010 accepts a debug ViewModel as the catalog owner, with a generation for each load and saved state limited to the target and a requested flag. It does not close ADR-006 and it does not accept an Android release.

ADR-011 accepts Media3 1.11.1 in a separate debug playback module. The catalog SDK does not depend on it. Playback is foreground-only. It does not close ADR-006 and it does not accept an Android release.

ADR-012 accepts local session metrics and two retries for an unavailable media load. HTTP 404 is not retried. It does not close ADR-006 and it does not accept an Android release.

ADR-013 accepts Espresso for the catalog screen and a main-thread click for playback, because a prepared video keeps the main looper from becoming idle. It does not close ADR-006 and it does not accept an Android release.

ADR-014 accepts an isolated Flutter host that consumes a local Maven publish of `:sdk`. It does not close ADR-006 and it does not accept an Android release.
