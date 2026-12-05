# Running and Reporting Tests

## Table of Contents

1. [Run local tests](#run-local-tests)
2. [Run experimental AGP unit test suites](#run-experimental-agp-unit-test-suites)
3. [Select tests](#select-tests)
4. [Group and skip tests](#group-and-skip-tests)
5. [Force tests to run](#force-tests-to-run)
6. [Rerun with older Gradle](#rerun-with-older-gradle)
7. [Test reports](#test-reports)
8. [Parallel execution](#parallel-execution)
9. [Code coverage](#code-coverage)
10. [Related References](#related-references)
11. [Sources](#sources)

## Run local tests

The `test` and `connectedAndroidTest` tasks run tests on each module in your project. You can run tests on a specific module by prefixing the `test` or `connectedAndroidTest` task with the module name and a colon (:).

| Unit test type | Command to run | Test result location |
| --- | --- | --- |
| Local unit test | Run the test task: ./gradlew test | HTML test result files: path_to_your_project/module_name/build/reports/tests/ directory. XML test result files: path_to_your_project/module_name/build/test-results/ directory. |

The `test` and `connectedAndroidTest` tasks run tests on each build variant in your project.

For local unit tests:

```bash
./gradlew testVariantNameUnitTest
```

## Run experimental AGP unit test suites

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

Put your unit tests in the `{module}/src/{suiteName}/kotlin/` or `java/` directory and Java test resources in the `{module}/src/{suiteName}/resources/` directory. For example, create the `app/src/unitSuite/kotlin/com/example/myapp/CalculatorSuiteTest.kt` file:

```kotlin
package com.example.myapp

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class CalculatorSuiteTest {
    @Test
    fun addition_isCorrect() {
        assertEquals(4, 2 + 2)
    }
}
```

Run your suite from the command line with the generated `test{Variant}{SuiteName}{Target}TestSuite` task:

```bash
./gradlew :app:testDebugUnitSuiteDefaultTestSuite
```

To run a single test class or method, pass Gradle's `--tests` option:

```bash
./gradlew :app:testDebugUnitSuiteDefaultTestSuite \
    --tests "com.example.myapp.CalculatorSuiteTest.addition_isCorrect"
```

## Select tests

When running local unit tests, Gradle lets you target specific tests using the `--tests` flag.

```bash
./gradlew testVariantNameUnitTest --tests '*.sampleTestMethod'
```

When you use `--tests`, be aware that the inclusions declared in the build script are still honored. It is also possible to supply multiple `--tests` options, all of whose patterns will take effect.

## Group and skip tests

Sources: [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html), [JUnit `@Ignore`](https://junit.org/junit4/javadoc/latest/org/junit/Ignore.html)

Use [the Android variant category filter](../core/test-tags.md#selection-in-gradle) to include or exclude JUnit 4 categories. Apply `@Ignore` to skip one test method or every test in a class.

## Force tests to run

Sources: [Gradle 7.6 release notes](https://docs.gradle.org/7.6/release-notes.html#individual-rerun)

On Gradle 7.6 or newer, add `--rerun` to the task that executes the tests, such as `:app:testDebugUnitTest` for the debug variant of `:app`. Append it to the variant task even when using `--tests`.

```bash
./gradlew testVariantNameUnitTest --rerun
```

`--rerun` only reruns the named task. On the aggregate `test` task it can leave variant tests `UP-TO-DATE`. To force the entire selected task graph, use `--rerun-tasks`.

## Rerun with older Gradle

Sources: [Gradle 7.6 release notes](https://docs.gradle.org/7.6/release-notes.html#individual-rerun)

Gradle 7.6 introduced per-task `--rerun`. On an older wrapper, use `--rerun-tasks` to force the entire selected task graph to run again.

## Test reports

| Unit test type | Command to run | Test result location |
| --- | --- | --- |
| Local unit test | Run the test task: ./gradlew test | HTML test result files: path_to_your_project/module_name/build/reports/tests/ directory. XML test result files: path_to_your_project/module_name/build/test-results/ directory. |

By default, the files are written to `layout.buildDirectory.dir("test-results/$testTaskName")` with a file per test class.

## Parallel execution

### `maxParallelForks`

You can run your tests in parallel by setting this property to a value greater than 1. This may make your test suites complete faster, particularly if you run them on a multi-core CPU. When using parallel test execution, make sure your tests are properly isolated from one another.

## Code coverage

The Android Gradle plugin can create code coverage reports that track the percentage of your code that your tests cover.

```kotlin
android {
    // ...
    buildTypes {
        debug {
            // Enable coverage for unit tests
            enableUnitTestCoverage = true
            // Enable coverage for instrumentation tests
            enableAndroidTestCoverage = true
        }
    }
}
```

| Test type | Command | Report location |
| --- | --- | --- |
| Unit tests | `./gradlew :module-name:createVariantNameUnitTestCoverageReport` | `path-to-your-project/module-name/build/reports/coverage/test/variant/index.html` |

Coverage reports are not generated if any of the relevant tests fail.

## Related References

- [CI/CD Integration](ci-cd.md)
- [Debugging & Troubleshooting](../debugging/debugging.md)
- [Configuration](../core/configuration.md)

## Sources

- https://docs.gradle.org/7.6/release-notes.html#individual-rerun
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/studio/preview/unit-test-suites#run-tests
- https://docs.gradle.org/current/userguide/java_testing.html
- https://junit.org/junit4/javadoc/latest/org/junit/Ignore.html
- https://developer.android.com/studio/test/coverage-report
- https://robolectric.org/configuring
