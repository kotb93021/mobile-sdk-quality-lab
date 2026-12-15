# WEB-009 hosted catalog race (investigation and correction)

Date: 16 December 2026  
Classification: **Hosted Chromium e2e flake**, then dashboard stale-load guard  
Public repository: `kotb93021/mobile-sdk-quality-lab`

## Observed failure (hosted)

After publication, the `quality` workflow’s Chromium job failed when
`test_web009_unauthorized_requests` asserted `Catalog state: Error` after selecting
training role `none`, but the UI still showed `Content` on slower Linux runners.

Failed hosted runs retained in Actions history (do not delete):

- https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49629571147
- https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49630247087
- https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49631025640

(Playwright browser-path and `gradlew` execute-bit issues were separate early
hosted failures; those fixes are outside this WEB-009 narrative.)

## Root cause (confirmed by reproduction pattern)

Selecting role `none` starts a new `loadCatalog()` GET that returns HTTP 401 and
should map to **Error**. An in-flight earlier GET (from the previous editor-role
load or reload) could still complete afterward with HTTP 200 and re-render
**Content**, winning the race on hosted Ubuntu timing.

## Corrections applied (public commits)

1. **Harness**: wait for the role-change GET to complete with status 401 before
   asserting Error (`test_web009_unauthorized_requests` +
   `page.expect_response`). Commit tip ancestor: `a123191…`.
2. **Product/training UI**: ignore stale `loadCatalog` completions when a newer
   generation has started (`catalogLoadGeneration` in
   `api-quality-lab/web/catalog-admin/app.js`). Commit: `0f44f89…`.

## Verification (actual evidence)

- Local/public-tree Chromium suite after the generation guard: WEB-009 green in
  the successful hosted run below.
- Hosted success on tip `0f44f89b08f47fc05d9f3b1c5976293c81898da7`:
  [actions run 49662620543](https://github.com/kotb93021/mobile-sdk-quality-lab/actions/runs/49662620543)
  — Chromium job reported **16 passed, 0 failed** (WEB-001..015 plus rendering-safety e2e).
- Closeout deterministic regression: `test_web016_stale_catalog_response_ignored`
  holds an older GET, completes a newer 401 → Error, then releases the older 200
  and asserts Error remains (no `stale-late` row). Local closeout run: catalog
  dashboard file **16 passed** including WEB-016 (expected hosted Chromium count
  becomes 17 after this closeout lands).

## Limits

- Guard covers the catalog admin training dashboard load path only.
- Does not claim multi-browser coverage beyond Chromium in `quality.yml`.
- Android device / Flutter / claim-evaluator scopes remain outside hosted CI.
