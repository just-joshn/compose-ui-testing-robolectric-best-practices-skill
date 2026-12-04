# Running and Reporting Tests

## Table of Contents

1. [Run local tests](#run-local-tests)
2. [Run experimental AGP unit test suites](#run-experimental-agp-unit-test-suites)
3. [Select tests](#select-tests)
4. [Group and skip tests](#group-and-skip-tests)
5. [Force tests to run](#force-tests-to-run)
6. [Test reports](#test-reports)
7. [Parallel execution](#parallel-execution)
8. [Code coverage](#code-coverage)
9. [Related References](#related-references)
10. [Sources](#sources)

## Run local tests

The `test` and `connectedAndroidTest` tasks run tests on each module in your project. You can run tests on a specific module by prefixing the `test` or `connectedAndroidTest` task with the module name and a colon (:).

Run the `test` task: ./gradlew test

The `test` and `connectedAndroidTest` tasks run tests on each build variant in your project.

```bash
./gradlew testVariantNameUnitTest
```

## Run experimental AGP unit test suites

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

JUnit 4.8 introduced the concept of categories for grouping JUnit 4 tests classes and methods.

**Adapted example.** This Kotlin Gradle example applies Gradle's JUnit category filter to every Android local test task through `unitTests.all`.

```kotlin
android {
  testOptions {
    unitTests.all {
      it.useJUnit {
        includeCategories("org.gradle.junit.CategoryA")
        excludeCategories("org.gradle.junit.CategoryB")
      }
    }
  }
}
```

Methods annotated with `Test` that are also annotated with `@Ignore` will not be executed as tests.

`@Ignore` takes an optional default parameter if you want to record why a test is being ignored.

## Force tests to run

You can always use the `--rerun` built-in task option to force a task to rerun.

**Adapted example.** This command adds Gradle's `--rerun` option to the Android local test task for one build variant.

```bash
./gradlew testVariantNameUnitTest --rerun
```

## Test reports

| Unit test type | Test result location |
| --- | --- |
| Local unit test | HTML test result files: `path_to_your_project/module_name/build/reports/tests/` directory. XML test result files: `path_to_your_project/module_name/build/test-results/` directory. |

By default, the files are written to `layout.buildDirectory.dir("test-results/$testTaskName")` with a file per test class.

## Parallel execution

`maxParallelForks`: You can run your tests in parallel by setting this property to a value greater than 1. This may make your test suites complete faster, particularly if you run them on a multi-core CPU. When using parallel test execution, make sure your tests are properly isolated from one another.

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

- https://developer.android.com/studio/test/command-line
- https://developer.android.com/studio/preview/unit-test-suites#run-tests-and-inspect-reports
- https://docs.gradle.org/current/userguide/java_testing.html
- https://junit.org/junit4/javadoc/latest/org/junit/Ignore.html
- https://developer.android.com/studio/test/coverage-report
- https://robolectric.org/configuring
