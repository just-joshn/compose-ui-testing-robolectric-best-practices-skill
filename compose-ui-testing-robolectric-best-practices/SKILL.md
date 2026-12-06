---
name: compose-ui-testing-robolectric-best-practices
description: Use when writing, reviewing, refactoring, or running Jetpack Compose UI tests with Robolectric, moving Compose tests off an emulator, or debugging flaky tests. Covers Kotlin host-side test setup, Compose testing v2, semantics, assertions, synchronization, fixtures, test data, filtering, SDK matrices, Gradle CI, and coverage. Use for gestures, keyboard input, forms, responsive layouts, RTL, state restoration, accessibility, screenshots, animation and clock control, Navigation Compose, Hilt, Glance, Compose/View interop, Android permissions and intents, platform and WebView boundaries, authentication, offline and error states, network and API doubles, multi-user UI, file transfers, security checks, and when to escalate to a device or integration test.
license: MIT
metadata:
  author: just-joshn
  version: "2.1.0"
---

# Compose UI testing with Robolectric

Write, debug, review, and maintain Jetpack Compose UI tests with Robolectric. Use device or integration tests when host-side tests cannot verify the behavior.

## Operating policy

1. Restate the requested outcome and the smallest sufficient change. Capture the acceptance criterion, required evidence, known facts, and constraints. Separate required work from optional improvements. A continuation retains its procedure and constraints; a new objective starts a new assignment.
2. Select the [Compose operating procedure](operations/procedures.md) by the intended deliverable. Read it and initialize its ordered work items before opening project files or technical references. Use the host's task tracker for this step, including for read-only work. If none is exposed, keep the checklist in conversation or authorized run state. If no procedure fits, [construct one](operations/mechanisms.md#31-custom-procedure-construction).
3. Load the [governing rule index](operations/governance.md) at the start of substantial work. Load each triggered rule before deciding. Read the relevant operating mechanisms before carrying out a work item:
   - [Specialized mechanisms](operations/mechanisms.md) for design alternatives, delegation, adversarial examination, regression-first work, measurements, and communication.
   - [Assurance](operations/assurance.md) for verification states, real application checks, formal verification, learning, writing, and Kotlin types.
   - [Host execution](operations/host.md) for worker initialization, model allocation, decision recording, permission and tool discovery, and optional automation.
4. Investigate the current state. Decide reversible choices and disclose them. Test uncertain premises and run experiments for factual decisions. Compare independent alternatives when several designs fit. Obtain authorization before irreversible external actions. Preserve explicit preferences and reject unsupported work with reasons.
5. Establish structure before implementation. Delegate bounded work when it improves the result or the procedure requires it. Independently examine delegated results and retain ownership. Use the activity guide for the required Compose, Gradle, device, or service operation.
6. Verify each work item against its own criterion and record the evidence. Investigate failures, identify missing evidence for inconclusive checks, and resolve or report blockers. Advance dependent work only after verification. On explicit suspension, persist a resumable checkpoint.
7. Verify the complete deliverable against the original objective and constraints. Report actual outcomes, evidence, remaining limits, and which governing rules changed a decision. Follow the selected procedure's delivery and authorization boundaries.

## Activity-based reference guide

Start with the most specific activity. Read its linked references and open other references only for questions that remain.

### Writing new tests

| Activity | References |
| --- | --- |
| **Writing a UI journey or integration test** | [Test suite structure](core/test-suite-structure.md), [finders](core/semantics-finders.md), [assertions and actions](core/assertions-actions.md) |
| **Testing a composable in isolation** | [Component testing](testing-patterns/component-testing.md), [rules and test functions](core/test-suite-structure.md#rule-and-test-functions-v2) |
| **Testing a REST client or repository** | [API testing](testing-patterns/api-testing.md), [test architecture](architecture/test-architecture.md) |
| **Testing GraphQL queries, mutations, or errors** | [GraphQL testing](testing-patterns/graphql-testing.md), [API testing](testing-patterns/api-testing.md) |
| **Testing screenshots or custom drawings** | [Visual regression](testing-patterns/visual-regression.md), [Canvas and drawing](testing-patterns/canvas-drawing.md) |
| **Extracting screen helpers** | [Screen helpers](core/screen-helpers.md), [test suite structure](core/test-suite-structure.md) |
| **Setting up fixtures and test data** | [Fixtures and hooks](core/fixtures-hooks.md), [test data](core/test-data.md) |
| **Testing login, logout, sessions, or account recovery** | [Authentication](advanced/authentication.md), [authentication flows](advanced/authentication-flows.md) |
| **Testing animation, date, or time** | [Clock control](advanced/clock-control.md), [animations](testing-patterns/animations.md) |
| **Testing document selection, uploads, and downloads** | [File operations](testing-patterns/file-operations.md), [file transfers](testing-patterns/file-upload-download.md) |
| **Testing forms and validation** | [Forms and validation](testing-patterns/forms-validation.md) |
| **Testing drag, drop, or reorder** | [Drag and drop](testing-patterns/drag-drop.md) |
| **Testing accessibility or focus** | [Accessibility](testing-patterns/accessibility.md) |
| **Testing security behavior** | [Security testing](testing-patterns/security-testing.md) |
| **Grouping, filtering, or marking tests** | [Annotations](core/annotations.md), [test tags](core/test-tags.md) |
| **Testing embedded web content, including iframes** | [WebView](android-apis/webview.md) |
| **Testing locales, formatting, or RTL** | [Internationalization](testing-patterns/i18n.md) |
| **Testing installed Android behavior or a flow shared with Electron or a browser extension** | [Platform boundaries](testing-patterns/platform-boundaries.md), [system UI](android-apis/system-ui.md) |

### Mobile and responsive testing

| Activity | References |
| --- | --- |
| **Simulating configurations and screen sizes** | [Device configuration](advanced/device-configuration.md) |
| **Testing touch, scroll, or text entry** | [Assertions and actions](core/assertions-actions.md), [device configuration](advanced/device-configuration.md) |
| **Testing keyboard input or navigation** | [Accessibility](testing-patterns/accessibility.md), [input mode](core/configuration.md#input-mode) |
| **Testing breakpoints, font scale, or resource variants** | [Device configuration](advanced/device-configuration.md), [visual regression](testing-patterns/visual-regression.md) |
| **Testing system UI, predictive back, or cutouts** | [System UI](android-apis/system-ui.md) |

### Real-time testing and Android APIs

| Activity | References |
| --- | --- |
| **Testing WebSocket or event-stream UI** | [Real-time updates](android-apis/realtime.md) |
| **Testing location, permissions, clipboard, camera, microphone, or notifications** | [Platform services](android-apis/platform-services.md), [system UI](android-apis/system-ui.md) |
| **Testing dialogs, external activities, or browser redirects** | [Multiple surfaces](advanced/multi-context.md) |
| **Testing OAuth or provider handoffs** | [Third-party integrations](advanced/third-party.md), [multiple surfaces](advanced/multi-context.md) |

### Debugging and troubleshooting

| Activity | References |
| --- | --- |
| **Debugging a failing test or collecting evidence** | [Debugging](debugging/debugging.md), [reporting](infrastructure-ci-cd/reporting.md) |
| **Fixing flaky tests, state leaks, or parallel-only failures** | [Flaky tests](debugging/flaky-tests.md), [fixtures and hooks](core/fixtures-hooks.md), [parallel execution](infrastructure-ci-cd/parallel-sharding.md) |
| **Fixing missing or ambiguous nodes** | [Finders](core/semantics-finders.md), [debugging](debugging/debugging.md#semantics-tree-printing) |
| **Debugging deadlines, races, or idle failures** | [Synchronization](core/synchronization.md), [coroutines](testing-patterns/coroutines.md), [runtime modes](core/runtime-modes.md) |
| **Inspecting logs or unexpected exceptions** | [Logging](debugging/logging.md), [debugging](debugging/debugging.md) |

### Errors and edge cases

| Activity | References |
| --- | --- |
| **Testing errors, recovery, loading, or empty content** | [Error testing](debugging/error-testing.md) |
| **Simulating failure, delay, or lost connectivity** | [Error testing](debugging/error-testing.md), [network doubles](advanced/network-advanced.md) |
| **Testing offline data, scheduled sync, or an embedded PWA's service-worker boundary** | [Background work](android-apis/background-work.md), [WebView](android-apis/webview.md) |
| **Testing validation errors** | [Forms and validation](testing-patterns/forms-validation.md), [error testing](debugging/error-testing.md) |
| **Testing restoration or Activity recreation** | [State restoration](testing-patterns/state-restoration.md) |

### Multi-user testing and collaboration

| Activity | References |
| --- | --- |
| **Testing multiple users, accounts, or roles** | [Multi-user testing](advanced/multi-user.md), [authentication](advanced/authentication.md) |
| **Testing concurrent edits or real-time collaboration** | [Multi-user testing](advanced/multi-user.md), [real-time updates](android-apis/realtime.md) |

### Architecture decisions

| Activity | References |
| --- | --- |
| **Choosing between screen helpers, fixtures, and plain functions** | [Helpers versus fixtures](architecture/helpers-vs-fixtures.md) |
| **Choosing JVM, Robolectric, device, or service integration** | [Test architecture](architecture/test-architecture.md) |
| **Choosing a fake, mock, shadow, or real dependency** | [Test doubles](architecture/test-doubles.md) |
| **Organizing test content and source sets** | [Test suite structure](core/test-suite-structure.md), [test architecture](architecture/test-architecture.md#source-sets) |

### Framework-specific testing

| Activity | References |
| --- | --- |
| **Testing Navigation Compose** | [Navigation](frameworks/navigation.md), [Navigation Compose setup](frameworks/compose-integrations.md#navigation-compose) |
| **Replacing dependencies with Hilt** | [Hilt](frameworks/compose-integrations.md#hilt), [application class](core/configuration.md#application-class) |
| **Testing Glance or agent-driven Compose UI** | [Compose integrations](frameworks/compose-integrations.md) |
| **Testing state, overlays, or lifecycle-aware UI** | [State and lifecycle](frameworks/state-lifecycle.md) |
| **Testing mixed Views, Fragments, or Compose** | [Interoperability](advanced/interoperability.md), [AndroidX Test](core/test-suite-structure.md#androidx-test) |

### Refactoring and maintenance

| Activity | References |
| --- | --- |
| **Refactoring repeated actions, setup, or test data** | [Screen helpers](core/screen-helpers.md), [fixtures and hooks](core/fixtures-hooks.md), [test data](core/test-data.md) |
| **Replacing brittle finders or sleeps** | [Finders](core/semantics-finders.md), [synchronization](core/synchronization.md) |
| **Migrating Compose testing v1 to v2** | [V2 APIs](core/test-suite-structure.md#v2-apis), [coroutines](testing-patterns/coroutines.md), [Compose test environment](core/configuration.md#compose-test-environment) |
| **Moving a device test to Robolectric** | [Test architecture](architecture/test-architecture.md), [Robolectric setup](core/test-suite-structure.md#running-on-robolectric), [configuration](core/configuration.md) |
| **Reviewing test organization and isolation** | [Test suite structure](core/test-suite-structure.md), [screen helpers](core/screen-helpers.md), [flaky tests](debugging/flaky-tests.md) |

### Infrastructure and configuration

| Activity | References |
| --- | --- |
| **Configuring Gradle, Android resources, SDKs, or JDK** | [Configuration](core/configuration.md), [projects and dependencies](core/projects-dependencies.md) |
| **Planning suite setup and teardown** | [Global setup](core/global-setup.md) |
| **Configuring an experimental AGP test suite** | [AGP unit test suites](core/configuration.md#experimental-agp-unit-test-suites), [execution](infrastructure-ci-cd/test-execution.md#run-experimental-agp-unit-test-suites) |
| **Setting up CI, mirrors, or offline SDK dependencies** | [CI/CD](infrastructure-ci-cd/ci-cd.md) |
| **Setting up GitHub Actions** | [GitHub Actions](infrastructure-ci-cd/github-actions.md) |
| **Setting up GitLab CI** | [GitLab](infrastructure-ci-cd/gitlab.md) |
| **Setting up Jenkins, CircleCI, or Azure Pipelines** | [Other CI providers](infrastructure-ci-cd/other-providers.md) |
| **Running in a container** | [Containers](infrastructure-ci-cd/docker.md) |
| **Filtering by variant, class, method, category, or SDK** | [Test execution](infrastructure-ci-cd/test-execution.md), [test tags](core/test-tags.md), [SDK levels](core/configuration.md#sdk-level) |
| **Configuring parallel runs and CI partitions** | [Parallel execution](infrastructure-ci-cd/parallel-sharding.md) |
| **Improving test-suite throughput** | [Suite performance](infrastructure-ci-cd/performance.md), [test suite structure](core/test-suite-structure.md) |
| **Collecting reports and diagnostics** | [Reporting](infrastructure-ci-cd/reporting.md) |
| **Generating code coverage** | [Test coverage](infrastructure-ci-cd/test-coverage.md) |

### Advanced patterns

| Activity | References |
| --- | --- |
| **Replacing transport responses, GraphQL operations, or browser HAR fixtures** | [Network doubles](advanced/network-advanced.md), [GraphQL testing](testing-patterns/graphql-testing.md) |
| **Faking OAuth, payment, email, SMS, or analytics integrations** | [Third-party integrations](advanced/third-party.md) |
| **Controlling frame time, wall time, or coroutine scheduling** | [Clock control](advanced/clock-control.md), [coroutines](testing-patterns/coroutines.md) |
| **Waiting for external work or registering idling resources** | [Synchronization](core/synchronization.md) |
| **Configuring looper, graphics, SQLite, or shadows** | [Runtime modes](core/runtime-modes.md), [test doubles](architecture/test-doubles.md#custom-shadows) |
| **Testing startup, frame timing, or Web Vitals for embedded content** | [App performance testing](testing-patterns/performance-testing.md) |
| **Using official snapshot tools** | [Compose Preview Screenshot Testing](testing-patterns/visual-regression.md#compose-preview-screenshot-testing) |
| **Recording steps, skipping, or adding categories** | [Annotations](core/annotations.md), [test tags](core/test-tags.md) |

## Quick decision tree

```text
What are you doing?
│
├─ Writing a new test?
│  ├─ UI journey: read core/test-suite-structure.md, core/semantics-finders.md, core/assertions-actions.md
│  ├─ Isolated composable: read testing-patterns/component-testing.md
│  ├─ REST or GraphQL: read testing-patterns/api-testing.md or testing-patterns/graphql-testing.md
│  ├─ Screenshot or custom drawing: read testing-patterns/visual-regression.md or testing-patterns/canvas-drawing.md
│  ├─ Accessibility: read testing-patterns/accessibility.md
│  ├─ Responsive layout or RTL: read advanced/device-configuration.md or testing-patterns/i18n.md
│  └─ Form or drag interaction: read testing-patterns/forms-validation.md or testing-patterns/drag-drop.md
│
├─ Testing a specific feature?
│  ├─ Document or transfer: read testing-patterns/file-operations.md or testing-patterns/file-upload-download.md
│  ├─ Time, animation, or restoration: read advanced/clock-control.md, testing-patterns/animations.md or testing-patterns/state-restoration.md
│  ├─ Real-time update or concurrent role: read android-apis/realtime.md or advanced/multi-user.md
│  ├─ Platform service or OS-owned UI: read android-apis/platform-services.md or android-apis/system-ui.md
│  ├─ External activity or third party: read advanced/multi-context.md or advanced/third-party.md
│  ├─ WebView or iframe: read android-apis/webview.md
│  ├─ Offline work or PWA boundary: read android-apis/background-work.md
│  └─ Security or performance: read testing-patterns/security-testing.md or testing-patterns/performance-testing.md
│
├─ Choosing test architecture?
│  ├─ Reuse: read architecture/helpers-vs-fixtures.md
│  ├─ Test layer: read architecture/test-architecture.md
│  ├─ Mock or real dependency: read architecture/test-doubles.md
│  └─ Suite organization: read core/test-suite-structure.md
│
├─ Using a framework integration?
│  ├─ Navigation or lifecycle: read frameworks/navigation.md or frameworks/state-lifecycle.md
│  ├─ Hilt, Glance, or A2UI: read frameworks/compose-integrations.md
│  ├─ Android View or Espresso: read advanced/interoperability.md
│  └─ Installed app, Electron, or extension boundary: read testing-patterns/platform-boundaries.md
│
├─ Testing authentication?
│  ├─ Account or session: read advanced/authentication.md
│  └─ Recovery, MFA, or expiration: read advanced/authentication-flows.md
│
├─ Debugging a failure?
│  ├─ Flake or isolation: read debugging/flaky-tests.md, core/fixtures-hooks.md
│  ├─ Missing or ambiguous node: read core/semantics-finders.md, debugging/debugging.md
│  ├─ Await, clock, or scheduler: read core/synchronization.md, testing-patterns/coroutines.md or core/runtime-modes.md
│  ├─ Parallel-only failure: read infrastructure-ci-cd/parallel-sharding.md
│  └─ Logs, exception, or evidence: read debugging/logging.md, debugging/debugging.md
│
├─ Testing an error scenario?
│  ├─ Error, loading, or offline state: read debugging/error-testing.md
│  ├─ Transport failure: read advanced/network-advanced.md
│  ├─ Offline retry or work: read android-apis/background-work.md
│  └─ Validation: read testing-patterns/forms-validation.md
│
├─ Refactoring?
│  ├─ Reuse operations, setup, or data: read core/screen-helpers.md, core/fixtures-hooks.md or core/test-data.md
│  ├─ Brittle finder: read core/semantics-finders.md
│  └─ Migrate runner or API: read core/test-suite-structure.md, core/configuration.md
│
├─ Setting up infrastructure?
│  ├─ CI baseline or provider: read infrastructure-ci-cd/ci-cd.md, infrastructure-ci-cd/github-actions.md, infrastructure-ci-cd/gitlab.md or infrastructure-ci-cd/other-providers.md
│  ├─ Container: read infrastructure-ci-cd/docker.md
│  ├─ Parallelism or throughput: read infrastructure-ci-cd/parallel-sharding.md or infrastructure-ci-cd/performance.md
│  ├─ Reports or coverage: read infrastructure-ci-cd/reporting.md or infrastructure-ci-cd/test-coverage.md
│  └─ Build setup, dependencies, or teardown: read core/configuration.md, core/projects-dependencies.md or core/global-setup.md
│
└─ Organizing or running a subset?
   ├─ Skip conditions or test steps: read core/annotations.md
   ├─ Groups and PR versus nightly runs: read core/test-tags.md, infrastructure-ci-cd/ci-cd.md
   └─ Variant, class, method, or SDK: read infrastructure-ci-cd/test-execution.md, core/configuration.md
```

## Official documentation

Use the cited docs to check API versions and runner support. For topics beyond the references, consult the official guides, API docs, or release notes.

- [Compose testing guide](https://developer.android.com/develop/ui/compose/testing) and [testing cheatsheet](https://developer.android.com/develop/ui/compose/testing/testing-cheatsheet)
- [Compose UI test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [v2 test functions](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/v2/package-summary), and [v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)
- [Compose UI release notes](https://developer.android.com/jetpack/androidx/releases/compose-ui)
- [Android's Robolectric guide](https://developer.android.com/training/testing/local-tests/robolectric), [Robolectric documentation](https://robolectric.org/), and [compatibility table](https://robolectric.org/compatibility_table/)
- [Android test commands](https://developer.android.com/studio/test/command-line) and [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

## Gradle verification

Select the [test task and filters](infrastructure-ci-cd/test-execution.md#run-local-tests) for the real module and variant. For an app module named `app` with a `debug` variant, the local task is `./gradlew :app:testDebugUnitTest`. Use a device task when host-side execution cannot establish the required behavior.

Use the [test report](infrastructure-ci-cd/test-execution.md#test-reports) to confirm the intended cases executed and capture their results. If the procedure calls for repeated execution, [force the selected test task to run](infrastructure-ci-cd/test-execution.md#force-tests-to-run). Use [semantics, clocks, logs, and other diagnostics](debugging/debugging.md) to investigate failures.
