# Global setup & teardown

## Table of Contents

1. [Choose the lifetime](#choose-the-lifetime)
2. [Provisioning safely](#provisioning-safely)
3. [Database and parallelism](#database-and-parallelism)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choose the lifetime

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Create fake data per test and clean it up with a rule. Use class setup only for immutable or partitioned resources shared by that class. Use a Gradle task or CI job to provision shared integration services before tests run. Scope resources to each run and make setup safe to repeat if another fork or job also provisions them.

Declare prerequisites with `dependsOn`. `mustRunAfter` only orders scheduled tasks. Gradle runs a `finalizedBy` task if the task it finalizes fails or is up-to-date. It cannot guarantee cleanup after process termination, when the task never runs, or when setup fails before recording ownership. Clean partial allocations in setup and define when to remove stale resources. Delete only resources the test run owns.

## Provisioning safely

Sources: [Gradle task execution](https://docs.gradle.org/current/userguide/controlling_task_execution.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Provision a dedicated integration service and pass its endpoint through test configuration. Validate the endpoint and set a deadline for readiness. On timeout, report which dependency never became ready. Track the processes and containers the run started. Clean up any external database records and accounts separately. Use CI secrets for credentials and keep them out of logs.

Inject a fake session per UI test. Use authorized service or device tests for authentication, connectivity, and provider behavior.

## Database and parallelism

Sources: [Room database testing](https://developer.android.com/training/data-storage/room/testing-db), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Run migrations against a disposable database at the appropriate integration layer; validate Room migrations with the documented migration testing utilities. If using a snapshot, bind it to a schema version, keep it free of personal data, and restore only to an isolated test database. Use run-, fork-, and test-scoped namespaces for parallel writes; `org.gradle.test.worker` is unique per process, not across builds. Do not share one mutable user or assume rollback spans separate connections.

## Related References

- [Fixtures & hooks](fixtures-hooks.md)
- [Projects & dependencies](projects-dependencies.md)
- [Test data factories & generators](test-data.md)

## Sources

- https://docs.gradle.org/current/userguide/controlling_task_execution.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/data-storage/room/testing-db
