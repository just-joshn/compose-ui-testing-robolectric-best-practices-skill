# Configuration

## Table of Contents

1. [Quick Reference](#quick-reference)
2. [Compose dependencies for host tests](#compose-dependencies-for-host-tests)
3. [Android SDK and Java Compatibility](#android-sdk-and-java-compatibility)
4. [Patterns](#patterns)
5. [Experimental AGP Unit Test Suites](#experimental-agp-unit-test-suites)
6. [Deprecations](#deprecations)
7. [Troubleshooting](#troubleshooting)
8. [Related References](#related-references)
9. [Sources](#sources)

## Quick Reference

### Robolectric Test Dependencies

Espresso or Compose UI tests live in the `test` sourceset because they will be run with Robolectric. If instrumented (emulator or device) tests are requested, put them in the `androidTest` sourceset.

Start by adding the following to your module's `build.gradle`/`build.gradle.kts` file:

```kotlin
android {
  testOptions {
    unitTests {
      isIncludeAndroidResources = true
    }
  }
}

dependencies {
  testImplementation("junit:junit:4.13.2")
  testImplementation("org.robolectric:robolectric:4.18")
}
```

Then, mark your test to run with `RobolectricTestRunner`:

```kotlin
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
class SandwichTest
```

### Variant Dependencies

If you instead want to declare a dependency for only a specific build variant source set or for a testing source set, you must capitalize the configuration name and prefix it with the name of the build variant or testing source set.

`testImplementation` adds dependencies for local tests and `androidTestImplementation` adds dependencies for Instrumented tests.

### Instrumented Compose UI Test Dependencies

First, add the following dependencies to the `build.gradle` file of the module containing your UI tests:

```groovy
// Test rules and transitive dependencies:
androidTestImplementation("androidx.compose.ui:ui-test-junit4:$compose_version")
// Needed for createComposeRule(), but not for createAndroidComposeRule<YourActivity>():
debugImplementation("androidx.compose.ui:ui-test-manifest:$compose_version")
```

## Compose dependencies for host tests

Sources: [Compose testing setup](https://developer.android.com/develop/ui/compose/testing), [Robolectric setup](https://developer.android.com/training/testing/local-tests/robolectric)

For Compose tests in `src/test`, add the Compose test rules to `testImplementation` alongside the JUnit and Robolectric dependencies above. Set `compose_version` to the matching Compose UI version, or omit the versions when the Compose BOM supplies them to the relevant configurations.

```kotlin
dependencies {
    testImplementation("androidx.compose.ui:ui-test-junit4:$compose_version")
    debugImplementation("androidx.compose.ui:ui-test-manifest:$compose_version")
}
```

The manifest supplies the empty activity for `createComposeRule()`. With `createAndroidComposeRule<YourActivity>()`, make sure the selected activity is declared in the tested variant's manifest.

## Android SDK and Java Compatibility

### Compose UI 1.13.0-alpha03 Release Notes

`compileSdk` for Compose libraries updated to 37.1. This will require transitively updating `compileSdk` for all apps and libraries using Compose.

### Robolectric SDK and Java versions

This table shows the minimum Java version required to run Robolectric tests against a specific version of Android.

| Android version | API level | Java version |
| --- | --- | --- |
| Android 17 | 37 | 21 |
| Android 16 | 36 | 21 |
| Android 15 | 35 | 17 |
| Android 14 | 34 | 17 |
| Android 13 | 33 | 9 |
| Android 12.1 | 32 | 9 |
| Android 12 | 31 | 9 |
| Android 11 | 30 | 9 |
| Android 10 | 29 | 9 |
| Android 9 | 28 | 8 |
| Android 8.1 | 27 | 8 |
| Android 8.0 | 26 | 8 |
| Android 7.1 | 25 | 8 |
| Android 7.0 | 24 | 8 |
| Android 6.0 | 23 | 8 |

## Patterns

### Compose Test Environment

The `ComposeUiTestConfig` class is included, starting in version 1.13, in the `junit4` and `ui-test` parts of the `androidx.compose.ui` AndroidX artifact (`androidx.compose.ui:ui-test-junit4:1.13.0-alpha01+` and `androidx.compose.ui:ui-test:1.13.0-alpha01+`).

Compose test v2 APIs use `ComposeUiTestConfig` to customize the test environment. APIs that create setup functions for tests, such as `createComposeRule`, `runComposeUiTest`, and other related APIs, accept `ComposeUiTestConfig`. This configuration object consolidates environmental related APIs like `effectContext`, `runTestContext`, and `testTimeout` into a single object.

```kotlin
val testConfig = ComposeUiTestConfig(
    effectContext = EmptyCoroutineContext,
    runTestContext = EmptyCoroutineContext,
    testTimeout = 30.seconds
)

@get:Rule
val rule = createComposeRule(config = testConfig)
```

```kotlin
runComposeUiTest(config = testConfig) {}
```

### Input Mode

Note that a default `ComposeUiTestConfig` sets the initial input mode to `InputMode.Touch` at the start of each test. This might cause existing tests expecting keyboard mode (`InputMode.Keyboard`) to fail.

Tests can fail during migration if they rely on non-touch input modes configured through instrumentation APIs before the test starts.

To resolve this, specify the required input mode in `ComposeUiTestConfig`:

```kotlin
class FocusTest {
    @get:Rule
    val rule = createComposeRule(
        config = ComposeUiTestConfig(inputMode = InputMode.Keyboard)
    )

    @Test
    fun testFocus() {}
}
```

To configure the input mode for individual test cases instead of the entire test class, pass `ComposeUiTestConfig` to `runComposeUiTest`:

```kotlin
class FocusTest {
    @Test
    fun testTouchMode() = runComposeUiTest {
        // Runs with the default InputMode.Touch
    }

    @Test
    fun testKeyboardMode() = runComposeUiTest(
        ComposeUiTestConfig(inputMode = InputMode.Keyboard)
    ) {
        // Runs with InputMode.Keyboard
    }
}
```

### Java 17 and Higher

When running tests on Java 17 or higher, the JVM requires `--add-opens` flags so that Robolectric can access internal OpenJDK classes and APIs (java.lang, java.io, jdk.internal.access, etc.). Add the following `jvmArgs` to your unit test configuration in `build.gradle` / `build.gradle.kts`:

```kotlin
android {
  testOptions {
    unitTests.all {
      it.jvmArgs(
        "--add-opens=java.base/java.lang=ALL-UNNAMED",
        "--add-opens=java.base/java.util=ALL-UNNAMED",
        "--add-opens=java.base/java.io=ALL-UNNAMED",
        "--add-opens=java.base/java.net=ALL-UNNAMED",
        "--add-opens=java.base/java.security=ALL-UNNAMED",
        "--add-opens=java.base/java.text=ALL-UNNAMED",
        "--add-opens=java.base/jdk.internal.access=ALL-UNNAMED",
        "--add-opens=java.desktop/java.awt.font=ALL-UNNAMED",
        "--add-opens=jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED",
      )
    }
  }
}
```

### Config Annotation

Several aspects of Robolectric's behavior can be configured at runtime, using either `@Config` annotations for class- or method-level configuration, or `robolectric.properties` files for package-level configuration.

To configure Robolectric for a single test class or method, use the `@Config` annotation on the desired class or method. Annotations applied on methods take precedence over the ones at the class level.

Base classes are also searched for annotations. So if you find yourself specifying the same values on a large number of tests, you can create a base class and move your `@Config` annotation to that class.

```java
@Config(
  sdk = Build.VERSION_CODES.TIRAMISU,
  shadows = {ShadowFoo.class, ShadowBar.class}
)
public class SandwichTest {
}
```

### Properties File

To configure all Robolectric tests within a package or group of packages, create a file named `robolectric.properties` in the appropriate package. Generally, this file would be placed within the appropriate package directory under `src/test/resources` in your project tree. Robolectric will search for properties files up the hierarchy of packages (including the unnamed default package at the top level), with values in deeper packages overriding values in more shallow packages. When test classes or methods have `@Config` annotations, those override any config from properties files.

If you wish to change the default for any configurable value for all your tests, you can provide a `GlobalConfigProvider` service implementation.

### SDK Level

By default, Robolectric will run your code against the `targetSdk` specified in your module's `build.gradle`/`build.gradle.kts` or `AndroidManifest.xml` file.

Note that `sdk` and `minSdk`/`maxSdk` may not be specified in the same `@Config` annotation or file; however, `minSdk` and `maxSdk` may be specified together. If any of them is present, they override any SDK specification from a less-specific configuration location.

### Application Class

Robolectric will attempt to create an instance of your `Application` class as specified in the AndroidManifest. If you want to provide a custom implementation, you can specify it by setting:

```kotlin
@Config(application = CustomApplication::class)
class SandwichTest {
  @Test
  @Config(application = CustomApplicationOverride::class)
  fun getSandwich_shouldReturnHamSandwich() {
  }
}
```

### Qualifiers

You can explicitly configure the set of resource qualifiers in effect for a test:

```kotlin
class SandwichTest {
  @Test
  @Config(qualifiers = "fr-xlarge")
  fun getSandwichName() {
    assertThat(sandwich.name).isEqualTo("Grande Croque Monégasque")
  }
}
```

### Config Elements

Configuration settings that can be used on a per-class or per-test basis.

#### `sdk`

The Android SDK level to emulate. This value will also be set as `Build.VERSION.SDK_INT`.

#### `minSdk`

The minimum Android SDK level to emulate when running tests on multiple API versions.

#### `maxSdk`

The maximum Android SDK level to emulate when running tests on multiple API versions.

#### `qualifiers`

Qualifiers specifying device configuration for this test, such as "fr-normal-port-hdpi".

If the string is prefixed with '+', the qualifiers that follow are overlaid on any more broadly-scoped qualifiers.

#### `application`

The Application class to use in the test, this takes precedence over any application specified in the AndroidManifest.xml.

#### `fontScale`

The default font scale. In U+, users will have a slider to determine font scale. In all previous APIs, font scales are either small (0.85f), normal (1.0f), large (1.15f) or huge (1.3f)

#### `shadows`

A list of shadow classes to enable, in addition to those that are already present.

#### `instrumentedPackages`

A list of instrumented packages, in addition to those that are already instrumented.

### System Properties

Some additional options can be configured globally by setting these system properties:

| Property name | Description | Default value |
| --- | --- | --- |
| robolectric.enabledSdks | Comma-separated list of SDK levels or names (e.g. 33, 34 or TIRAMISU, UPSIDE_DOWN_CAKE) which are enabled for this process. Only tests targeting a listed SDKs will be run. | All SDKs |
| robolectric.offline | Set to true to disable runtime fetching of jars. | false |
| robolectric.dependency.dir | Specifies a folder containing runtime dependencies. | null |
| robolectric.dependency.repo.id | Set the ID of the Maven repository to use for the runtime dependencies. | mavenCentral |
| robolectric.logging.enabled | Set to true to enable debug logging. | false |

When using Gradle, you can configure the System Properties for unit tests with the `android.testOptions.unitTests.all` block (see here). For example, to override the Maven repository URL and ID to download the runtime dependencies from a repository other than Maven Central:

```kotlin
android {
  testOptions {
    unitTests.all {
      it.systemProperty("robolectric.dependency.repo.url", "https://local-mirror/repo")
      it.systemProperty("robolectric.dependency.repo.id", "local")

      // Username and password only needed when the local repository needs account information.
      it.systemProperty("robolectric.dependency.repo.username", "username")
      it.systemProperty("robolectric.dependency.repo.password", "password")

      // Since Robolectric 4.9.1, these are available
      it.systemProperty("robolectric.dependency.proxy.host", project.findProperty("systemProp.https.proxyHost") ?: System.getenv("ROBOLECTRIC_PROXY_HOST"))
      it.systemProperty("robolectric.dependency.proxy.port", project.findProperty("systemProp.https.proxyPort") ?: System.getenv("ROBOLECTRIC_PROXY_PORT"))
    }
  }
}
```

## Experimental AGP Unit Test Suites

Unit test suites are in active development, and their APIs and DSL syntax might change between releases.

In your project's `gradle.properties` file, enable test suite support:

```properties
android.experimental.testSuiteSupport=true
```

To use unit test suites, make sure that your project meets the following requirements:

- Android Studio Rabbit 3 Canary 3 or higher

- AGP 9.6.0-alpha03 or higher

- Gradle 9.7.1 or higher and JDK 17 or higher

- A `com.android.application` or `com.android.library` module

Unit test suites run local JVM tests in isolated `hostJar` source sets outside your module's default `src/test/` directory.

In your module's `build.gradle.kts` file, create a suite inside the `testOptions.customSuites` block with the `hostJar` and `useJunitEngine` blocks:

```kotlin
android {
    testOptions {
        customSuites {
            create("unitSuite") {
                // Exact variant names to test, such as "debug" or "demoDebug".
                targetVariants += listOf("debug")

                hostJar {
                    dependencies {
                        // JUnit 5 API for @org.junit.jupiter.api.Test.
                        implementation(
                            "org.junit.jupiter:junit-jupiter-api:5.10.2"
                        )
                        // Optional: JUnit 4 API for @org.junit.Test.
                        implementation("junit:junit:4.13.2")
                    }
                }

                useJunitEngine {
                    // Add "junit-jupiter" (JUnit 5), "junit-vintage" (JUnit 4),
                    // or both.
                    includeEngines += listOf("junit-jupiter", "junit-vintage")
                    enginesDependencies.add(
                        "org.junit.jupiter:junit-jupiter-engine:5.10.2"
                    )
                    enginesDependencies.add(
                        "org.junit.vintage:junit-vintage-engine:5.10.2"
                    )
                    enginesDependencies.add(
                        "org.junit.platform:junit-platform-launcher:1.10.2"
                    )
                }

                targets {
                    create("default")
                }
            }
        }
    }
}
```

Your suite accesses the target variant's classes and dependencies automatically without inheriting dependencies from the `testImplementation` configuration.

To access merged Android resources, assets, manifests, and `R` classes, such as for Robolectric tests, set the `enableAndroidResources` property of the `TestSuiteHostJarSpec` interface to `true`:

```kotlin
android {
    testOptions {
        customSuites {
            create("roboSuite") {
                targetVariants += listOf("debug")

                hostJar {
                    enableAndroidResources = true
                    dependencies {
                        implementation("junit:junit:4.13.2")
                        implementation("org.robolectric:robolectric:4.14.1")
                        implementation("androidx.test:core-ktx:1.6.1")
                    }
                }

                useJunitEngine {
                    includeEngines += listOf("junit-vintage")
                    enginesDependencies.add(
                        "org.junit.vintage:junit-vintage-engine:5.10.2"
                    )
                    enginesDependencies.add(
                        "org.junit.platform:junit-platform-launcher:1.10.2"
                    )
                }

                targets {
                    create("default")
                }
            }
        }
    }
}
```

## Deprecations

- Within the overloads for creating setup functions in tests, several overloads that accept individual configuration parameters -- such as `effectContext`, `runTestContext`, or `testTimeout` -- are deprecated.

## Troubleshooting

### Resource Loading

If you are not sure if resources are being loaded for a particular library, enable debug logging by setting the system property `robolectric.logging.enabled = true` and run your tests.

## Related References

- [Test Suite Structure](test-suite-structure.md)
- [Runtime Modes](runtime-modes.md)
- [Device Configuration](../advanced/device-configuration.md)
- [CI/CD Integration](../infrastructure-ci-cd/ci-cd.md)

## Sources

- https://developer.android.com/build/dependencies#configure-dependencies-for-a-specific-build-variant
- https://developer.android.com/agents/skills/testing/testing-setup/skill
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/develop/ui/compose/testing/migrate-v2
- https://developer.android.com/training/testing/local-tests
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/studio/preview/unit-test-suites#include-android-resources-and-robolectric
- https://developer.android.com/jetpack/androidx/releases/compose-ui
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/v2/package-summary
- https://robolectric.org/getting-started/
- https://robolectric.org/configuring/
- https://robolectric.org/compatibility_table/
- https://robolectric.org/javadoc/4.18/org/robolectric/annotation/Config.html
- https://github.com/robolectric/robolectric/releases
- https://robolectric.org/getting-started
