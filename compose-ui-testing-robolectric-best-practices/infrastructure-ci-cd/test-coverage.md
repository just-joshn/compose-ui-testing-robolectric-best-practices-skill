# Test coverage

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

For an XML report or a coverage threshold, configure JaCoCo's report and verification tasks against the same variant's classes, sources, and execution data. Check the output and fail CI when coverage falls below the threshold. Keep data from each shard, confirm every shard completed, and combine compatible data against the matching class files. Calculate coverage from the combined data. Experimental coverage across test types, modules, and variants requires AGP 9.5.0-alpha05 or newer and `android.experimental.reportAggregationSupport=true`. Check the Android docs for supported tasks and limitations.

Coverage of simulated SDKs or injected fakes does not establish device, service, or backend coverage. Instrumented test coverage requires its own configuration and execution. Browser JavaScript/CSS coverage, V8 conversion and source-map recipes do not apply to Kotlin/JVM bytecode.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [CI/CD Integration](ci-cd.md)
- [Performance and parallelization](performance.md)

## Sources

- https://developer.android.com/studio/test/coverage-report
- https://docs.gradle.org/current/userguide/jacoco_plugin.html
- https://developer.android.com/training/testing/fundamentals
