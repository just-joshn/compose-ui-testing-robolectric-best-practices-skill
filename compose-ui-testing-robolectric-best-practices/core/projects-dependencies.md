# Projects & Dependencies

## Table of Contents

1. [Build and test matrix](#build-and-test-matrix)
2. [Setup dependencies](#setup-dependencies)
3. [Selection and configuration](#selection-and-configuration)
4. [Related References](#related-references)
5. [Sources](#sources)

## Build and test matrix

Sources: [Android build variants](https://developer.android.com/build/build-variants), [Robolectric configuration](https://robolectric.org/configuring/), [Android test commands](https://developer.android.com/studio/test/command-line)

Playwright projects are not Gradle projects: select an Android module and build variant, a local test task, and Robolectric SDK/qualifiers deliberately. Model representative API levels, locales, and screen sizes with `@Config` or package configuration; this simulates resources and framework behavior, not a browser matrix or physical device. Use instrumented device tests for system UI and platform/provider behavior that Robolectric cannot validate. Separate component, app-flow, backend integration, and screenshot suites according to their real boundaries.

## Setup dependencies

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Use a task dependency only for an actual run-scoped prerequisite, for example a disposable service prepared for a dedicated integration test task. `dependsOn` schedules the prerequisite; `mustRunAfter` does not. A failed prerequisite prevents its dependent task from running. Finalizers are not a replacement for cleanup of partially failed provisioning; handle both paths and limit cleanup to resources owned by the run. Multiple independent setup tasks can be dependencies, while chains should express real dependencies rather than ordering test methods.

Inject separate user/admin fake sessions into each host test instead of duplicating browser storage-state projects. A test needing both roles creates both independently. For real credentials or seed data, use isolated test infrastructure and CI secrets; never check credentials into the repository.

## Selection and configuration

Sources: [Gradle test filtering](https://docs.gradle.org/current/userguide/java_testing.html), [Android build variants](https://developer.android.com/build/build-variants)

Run a local variant with `./gradlew :app:testDebugUnitTest` and select a class with `--tests 'example.LoginTest'`; adapt module and variant to the project. Use categories only with compatible runner filtering. Share build settings through existing conventions, but make differences in SDK, resources, and environment explicit in test names or reports. A CI matrix may run smoke on changes and a broader device/SDK matrix later. Do not silently omit a required target, rely on a hardcoded staging endpoint, or assume a Gradle task's label proves what was executed. Inspect test counts and reports.

## Related References

- [Global Setup & Teardown](global-setup.md)
- [Fixtures & Hooks](fixtures-hooks.md)
- [Test Tags](test-tags.md)
- [Configuration](configuration.md)

## Sources

- https://developer.android.com/build/build-variants
- https://robolectric.org/configuring/
- https://developer.android.com/studio/test/command-line
- https://docs.gradle.org/current/userguide/controlling_task_execution.html
- https://docs.gradle.org/current/userguide/java_testing.html
