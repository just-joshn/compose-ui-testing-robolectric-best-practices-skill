# Test Coverage

## Table of Contents

1. [Enable and generate coverage](#enable-and-generate-coverage)
2. [Interpret and aggregate](#interpret-and-aggregate)
3. [Related References](#related-references)
4. [Sources](#sources)

## Enable and generate coverage

Sources: [Android coverage reports](https://developer.android.com/studio/test/coverage-report)

In an Android module's `build.gradle.kts`, with an AGP version supporting these properties and an existing debug build type:

```kotlin
android {
    buildTypes {
        debug {
            enableUnitTestCoverage = true
        }
    }
}
```

For module `:app` and variant `debug`, run `./gradlew :app:createDebugUnitTestCoverageReport`. Inspect `app/build/reports/coverage/test/debug/index.html`; the actual task and path depend on variants and AGP. AGP applies JaCoCo when coverage is enabled. If relevant tests fail, AGP does not generate the report: do not treat a missing or stale report as zero failures or successful coverage.

## Interpret and aggregate

Sources: [Android coverage reports](https://developer.android.com/studio/test/coverage-report), [Gradle JaCoCo plugin](https://docs.gradle.org/current/userguide/jacoco_plugin.html), [Android test fundamentals](https://developer.android.com/training/testing/fundamentals)

Line and branch coverage measure executed bytecode mapped to source, not assertion quality, untested behavior or device correctness. Check the report includes intended source classes, including unexecuted ones; generated Kotlin/Compose code and compiler transformations can affect the denominator. Review critical paths and missing branches rather than pursuing a number alone.

For a project-specific threshold or XML report, configure a compatible JaCoCo report and verification task against the same variant's classes, sources and execution data; check its output and fail the CI job on threshold violation. Do not average shard percentages: aggregate compatible execution data against matching class files before calculating a single report. Preserve unique shard data and verify every shard completed. AGP's unified test-type/module/variant coverage is experimental and requires AGP 9.5.0-alpha05 or newer plus `android.experimental.reportAggregationSupport=true`; follow the current Android documentation for tasks and limitations.

Coverage of simulated SDKs or injected fakes does not establish device, service, or backend coverage. Instrumented test coverage requires its own configuration and execution. Browser JavaScript/CSS coverage, V8 conversion and source-map recipes do not apply to Kotlin/JVM bytecode.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [CI/CD Integration](ci-cd.md)
- [Performance and Parallelization](performance.md)

## Sources

- https://developer.android.com/studio/test/coverage-report
- https://docs.gradle.org/current/userguide/jacoco_plugin.html
- https://developer.android.com/training/testing/fundamentals
