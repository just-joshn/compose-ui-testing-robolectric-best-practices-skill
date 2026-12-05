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

`Test.useJUnit(org.gradle.api.Action)` allows you to specify the JUnit categories you want to include and exclude. For example, the following configuration includes tests in CategoryA and excludes those in CategoryB for the `test` task:

```kotlin
tasks.test {
    useJUnit {
        includeCategories("org.gradle.junit.CategoryA")
        excludeCategories("org.gradle.junit.CategoryB")
    }
}
```

Methods annotated with `Test` that are also annotated with `@Ignore` will not be executed as tests. Also, you can annotate a class containing test methods with `@Ignore` and none of the containing tests will be executed.

## Force tests to run

You can always use the `--rerun` built-in task option to force a task to rerun.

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
- https://developer.android.com/studio/preview/unit-test-suites#run-tests-and-inspect-reports
- https://docs.gradle.org/current/userguide/java_testing.html
- https://junit.org/junit4/javadoc/latest/org/junit/Ignore.html
- https://developer.android.com/studio/test/coverage-report
- https://robolectric.org/configuring
