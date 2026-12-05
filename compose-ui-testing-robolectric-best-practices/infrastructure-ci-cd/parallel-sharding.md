# Sharding and parallel execution

## Table of Contents

1. [Forks and partitions](#forks-and-partitions)
2. [Isolation and diagnosis](#isolation-and-diagnosis)
3. [Related References](#related-references)
4. [Sources](#sources)

## Forks and partitions

Sources: [Gradle JVM testing](https://docs.gradle.org/current/userguide/java_testing.html), [Android command-line tests](https://developer.android.com/studio/test/command-line)

Gradle's `Test.maxParallelForks` controls how many local JVMs run tests. This Kotlin DSL example sets it for an Android module.

```kotlin
import org.gradle.api.tasks.testing.Test

tasks.withType<Test>().configureEach {
    maxParallelForks = 2
}
```

Measure memory and run time before raising the limit. To split the two `:app` debug test classes across CI jobs, run one command in each job.

```bash
# Job 1
./gradlew :app:testDebugUnitTest --tests 'com.example.CartTest'
# Job 2
./gradlew :app:testDebugUnitTest --tests 'com.example.LoginTest'
```

These jobs cover only the named classes. For a larger suite, assign each class to one job and compare the combined list with Gradle's discovered tests. Balance by historical duration. Treat an empty partition as unverified and investigate no-match results.

## Isolation and diagnosis

Sources: [Gradle JVM testing](https://docs.gradle.org/current/userguide/java_testing.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Give each test fresh mutable state and cleaned-up fixtures. The `org.gradle.test.worker` system property identifies a fork and can help namespace files; include a per-test or per-job identifier as well for concurrent runs across machines. Use isolated service accounts/data for real integration tests; prefer local fakes for deterministic UI state, without claiming backend validation. Shared mutable fixtures and order-dependent tests can fail only in parallel.

Keep each job's XML and HTML in uniquely named artifacts. Publish XML to the CI JUnit viewer or configure Gradle's `TestReport` to aggregate compatible binary results. Check that every job completed and that reports contain the expected classes and counts.

If tests fail together but pass alone, compare one fork with multiple forks, inspect shared files/static state and rerun the exact failing class. If more forks slow the run, inspect heap and CPU pressure. `forkEvery` can mitigate unresettable process state, but frequent restarts are expensive and are not a substitute for isolation.

## Related References

- [Running and Reporting Tests](test-execution.md)
- [Performance and parallelization](performance.md)
- [Test reports and artifacts](reporting.md)

## Sources

- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
- https://developer.android.com/training/testing/fundamentals/test-doubles
