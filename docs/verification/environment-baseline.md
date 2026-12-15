# Environment baseline

Date: 2 December 2026

This note records tools that were actually executed. It does not record an Android or Gradle build of this repository. The repository had no build scripts at the time.

Personal paths, host names, and account identifiers are omitted on purpose.

## Preflight immediately before repository initialization

The working directory was empty. The process environment already matched the saved user environment, so no environment settings were changed.

| Check | Result |
|---|---|
| `git --version` | `git version 2.54.0.windows.1` |
| `java -version` | OpenJDK 21.0.10, JetBrains Runtime bundled with Android Studio |
| `javac -version` | `javac 21.0.10` |
| `adb devices` | One emulator attached in state `device` |

## Established earlier the same day

These results come from the environment setup session. They were not all repeated in the preflight above.

| Check | Result |
|---|---|
| Flutter | 3.44.8, stable channel |
| Dart | 3.12.2 |
| Android SDK | Platform `android-36.1`, build-tools `36.0.0` |
| Emulator package | 36.6.11.0 |
| ADB package | 1.0.41, version 37.0.0 |
| Operating system | Windows 11, 26H2 |
| Emulator image | Android 17, API 37, `x86_64`, Play Store, 16 KB page size |
| Boot evidence | `sys.boot_completed=1` before the setup session ended |
| Flutter devices | The booted emulator was listed, along with Windows, Chrome, and Edge |

`flutter doctor -v` reported two issues: unaccepted Android SDK licenses, and Visual Studio not installed.

## Explicitly not verified

- A Gradle Wrapper execution in this repository.
- Compilation of Kotlin or Android code.
- Any unit, instrumented, or end-to-end test.
- A GitHub Actions workflow.
- Installation of an application onto the emulator.

## Remaining warnings

- One of eight Android SDK catalog licenses is unaccepted: the microXR emulator system image license. It was left unaccepted. The phone image used during setup does not depend on it. Tooling that checks the whole catalog still reports the Android licenses as incomplete.
- Visual Studio is not installed. That affects Windows desktop builds and is outside this project's current scope.
- During emulator startup, available host memory was slightly below the image's suggested 16 GB minimum. The emulator process still started and reported boot completion. Guest RAM was raised to 4096 MB by the emulator.

## How to read this baseline

Use it to decide whether a future failure is new. If a later build fails, compare the toolchain versions here before treating the failure as a product defect.
