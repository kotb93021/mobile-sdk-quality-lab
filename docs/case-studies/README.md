# Case-study index

Date: 16 December 2026  
Rule: controlled mutations are never claimed as original product defects.

| Study | Status | Requirement / theme | Sources / tests | Verification |
| --- | --- | --- | --- | --- |
| Invalid JSON integer acceptance | **complete** | REQ-005 / INV-003 | `parseStoryCatalog`; TC-046/047 | Day 005–008 verification; defect register |
| HTTP request-body and deadline investigation | **complete** | REQ-005 / INV-005 | CatalogServer body-read deadline; DEF-003 | Day 010–012 verification |
| DEF-004 stale test evidence | **complete** | Evidence currency | Reporter / gate rejection of stale or mismatched reports | Reporter tests; Day 014+ |
| Android lifecycle and stale-response protection | **complete** | REQ-011 | Instrumentation / lifecycle tests | Day 015–020 verification |
| Media playback and network resilience | **complete** | REQ-009 / REQ-010 | `sdk-media` JVM tests | Day 016–020 verification |
| Flutter native SDK interoperability | **complete** | REQ-012 | FLT-001..006; MethodChannel | Day 021 verification |
| MOB-005 double-Back automation investigation | **complete** | REQ-011 / RISK-021 | UI Automator MOB-005 harness | Day 021 acceptance notes |
| HTTP success without database persistence | **complete** | REQ-014 | [http-success-without-persistence.md](http-success-without-persistence.md) | Day 023 |
| Empty versus Error UI mutation | **complete** | REQ-015 / RISK-023 | [empty-instead-of-error-ui.md](empty-instead-of-error-ui.md) | Day 024 |
| Unsafe story identifier rendering → `textContent` | **complete** | REQ-015 | `api-quality-lab/web/catalog-admin/`; XSS e2e | Day 024 / Stage A Day 025 |
| Local CI failure propagation | **complete** | REQ-016 | [ci-failure-propagation.md](ci-failure-propagation.md); Day 026 + final-accept mutation | Day 025–026; final acceptance |
| MOB-004 HOME delivery harness | **complete** | REQ-012 / RISK-021 | `DeviceNavigator.pressHome` shell keyevent 3 | Final acceptance device logs (fail then pass) |
| Native SDK Flutter interoperability (narrative) | **complete** | REQ-012 | [native-sdk-flutter-interoperability.md](native-sdk-flutter-interoperability.md) | Day 021 |
| Playback quality engineering | **complete** | REQ-009/010 | [playback-quality-engineering.md](playback-quality-engineering.md) | media suite |
| Android test reliability | **complete** | REQ-011 | [android-test-reliability.md](android-test-reliability.md) | device notes |
| WEB-009 hosted catalog race | **complete** | REQ-015 / RISK-016 theme (web) | [web009-hosted-catalog-race.md](web009-hosted-catalog-race.md); WEB-009; WEB-016 | Hosted run 49662620543; generation guard |

Incomplete placeholders: none required for the listed inventory. Studies without a dedicated markdown file remain documented via verification + investigation records linked above.
