# Performance Testing

## Table of Contents

1. [What to measure](#what-to-measure)
2. [Repeatable benchmarks and budgets](#repeatable-benchmarks-and-budgets)
3. [Startup benchmark example](#startup-benchmark-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## What to measure

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Microbenchmark overview](https://developer.android.com/topic/performance/benchmarking/microbenchmark-overview)

Robolectric's host execution and Compose virtual clock are useful for functional behavior, not device startup time, frame rate, memory or network latency. Use Macrobenchmark on representative physical hardware for app startup, scrolling and animations; use Microbenchmark for isolated code. The recommended Macrobenchmark setup uses a separate test module and a profileable, non-debuggable, release-like app build.

Browser LCP, FID, CLS, DOM/navigation and resource timing, Lighthouse and JavaScript heap are not Compose metrics. If the product includes web content, use browser-native measurement separately rather than renaming Android metrics as Web Vitals.

## Repeatable benchmarks and budgets

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Benchmarking in CI](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci), [Benchmark releases](https://developer.android.com/jetpack/androidx/releases/benchmark)

Define scenario-specific startup and frame-time budgets from an agreed baseline, not copied browser thresholds. Fix device model, OS, build, compilation/startup mode, dataset and workload; repeat iterations and retain distributions and traces. Record environmental changes alongside results. Compare like with like and investigate regressions using traces before changing a budget.

Macrobenchmark emits JSON and per-iteration traces for CI; retain these as artifacts and track trend by commit. Missing measurements are failures or explicitly unverified, not silent passes. Do not equate an emulator or host result with physical-device performance. For Compose interaction use UI Automator with exposed test tags as resource IDs as documented by the Macrobenchmark guide.

## Startup benchmark example

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Benchmarking in CI](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci), [Benchmark releases](https://developer.android.com/jetpack/androidx/releases/benchmark)

This **device benchmark**, not a Robolectric test, uses AndroidX Benchmark Macro JUnit4 1.3.4 and JUnit 4.13.2 in a separate benchmark module. Replace the package with the target app's application ID; configure the target as profileable and release-like as in the official setup. Run on a representative physical device.

```kotlin
import androidx.benchmark.macro.StartupMode
import androidx.benchmark.macro.StartupTimingMetric
import androidx.benchmark.macro.junit4.MacrobenchmarkRule
import org.junit.Rule
import org.junit.Test

class StartupBenchmark {
    @get:Rule val benchmark = MacrobenchmarkRule()

    @Test fun coldStartup() = benchmark.measureRepeated(
        packageName = "com.example.app",
        metrics = listOf(StartupTimingMetric()),
        iterations = 5,
        startupMode = StartupMode.COLD
    ) {
        pressHome()
        startActivityAndWait()
    }
}
```

Compare the reported startup distribution and traces with a baseline from the same device and build configuration. Establish a project-specific budget separately; this example does not claim a threshold or measure scrolling frames.

## Related References

- [Testing Animations](animations.md)

## Sources

- https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview
- https://developer.android.com/topic/performance/benchmarking/microbenchmark-overview
- https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci
- https://developer.android.com/jetpack/androidx/releases/benchmark
