# Publication preflight

Date: 9 December 2026

This is a read-only audit of the local repository. It does not publish the repository. The public publishing gate remains not passed. A pattern scan does not prove that every secret is absent.

Personal author details and machine paths are omitted from this note.

## Repository shape

Git 2.54.0.windows.1. The only branch is `main`. There is no configured remote. The accepted Day 012 commit is the baseline recorded in `docs/verification/day-013-git-workflow.md`. The object database was about 463 KiB and contained no pack files at the time of the audit. One author name and one email address appear on the existing commits. Both are omitted here. The history was not rewritten.

Tracked history contains one binary that is meant to be there: `gradle/wrapper/gradle-wrapper.jar`. No historical filename matched a keystore, an `.env` file, a private key, or a SQLite database. Generated AAR files live under `sdk/build/`, which is ignored.

## Secret scan

Tracked text was searched for private-key blocks, an AWS access-key prefix, and common GitHub and Slack token prefixes. No matches were found. The training API strings `training-reader-token` and `training-editor-token` are present on purpose. The API contract calls them fictional classroom fixtures. They are not classified as leaked credentials.

This search does not read untracked ignored files as a complete inventory, and it does not prove the absence of a secret that uses an unfamiliar shape.

## Ignore rules and line endings

`.gitignore` excludes build output, `local.properties`, keystores, `.env` files, the Postman CLI under `api-quality-lab/.tools/`, collection reports, and SQLite files.

`core.autocrlf` is true in the environment used for this audit. Git configuration was not modified. The index stores LF for `README.md`, `api-quality-lab/server.py`, and `api-quality-lab/run-collection.ps1`. The working copies of those files were CRLF. `gradlew` is LF in the index and in the working copy.

`.gitattributes` was added so that `gradlew` and `*.sh` stay LF, Windows `*.ps1`, `*.bat`, and `*.cmd` check out with CRLF, and `*.jar`, `*.png`, `*.webp`, and `*.aar` stay binary. The existing blobs were not renormalized. A later `git add --renormalize` would be a separate change and was not run.

## Dependencies and licenses

The build files pin Android Gradle Plugin 9.5.3, Kotlin Gradle Plugin 2.2.10, Gradle 9.6.1, OkHttp 5.4.0, kotlinx-serialization-json 1.9.0, JUnit 4.13.2, and MockWebServer 5.4.0. OkHttp, Okio, kotlinx-serialization, and MockWebServer are published under the Apache License 2.0. JUnit 4 is published under the Eclipse Public License 1.0. This audit did not extract the license files from the downloaded jars, and it is not a legal opinion.

The Android SDK catalog still has one unaccepted license for an unused emulator image. It was not accepted.

## History and the publishing gate

The author identity is still in the commit objects. Removing it would require rewriting history and would need the learner's approval. That rewrite was not done. Options that remain available later are: keep the repository private, or rewrite and force-push only after an explicit decision and a backup. RISK-012 stays open. RISK-013 stays monitored because no Linux checkout was run.

The publishing gate in `docs/quality/quality-gates.md` is not passed.

## Read-only update, 14 December 2026

This pass did not publish, did not add a remote, and did not rewrite history. `HEAD` at the start of the pass was `89cf533b6e487c45aa17b15dde9d8f86b94b3034`. `git log` shows one author identity. The name and email are omitted here. Removing them would require a history rewrite, which was not done.

A search of tracked text for private-key blocks, an AWS access-key prefix, and common GitHub and Slack token prefixes found no matches. `training-reader-token` and `training-editor-token` are still the fictional classroom fixtures. They are not real credentials. The search does not prove that every possible secret shape is absent.

`local.properties` stays ignored. Generated APKs, connected-test XML, and `app/build/` stay ignored. `/reports/` was added so a local copy of a connected-test XML is not offered as a commit. The synthetic videos `story-motion.mp4` and `story-hold.mp4` are already tracked lab fixtures. No customer media was added.

New test dependencies are AndroidX Test runner 1.7.0, core 1.7.0, ext junit 1.3.0, and Espresso 3.7.0, all `androidTestImplementation`. AndroidX Test is published under the Apache License 2.0. This note did not extract the license files from the downloaded jars and it is not a legal opinion. Production pins were not changed.

The publication gate remains not passed. The Android release gate remains not passed. ADR-006 remains open.

## Read-only update, Day 021, 14 December 2026

`HEAD` before the Day 021 commit was `cf7b156e10905f3c9fcc800bbd0454c5a91c2fea`. Day 021 was committed locally as `0c24ec35dc24608face8aa3ee0d89dc80b1f9156`. `git remote -v` is still empty on this clone. `main` has no upstream. Curriculum reviewer external observation on 14 December 2026 (not a fresh remote check from this machine): public `kotb93021/mobile-sdk-quality-lab`, observed remote main `31528e07fb28a12d8ffcc9b9e5ad64a5accd53e7` with only `README.md`. Local commits are not assumed present on GitHub. RISK-020 stays open. Day 022 Stage B remains uncommitted and was not pushed. No remote was configured, contacted, or pushed from this pass.

UI Automator `2.4.1` was added as `androidTestImplementation` only. Flutter host build products and `android/local.properties` are ignored. The local Maven training artifact under `integration-labs/local-maven/` is a classroom publish path, not Maven Central. RISK-020 records the unverified public revision. The publication gate remains not passed. The Android release gate remains not passed. ADR-006 remains open.
