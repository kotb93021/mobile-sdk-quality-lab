# Case study — mapping API failure to Empty instead of Error

Date: 15 December 2026  
Classification: **Controlled frontend mutation**, not a production incident

## Problem

If the UI paints Empty whenever a catalog request fails, operators cannot tell
“no rows” from “unauthorized / server / network failure.” A weak assertion that
only checks that `#catalog-state` exists would stay green.

## Baseline

WEB-009/010/011 expect `Catalog state: Error` after unauthorized or injected
failures.

## Mutation

In `app.js` `mapFailureToState`, set Empty and reveal the empty message instead
of Error.

## Detection

Unchanged Playwright tests failed with assertion failures:

`Locator expected to have text 'Catalog state: Error' / Actual: Catalog state: Empty`

## Restoration

Exact original `app.js` bytes restored; the same tests passed again.

## Real E2E versus interception

- WEB-003 create uses a real POST and independent SQL.
- WEB-010 fulfills a fake HTTP 500 in the browser route layer — frontend only.
