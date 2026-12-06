# Performance and parallelization

## Table of Contents

1. [Measure and optimize the suite](#measure-and-optimize-the-suite)
2. [Performance claims and diagnosis](#performance-claims-and-diagnosis)
3. [Related References](#related-references)
4. [Sources](#sources)

## Measure and optimize the suite

Sources: [Gradle performance](https://docs.gradle.org/current/userguide/performance.html), [Gradle JVM testing](https://docs.gradle.org/current/userguide/java_testing.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Measure cold and warm build time, dependency setup, test task duration, queue time and total CI cost separately. Compare the same task, variant, JDK, runner and cache state before and after changes. Tune `maxParallelForks` and CI partitions against available memory and CPU; more processes can increase contention and duplicated setup. Keep tests independent when splitting classes.

Create fresh test state and reuse immutable fixture builders, not a live shared Activity or mutable session. Replace external analytics or slow service dependencies with injected fakes for UI-state tests, and test real service contracts separately. Do not cache mutable fake responses across tests or drop resources from a screenshot test if they affect rendering. Filter smoke tests for fast feedback only when the full suite runs elsewhere; track ignored tests.

Cache Gradle dependencies and reproducible build outputs only with compatible keys and trusted cache policy. Avoid blanket retries and large timeout increases as performance fixes. If CI fails only at high concurrency, rerun with one fork to investigate shared state or memory before changing timeouts.

## Performance claims and diagnosis

Sources: [Android benchmarking overview](https://developer.android.com/topic/performance/benchmarking/benchmarking-overview), [Android Macrobenchmark](https://developer.android.com/studio/profile/macrobenchmark)

Use host JVM timings to measure the test suite. Use Android Macrobenchmark on a representative device for startup, scrolling, and animation, and device profilers for rendering and memory. Measure network and backend latency with the service in the loop. Use browser timing and Lighthouse only for web content.

Follow the [measurement requirements](../operations/mechanisms.md#34-quantitative-measurement-integrity) before drawing conclusions from those timings.

## Related References

- [Sharding and parallel execution](parallel-sharding.md)
- [CI/CD Integration](ci-cd.md)
- [Test coverage](test-coverage.md)

## Sources

- https://docs.gradle.org/current/userguide/performance.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/topic/performance/benchmarking/benchmarking-overview
- https://developer.android.com/studio/profile/macrobenchmark
