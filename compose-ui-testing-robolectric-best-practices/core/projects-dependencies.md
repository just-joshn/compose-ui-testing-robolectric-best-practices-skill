# Projects & Dependencies

## Table of Contents

1. [Build and test matrix](#build-and-test-matrix)
2. [Setup dependencies](#setup-dependencies)
3. [Selection and configuration](#selection-and-configuration)
4. [Related References](#related-references)
5. [Sources](#sources)

## Build and test matrix

Sources: [Android build variants](https://developer.android.com/build/build-variants), [Robolectric configuration](https://robolectric.org/configuring/), [Android test commands](https://developer.android.com/studio/test/command-line)

Select a module, variant, local test task, and Robolectric configuration. Use `@Config` or package configuration for API levels, locales, and sizes. Run instrumented tests for system UI and provider behavior that requires a device. Keep component, app-flow, backend, and screenshot suites separate when they need different runners or dependencies.

## Setup dependencies

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Use `dependsOn` for prerequisites such as a disposable service. `mustRunAfter` orders tasks already scheduled. A failed prerequisite blocks its dependent task. Use independent setup tasks when possible, and chain them only when one depends on another. See [Global Setup & Teardown](global-setup.md) for cleanup after partial setup.

Create an independent fake session for each role in a host test. For real credentials or seed data, use isolated test infrastructure and CI secrets.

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
