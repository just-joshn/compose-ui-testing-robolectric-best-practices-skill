# Sharding and Parallel Execution

## Table of Contents

1. [Forks and partitions](#forks-and-partitions)
2. [Isolation and diagnosis](#isolation-and-diagnosis)
3. [Related References](#related-references)
4. [Sources](#sources)

## Forks and partitions

Sources: [Gradle JVM testing](https://docs.gradle.org/current/userguide/java_testing.html), [Android command-line tests](https://developer.android.com/studio/test/command-line)

Gradle `Test.maxParallelForks` runs test classes in multiple local JVM processes; it is not a cross-machine shard flag. Example for an Android module using Kotlin DSL, with Gradle's `org.gradle.api.tasks.testing.Test` import:

```kotlin
import org.gradle.api.tasks.testing.Test

tasks.withType<Test>().configureEach {
    maxParallelForks = 2
}
```

Measure memory and execution time before increasing this limit. To split two known classes across two CI jobs, assuming `:app` debug host tests and those exact fully qualified class names:

```bash
# Job 1
./gradlew :app:testDebugUnitTest --tests 'com.example.CartTest'
# Job 2
./gradlew :app:testDebugUnitTest --tests 'com.example.LoginTest'
```

These selections run *only* the named classes; this is complete only if they are the whole intended suite. For larger suites maintain or generate a deterministic class manifest, partition it exactly once per class, and compare the union against discovery on every change. Balance by historical durations rather than just counts. Avoid empty partitions; distinguish no matching tests from a successful test run. A CI matrix or `parallel` declaration does not automatically split Gradle tests.

## Isolation and diagnosis

Sources: [Gradle JVM testing](https://docs.gradle.org/current/userguide/java_testing.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Give each test fresh mutable state and cleaned-up fixtures. The `org.gradle.test.worker` system property identifies a fork and can help namespace files; include a per-test or per-job identifier as well for concurrent runs across machines. Use isolated service accounts/data for real integration tests; prefer local fakes for deterministic UI state, without claiming backend validation. Shared mutable fixtures and order-dependent tests can fail only in parallel.

Preserve XML and HTML separately per job, with unique artifact names and paths; do not overwrite same-named XML or assume a Playwright blob merge exists. A CI JUnit viewer can ingest multiple XML files; Gradle `TestReport` can aggregate compatible Gradle binary results with explicit configuration. Check expected class/count coverage and all job statuses before calling the run complete.

If tests fail together but pass alone, compare one fork with multiple forks, inspect shared files/static state and rerun the exact failing class. If more forks slow the run, inspect heap and CPU pressure. `forkEvery` can mitigate unresettable process state, but frequent restarts are expensive and are not a substitute for isolation.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Performance and Parallelization](performance.md)
- [Test Reports and Artifacts](reporting.md)

## Sources

- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/training/testing/fundamentals/test-doubles
