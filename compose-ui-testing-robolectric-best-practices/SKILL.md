---
name: compose-ui-testing-robolectric-best-practices
description: Use when writing, reviewing, or refactoring Jetpack Compose UI tests, fixing flaky tests or failures, configuring Robolectric or CI, migrating to Compose testing v2, finding semantics nodes, asserting UI state, testing touch or keyboard input, scrolling, animations, accessibility, screenshots, responsive layouts, locales, state restoration, Navigation Compose, Hilt, Glance, Android lifecycle, or Compose interoperability. Covers host-side Kotlin tests with Robolectric and when to use device tests.
license: MIT
metadata:
  author: just-joshn
  version: "2.0.0"
---

# Compose UI Testing with Robolectric Best Practices

This skill provides guidance for writing, debugging, and maintaining Jetpack Compose UI tests with Robolectric.

## Activity-Based Reference Guide

Consult these references based on what you're doing. Read the references for the relevant activity rather than loading the entire skill.

### Writing New Tests

**When to use**: Creating test files, writing test cases, implementing test scenarios

| Activity | Reference Files |
| --- | --- |
| **Writing Compose UI tests** | [Test suite structure](core/test-suite-structure.md), [semantics and finders](core/semantics-finders.md), [assertions and actions](core/assertions-actions.md) |
| **Testing a composable in isolation** | [Component testing](testing-patterns/component-testing.md), [test suite structure](core/test-suite-structure.md) |
| **Choosing a rule or test function** | [Test suite structure](core/test-suite-structure.md#rule-and-test-functions-v2) |
| **Writing accessibility or focus tests** | [Accessibility](testing-patterns/accessibility.md), [test architecture](architecture/test-architecture.md) |
| **Writing screenshot or visual regression tests** | [Visual regression](testing-patterns/visual-regression.md), [runtime modes](core/runtime-modes.md#graphics-mode) |
| **Using Compose Preview Screenshot Testing** | [Visual regression](testing-patterns/visual-regression.md#compose-preview-screenshot-testing) |
| **Testing animations** | [Animations](testing-patterns/animations.md), [clock control](advanced/clock-control.md) |
| **Setting up test data and fixtures** | [Test data and fakes](architecture/test-doubles.md#test-data-and-fakes), [component testing](testing-patterns/component-testing.md) |

### Mobile & Responsive Testing

**When to use**: Testing touch interactions, input modes, adaptive layouts, localization, or Android configurations

| Activity | Reference Files |
| --- | --- |
| **Testing clicks, gestures, or scrolling** | [Assertions and actions](core/assertions-actions.md), [semantics and finders](core/semantics-finders.md) |
| **Testing keyboard input, focus, or text entry** | [Assertions and actions](core/assertions-actions.md), [accessibility](testing-patterns/accessibility.md), [configuration](core/configuration.md#input-mode) |
| **Testing sizes, font scale, locales, or RTL** | [Device configuration](advanced/device-configuration.md) |
| **Testing resource qualifiers or SDK variants** | [Device configuration](advanced/device-configuration.md), [configuration](core/configuration.md) |

### Debugging & Troubleshooting

**When to use**: Test failures, missing or ambiguous nodes, timeouts, unexpected behavior

| Activity | Reference Files |
| --- | --- |
| **Debugging test failures** | [Debugging](debugging/debugging.md), [running tests](infrastructure-ci-cd/test-execution.md) |
| **Fixing flaky tests** | [Flaky tests](debugging/flaky-tests.md), [synchronization](core/synchronization.md), [running tests](infrastructure-ci-cd/test-execution.md#force-tests-to-run) |
| **Fixing missing or ambiguous nodes** | [Semantics and finders](core/semantics-finders.md), [debugging](debugging/debugging.md#semantics-tree-printing) |
| **Investigating timeouts, race conditions, or idle failures** | [Synchronization](core/synchronization.md), [coroutines](testing-patterns/coroutines.md), [runtime modes](core/runtime-modes.md) |
| **Inspecting logs, screenshots, or the Robolectric Simulator** | [Debugging](debugging/debugging.md), [visual regression](testing-patterns/visual-regression.md) |

### Error & Edge Case Testing

**When to use**: Testing UI states, validation, lifecycle changes, or state restoration

| Activity | Reference Files |
| --- | --- |
| **Testing loading, empty, error, or form validation states** | [Component testing](testing-patterns/component-testing.md), [assertions and actions](core/assertions-actions.md), [test doubles](architecture/test-doubles.md) |
| **Waiting for external work to finish** | [Synchronization](core/synchronization.md#waiting-for-conditions) |
| **Testing restored state or Activity recreation** | [State restoration](testing-patterns/state-restoration.md), [test doubles](architecture/test-doubles.md#activity-lifecycle) |

### Architecture Decisions

**When to use**: Choosing test types, test boundaries, or test doubles

| Activity | Reference Files |
| --- | --- |
| **Choosing a Robolectric or device test** | [Test architecture](architecture/test-architecture.md) |
| **Choosing what to fake, mock, or shadow** | [Test doubles](architecture/test-doubles.md) |
| **Replacing external services with test data** | [Test data and fakes](architecture/test-doubles.md#test-data-and-fakes), [Hilt setup](frameworks/compose-integrations.md#hilt) |
| **Organizing test content and source sets** | [Test suite structure](core/test-suite-structure.md), [test architecture](architecture/test-architecture.md#source-sets) |

### Android APIs

**When to use**: Testing across Compose, Android Views, Activities, or Android system UI

| Activity | Reference Files |
| --- | --- |
| **Testing Compose alongside Espresso or Android Views** | [Interoperability](advanced/interoperability.md), [test suite structure](core/test-suite-structure.md#androidx-test) |
| **Using UiAutomator or testing system UI, predictive back, or cutouts** | [System UI](android-apis/system-ui.md), [interoperability](advanced/interoperability.md) |
| **Using Activity resources or an existing Activity** | [Test suite structure](core/test-suite-structure.md#setting-content), [component testing](testing-patterns/component-testing.md) |

### Framework-Specific Testing

**When to use**: Testing Compose alongside AndroidX libraries or Hilt

| Activity | Reference Files |
| --- | --- |
| **Testing Navigation Compose or navigation callbacks** | [Compose integrations](frameworks/compose-integrations.md#navigation-compose) |
| **Setting up Hilt with Robolectric** | [Compose integrations](frameworks/compose-integrations.md#hilt), [configuration](core/configuration.md#application-class) |
| **Testing Glance widgets or agent-driven Compose UI** | [Compose integrations](frameworks/compose-integrations.md), [component testing](testing-patterns/component-testing.md) |

### Refactoring & Maintenance

**When to use**: Reviewing or improving existing tests, updating APIs, reducing duplication

| Activity | Reference Files |
| --- | --- |
| **Migrating Compose testing v1 to v2** | [Test suite structure](core/test-suite-structure.md#v2-apis), [coroutines](testing-patterns/coroutines.md), [configuration](core/configuration.md#compose-test-environment) (`ComposeUiTestConfig` needs Compose 1.13) |
| **Moving a device test to Robolectric** | [Test architecture](architecture/test-architecture.md), [configuration](core/configuration.md), [test suite structure](core/test-suite-structure.md#running-on-robolectric) |
| **Replacing brittle finders or explicit waits** | [Semantics and finders](core/semantics-finders.md), [synchronization](core/synchronization.md) |
| **Reviewing test setup and isolation** | [Test suite structure](core/test-suite-structure.md), [component testing](testing-patterns/component-testing.md), [flaky tests](debugging/flaky-tests.md) |

### Infrastructure & Configuration

**When to use**: Installing dependencies, configuring the Android build, running selected tests, or setting up CI

| Activity | Reference Files |
| --- | --- |
| **Setting up Robolectric and Compose test dependencies** | [Configuration](core/configuration.md), [test suite structure](core/test-suite-structure.md) |
| **Configuring SDKs, test resources, or the JDK** | [Configuration](core/configuration.md), [CI/CD](infrastructure-ci-cd/ci-cd.md) |
| **Configuring an experimental AGP test suite** | [Configuration](core/configuration.md#experimental-agp-unit-test-suites), [running the suite](infrastructure-ci-cd/test-execution.md#run-experimental-agp-unit-test-suites) |
| **Setting up CI, mirrors, or offline SDK dependencies** | [CI/CD](infrastructure-ci-cd/ci-cd.md) |
| **Filtering tests by variant, class, or method** | [Running tests](infrastructure-ci-cd/test-execution.md) |
| **Grouping, skipping, or running tests across SDKs** | [JUnit 4 categories and annotations](infrastructure-ci-cd/test-execution.md#group-and-skip-tests), [Robolectric SDK configuration](core/configuration.md#sdk-level), [`robolectric.enabledSdks`](infrastructure-ci-cd/ci-cd.md#system-properties) |
| **Collecting test reports, configuring parallel runs, or generating coverage** | [Running tests](infrastructure-ci-cd/test-execution.md), [CI/CD](infrastructure-ci-cd/ci-cd.md) |

### Advanced Patterns

**When to use**: Controlling virtual time, synchronizing work outside Compose, or configuring Android runtime behavior

| Activity | Reference Files |
| --- | --- |
| **Controlling virtual time or coroutine dispatch** | [Clock control](advanced/clock-control.md), [coroutines](testing-patterns/coroutines.md) |
| **Registering idling resources or waiting on external work** | [Synchronization](core/synchronization.md) |
| **Configuring looper, graphics, or SQLite modes** | [Runtime modes](core/runtime-modes.md), [configuration](core/configuration.md) |
| **Using custom semantics or Robolectric shadows** | [Semantics and finders](core/semantics-finders.md#custom-semantics-properties), [test doubles](architecture/test-doubles.md#custom-shadows) |

## Quick Decision Tree

```text
What are you doing?
│
├─ Writing a new test?
│  ├─ UI behavior → core/test-suite-structure.md, core/semantics-finders.md, core/assertions-actions.md
│  ├─ Isolated composable → testing-patterns/component-testing.md
│  ├─ Accessibility or keyboard focus → testing-patterns/accessibility.md
│  ├─ Test data or fixtures → architecture/test-doubles.md
│  └─ Screenshot or animation → testing-patterns/visual-regression.md, testing-patterns/animations.md
│
├─ Testing specific behavior?
│  ├─ Touch, text entry, or scrolling → core/assertions-actions.md
│  ├─ Layout, localization, or font scale → advanced/device-configuration.md
│  ├─ State restoration → testing-patterns/state-restoration.md
│  ├─ Loading, errors, or validation → testing-patterns/component-testing.md, architecture/test-doubles.md
│  ├─ Views, Espresso, or system UI → advanced/interoperability.md, android-apis/system-ui.md
│  └─ Navigation, Hilt, Glance, or A2UI → frameworks/compose-integrations.md
│
├─ Choosing test architecture?
│  ├─ Robolectric versus device → architecture/test-architecture.md
│  └─ Fakes or shadows → architecture/test-doubles.md
│
├─ Test is failing or flaky?
│  ├─ Missing or ambiguous node → core/semantics-finders.md, debugging/debugging.md
│  ├─ Timeout or race condition → debugging/flaky-tests.md, core/synchronization.md
│  ├─ Clock, looper, or coroutine scheduler → advanced/clock-control.md, core/runtime-modes.md, testing-patterns/coroutines.md
│  └─ Logs, screenshots, or simulator → debugging/debugging.md
│
├─ Refactoring existing tests?
│  ├─ v1 to v2 → core/test-suite-structure.md, testing-patterns/coroutines.md, core/configuration.md
│  └─ Device to Robolectric → architecture/test-architecture.md, core/configuration.md
│
└─ Setting up infrastructure or running a subset?
   ├─ Dependencies, Android resources, JDK, or SDK → core/configuration.md
   ├─ CI or dependency downloads → infrastructure-ci-cd/ci-cd.md
   ├─ Categories, skipped tests, or SDK matrices → infrastructure-ci-cd/test-execution.md, core/configuration.md
   └─ Variant, class, method, parallelism, or reports → infrastructure-ci-cd/test-execution.md
```

## Official Documentation

Check the cited sources against the project's dependency versions before using an API or changing configuration. If the selected reference does not cover the question, consult the official documentation:

- [Compose testing guide](https://developer.android.com/develop/ui/compose/testing) and [testing cheatsheet](https://developer.android.com/develop/ui/compose/testing/testing-cheatsheet)
- [Compose UI test API reference](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [v2 test functions](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/v2/package-summary), and [v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)
- [Compose UI release notes](https://developer.android.com/jetpack/androidx/releases/compose-ui)
- [Robolectric documentation](https://robolectric.org/), [compatibility table](https://robolectric.org/compatibility_table/), and [releases](https://github.com/robolectric/robolectric/releases)
- [Android's Robolectric guide](https://developer.android.com/training/testing/local-tests/robolectric) and [Android test commands](https://developer.android.com/studio/test/command-line)

Use official documentation for API and setup guidance. If you cannot substantiate a recommendation, say so.

## Test Validation Loop

After writing or modifying tests:

1. **Run tests**: Use the project's actual module and variant. For traditional Robolectric tests, run `./gradlew testVariantNameUnitTest`. For an [experimental AGP unit test suite](infrastructure-ci-cd/test-execution.md#run-experimental-agp-unit-test-suites), run its generated `test{Variant}{SuiteName}{Target}TestSuite` task. Use the project's device test task when the scenario requires a device. See [running tests](infrastructure-ci-cd/test-execution.md) to filter by class or method.
2. **If tests fail**:
   - Review the failure output and [test reports](infrastructure-ci-cd/test-execution.md#test-reports). Inspect the [semantics tree and diagnostics](debugging/debugging.md) when applicable.
   - Fix the cause in the test, implementation, or test configuration.
   - Re-run the tests.
3. **Only proceed when all tests pass**. Report a run that is blocked, skipped, or has no matching tests as unverified.
4. **Run critical tests multiple times**. Add `--rerun` to [force the selected Gradle test task to run](infrastructure-ci-cd/test-execution.md#force-tests-to-run) each time. Report any intermittent failure.
