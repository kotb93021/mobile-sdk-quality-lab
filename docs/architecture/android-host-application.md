# Android host application

`:sdk` is a library module. Gradle packages it as an AAR when `assembleDebug` runs. An AAR holds the library bytecode, its manifest, and resources. It is not an installable app.

`:app` is an application module. Gradle packages it as an APK. The debug APK is what `adb install` puts on a device. An AAB would be a Play App Bundle. This project does not build an AAB.

The app depends on the library with `implementation(project(":sdk"))`. That is a project-module dependency. The running app is not consuming a separately published AAR file. `debugRuntimeClasspath` resolves `project :sdk`, and through it OkHttp 5.4.0 and kotlinx-serialization-json 1.9.0.

## From source to a running process

Kotlin source in `:sdk` and `:app` is compiled to JVM bytecode. The app build then converts that bytecode to DEX. ART on the device runs the DEX. The debug APK contains `classes.dex` through `classes5.dex`.

`AndroidManifest.xml` in `:app` names the package and the launcher activity. The activity is `MainActivity`. Android starts it with an `Intent` whose action is `MAIN` and whose category is `LAUNCHER`. `adb shell am start` sends that kind of intent from the host computer.

`compileSdk` 36 is the API surface used at build time. `targetSdk` 36 is the behavior level the app says it was checked against. `minSdk` 24 is the oldest Android version the manifest allows. Those three numbers are not the same fact. The emulator that ran this build reported API 37.

ADB is the host-side bridge. Logcat is the device log. The activity writes only to the tag `SDKQualityLab`: creation, smoke start, each case, and the aggregate. It does not log a credential, a machine path, or a stack trace.

## What was built

The debug APK application id is `com.mobilesdkqualitylab.demo`, versionName `0.1.0`, versionCode 1. `aapt dump badging` reported `sdkVersion:'24'` and `targetSdkVersion:'36'`. The manifest does not request `INTERNET` and does not permit cleartext HTTP.

The screen is a `ScrollView` of platform widgets. System-bar padding is applied so the text does not sit under the status or navigation bars. The button text is not forced to capitals.

This host does not restore state, play media, or open a socket.
