# Fixtures & Hooks

## Table of Contents

1. [Choosing a scope](#choosing-a-scope)
2. [Resource lifecycle](#resource-lifecycle)
3. [Authentication and databases](#authentication-and-databases)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choosing a scope

Sources: [JUnit rules](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Compose's test rule owns the UI environment, not an isolated browser, HTTP client, or backend. Construct fresh fakes and immutable input for each test; inject them before content is created. JUnit `@Before`/`@After` are per test, `@BeforeClass`/`@AfterClass` are per class, not per Gradle invocation or worker. A JUnit rule can wrap setup and teardown; unlike Playwright fixtures it is not automatically lazy. Use explicit construction or a small factory for optional resources. Avoid sharing an Activity, mutable fake, or account between tests.

For expensive shared resources, isolate mutable records per test or process. Gradle's `org.gradle.test.worker` identifies a fork, not an entire CI run; combine it with a run ID and a test-specific identifier when jobs can overlap. Cleanup only resources owned by that run.

## Resource lifecycle

Sources: [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html), [JUnit RuleChain](https://junit.org/junit4/javadoc/4.13/org/junit/rules/RuleChain.html)

For JUnit 4.13.2, this complete per-test fixture uses `TemporaryFolder` and demonstrates cleanup without an external service:

```kotlin
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder

class ExportTest {
    @get:Rule val temporaryFolder = TemporaryFolder()

    @Test fun createsExport() {
        val export = temporaryFolder.newFile("export.txt")
        export.writeText("ready")
        assertTrue(export.readText().contains("ready"))
    }
}
```

When setup can partially fail, clean partial allocations in setup itself: `ExternalResource.after()` is not called if `before()` throws. Order dependent rules explicitly with `RuleChain` or supported JUnit rule ordering: install dependencies before an Activity launches, and release them after it closes. Never rely on unspecified field ordering. For failure diagnostics, use an appropriate rule or test listener; avoid logging secrets.

## Authentication and databases

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Room database testing](https://developer.android.com/training/data-storage/room/testing-db)

Inject separate fake signed-in user and admin sessions into fresh UI tests; exercise login UI independently. This checks app presentation and authorization decisions, not real identity-provider authentication or backend access control. Verify those through an authorized integration environment and device flows where appropriate; do not commit tokens or session files.

For Room, use an in-memory database where appropriate and close it after each test; use the documented device migration tests when validating migrations. A transaction rollback isolates writes only if all relevant application operations use that same transaction and connection: a separate process or connection may not see uncommitted data. Otherwise use a dedicated test database or run-scoped records and explicit cleanup.

## Related References

- [Test Data Factories & Generators](test-data.md)
- [Global Setup & Teardown](global-setup.md)
- [Screen Helpers](screen-helpers.md)

## Sources

- https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html
- https://junit.org/junit4/javadoc/4.13/org/junit/rules/RuleChain.html
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/data-storage/room/testing-db
- https://docs.gradle.org/current/userguide/java_testing.html
