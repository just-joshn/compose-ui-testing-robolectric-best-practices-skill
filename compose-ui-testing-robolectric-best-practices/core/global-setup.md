# Global Setup & Teardown

## Table of Contents

1. [Choose the lifetime](#choose-the-lifetime)
2. [Provisioning safely](#provisioning-safely)
3. [Database and parallelism](#database-and-parallelism)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choose the lifetime

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

There is no Compose equivalent of Playwright's single global setup hook with browser fixtures. Prefer per-test fake data and rule-managed cleanup. Use class setup only for class-scoped immutable or safely partitioned resources. A Gradle task or CI job can provision shared integration infrastructure before selected test tasks; it runs in the build process, not inside the Compose rule. A fork or another CI job can independently run setup, so design it to be idempotent and explicitly scoped.

Declare a real prerequisite with `dependsOn`; `mustRunAfter` only orders tasks already scheduled. A `finalizedBy` cleanup runs if its finalized task fails or is up-to-date, but process termination, an unscheduled task, or failure before ownership is established can still leave resources. Clean partial setup in setup's own error path and use a separate stale-resource policy. Never run broad database resets or delete resources not owned by the test run.

## Provisioning safely

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

For true integration tests, provision a dedicated test service, configure its endpoint externally, validate configuration, and use a bounded readiness check with an actionable error. Track ownership of processes or containers and tear down only what this run started. Do not hardcode or print credentials; use the CI secret mechanism. A container being discarded is not sufficient cleanup for an external database or account.

UI tests should generally inject a fake session per test rather than share a serialized real login. Real authentication, network availability and service behavior require their own authorized integration or device tests. Never present a local fake as a provider test.

## Database and parallelism

Sources: [Room database testing](https://developer.android.com/training/data-storage/room/testing-db), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Run migrations against a disposable database at the appropriate integration layer; validate Room migrations with the documented migration testing utilities. If using a snapshot, bind it to a schema version, keep it free of personal data, and restore only to an isolated test database. Use run-, fork-, and test-scoped namespaces for parallel writes; `org.gradle.test.worker` is unique per process, not across builds. Do not share one mutable user or assume rollback spans separate connections.

## Related References

- [Fixtures & Hooks](fixtures-hooks.md)
- [Projects & Dependencies](projects-dependencies.md)
- [Test Data Factories & Generators](test-data.md)

## Sources

- https://docs.gradle.org/current/userguide/controlling_task_execution.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/data-storage/room/testing-db
