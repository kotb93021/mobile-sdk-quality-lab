# Verification: REQ-001 unit tests

Date: 2 December 2026

Commands were run from the repository with the Gradle Wrapper. Counts below come from the JUnit XML report for `com.mobilesdkqualitylab.sdk.StoryExpiryTest`, not from the Gradle summary line alone. Machine host names are omitted.

## Toolchain check

`gradlew --version` reported Gradle 9.6.1 on launcher JVM 21.0.10.

Before that run, the downloaded Gradle 9.6.1 binary distribution matched SHA-256 `9c0f7faeeb306cb14e4279a3e084ca6b596894089a0638e68a07c945a32c9e14` from both `https://services.gradle.org/distributions/gradle-9.6.1-bin.zip.sha256` and `https://gradle.org/release-checksums/`. The generated wrapper JAR matched the published wrapper checksum `497c8c2a7e5031f6aa847f88104aa80a93532ec32ee17bdb8d1d2f67a194a9c7`. `gradle-wrapper.properties` pins the same distribution checksum.

## Compile and artifact

`:sdk:compileDebugKotlin`, `:sdk:compileReleaseKotlin`, and `:sdk:assemble` completed in the same Gradle invocation as the first test run. That invocation finished with exit code 0 in 1 minute 18 seconds, with 56 tasks executed.

The library artifacts were:

| Artifact | Size in bytes |
|---|---:|
| `sdk-debug.aar` | 1493 |
| `sdk-release.aar` | 1492 |

After the defect experiment, the restored source again contained `currentTime >= expiryTime`. `javap` on `StoryExpiryKt` inside `sdk-debug.aar` shows `lcmp` followed by `iflt`: the method returns false only when the current time is lower than the expiry time. That is the `>=` comparison.

Resolved test compile classpath:

- `org.jetbrains.kotlin:kotlin-stdlib:2.2.10`
- `junit:junit:4.13.2`
- `org.hamcrest:hamcrest-core:1.3` (transitive from JUnit 4.13.2)

No additional Android SDK package was installed. The build used the already installed platform 36 and build-tools 36.0.0.

## Passing baseline

Task: `:sdk:testDebugUnitTest`

Report timestamp: 2026-12-02T21:56:30.674Z

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 3 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |

TC-001, TC-002, and TC-003 each appear as a `testcase` with no failure element.

## Intentional defect

The production comparison was temporarily changed from `>=` to `>`. No test was edited. The task was forced to run again:

```text
gradlew :sdk:testDebugUnitTest --rerun-tasks
```

Gradle exit code: 1. The task output included `3 tests completed, 1 failed`.

Report timestamp: 2026-12-02T21:56:45.202Z

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 2 |
| Failed | 1 |
| Errors | 0 |
| Skipped | 0 |

TC-002 failed. TC-001 and TC-003 had no failure element.

Failure evidence from the JUnit report:

```text
testcase: TC-002 current time equal to expiry is expired
type: java.lang.AssertionError
message: REQ-001: equal times meet the >= boundary, so the story is expired
location: StoryExpiryTest.kt:20
```

This is the expected detection. With `>`, the inputs `1000` and `1000` return false, while REQ-001 requires true. The values below and above the boundary still match both operators, so TC-001 and TC-003 stay green.

## Restored implementation

The comparison was restored to `>=` and the same task was forced again. Gradle exit code: 0.

Report timestamp: 2026-12-02T21:56:55.435Z

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 3 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |

The final source line is `return currentTime >= expiryTime`.

## Independent review run

These commands were repeated during review on 3 December 2026. The earlier section remains the first execution record. This section is the evidence used for the commit decision.

Passing baseline, task `:sdk:testDebugUnitTest --rerun-tasks`, Gradle exit code 0.

Report timestamp: `2026-12-02T22:07:48.038Z`

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 3 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |

Controlled mutation: the source comparison was changed from `>=` to `>`. The tests were not edited. The same task was forced again. Gradle exit code 1. The task output included `3 tests completed, 1 failed`.

Report timestamp: `2026-12-02T22:07:58.832Z`

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 2 |
| Failed | 1 |
| Errors | 0 |
| Skipped | 0 |

TC-002 failed. TC-001 and TC-003 passed. The JUnit failure was:

```text
type: java.lang.AssertionError
message: REQ-001: equal times meet the >= boundary, so the story is expired
location: StoryExpiryTest.kt:20
```

The source was restored to `>=` in the same run, including the path where the test command returned a failure. The restored line was inspected before the next test run.

Restored test and artifact build: `:sdk:testDebugUnitTest :sdk:assemble --rerun-tasks`, Gradle exit code 0.

Report timestamp: `2026-12-02T22:08:14.246Z`

| Result | Count |
|---|---:|
| Executed | 3 |
| Passed | 3 |
| Failed | 0 |
| Errors | 0 |
| Skipped | 0 |

`bundleDebugAar` and `bundleReleaseAar` both executed. The resulting files were `sdk-debug.aar` at 1493 bytes and `sdk-release.aar` at 1492 bytes. `javap` on `StoryExpiryKt` inside the debug AAR shows class major version 65 and the instruction sequence `lcmp`, `iflt`. That sequence returns false only when the current time is lower than the expiry time, which is `>=`.

This mutation shows that TC-002 can detect one change from `>=` to `>` at expiry `1000`. It does not establish complete test effectiveness. The procedure is recorded as protocol P11.

## Bytecode target observation

The library sets Java source and target compatibility to 21, and the Kotlin class file is major version 65. The function uses no Java 21 language feature or library API. Running Gradle on JDK 21 does not require the library bytecode to be 21. The target was left unchanged during this review. A lower target would be a separate compatibility decision.

## What this verifies

- The wrapper can download and check the pinned Gradle distribution.
- The Android library module compiles for debug and release.
- The debug and release AAR files are produced from the restored source.
- REQ-001 holds for the three boundary values `999`, `1000`, and `1001`.
- TC-002 can detect a change from `>=` to `>`.

## What remains untested

- Values other than this single boundary, including negative times and the ends of the `Long` range
- A caller that mixes time units
- Behavior on an Android device or emulator
- A host application integrating the library
- Release-variant unit tests as a separate suite; the local tests ran on the debug unit-test classpath
- Continuous integration
