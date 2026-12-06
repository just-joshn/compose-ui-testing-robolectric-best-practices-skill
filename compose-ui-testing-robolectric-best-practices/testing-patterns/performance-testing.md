# Performance testing

## Table of Contents

1. [What to measure](#what-to-measure)
2. [Repeatable benchmarks and budgets](#repeatable-benchmarks-and-budgets)
3. [Startup benchmark example](#startup-benchmark-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## What to measure

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Microbenchmark overview](https://developer.android.com/topic/performance/benchmarking/microbenchmark-overview)

Use Robolectric and the Compose clock to test behavior. Use Macrobenchmark on representative hardware to measure startup, scrolling, and animation. Put Macrobenchmark in a separate test module and target a profileable, non-debuggable build that matches release. Use Microbenchmark for isolated code. Measure device memory and network latency separately.

Browser LCP, FID, CLS, DOM/navigation and resource timing, Lighthouse and JavaScript heap are not Compose metrics. If the product includes web content, use browser-native measurement separately rather than renaming Android metrics as Web Vitals.

## Repeatable benchmarks and budgets

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Benchmarking in CI](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci), [Benchmark releases](https://developer.android.com/jetpack/androidx/releases/benchmark)

Set startup and frame-time budgets for each scenario using a measured baseline. Keep the device model, OS, build, compilation mode, startup mode, data, and workload fixed. Follow the [measurement requirements](../operations/mechanisms.md#34-quantitative-measurement-integrity) and retain the measurements and traces. Record changes to the setup.

Macrobenchmark emits JSON and per-iteration traces for CI; retain these as artifacts and track trend by commit. Missing measurements are failures or explicitly unverified, not silent passes. Do not equate an emulator or host result with physical-device performance. For Compose interaction use UI Automator with exposed test tags as resource IDs as documented by the Macrobenchmark guide.

## Startup benchmark example

Sources: [Macrobenchmark overview](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview), [Benchmarking in CI](https://developer.android.com/topic/performance/benchmarking/benchmarking-in-ci), [Benchmark releases](https://developer.android.com/jetpack/androidx/releases/benchmark)

Run this benchmark on a physical device in a separate module with AndroidX Benchmark Macro JUnit4 1.3.4 and JUnit 4.13.2. Set `packageName` to the target application ID. Configure a profileable build that matches release.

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
