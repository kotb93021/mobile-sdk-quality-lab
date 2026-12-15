// AGP 9.0 through 9.5 uses Kotlin Gradle Plugin 2.2.10 when no other version is declared.
// The classpath entry pins that version explicitly.
buildscript {
    dependencies {
        classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:2.2.10")
    }
}

plugins {
    id("com.android.library") version "9.5.3" apply false
    id("com.android.application") version "9.5.3" apply false
}
