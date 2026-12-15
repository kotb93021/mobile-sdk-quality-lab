plugins {
    id("com.android.library")
    id("maven-publish")
}

android {
    namespace = "com.mobilesdkqualitylab.sdk"
    compileSdk = 36
    buildToolsVersion = "36.0.0"

    defaultConfig {
        minSdk = 24
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }

    publishing {
        singleVariant("release") {
            withSourcesJar()
        }
    }
}

dependencies {
    implementation("com.squareup.okhttp3:okhttp:5.4.0")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.9.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("com.squareup.okhttp3:mockwebserver3:5.4.0")
}

afterEvaluate {
    publishing {
        publications {
            create<MavenPublication>("sdkRelease") {
                groupId = "com.mobilesdkqualitylab"
                artifactId = "sdk"
                version = "0.1.0-local"
                from(components["release"])
                pom {
                    name.set("Mobile SDK Quality Lab catalog SDK")
                    description.set("Local training artifact for Flutter host consumption. Not published externally.")
                }
            }
        }
        repositories {
            maven {
                name = "LocalTraining"
                url = uri(rootProject.layout.projectDirectory.dir("integration-labs/local-maven"))
            }
        }
    }
}
