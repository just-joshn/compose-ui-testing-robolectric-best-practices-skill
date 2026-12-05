# Test Annotations & Organization

## Table of Contents

1. [Skip and known failures](#skip-and-known-failures)
2. [Timeouts and steps](#timeouts-and-steps)
3. [Metadata and conditions](#metadata-and-conditions)
4. [Related References](#related-references)
5. [Sources](#sources)

## Skip and known failures

Sources: [JUnit Ignore](https://junit.org/junit4/javadoc/4.13/org/junit/Ignore.html), [JUnit Assume](https://junit.org/junit4/javadoc/4.13/org/junit/Assume.html), [JUnit Test](https://junit.org/junit4/javadoc/4.13/org/junit/Test.html)

`@Ignore("reason and issue")` skips a class or method; review it as test debt. `Assume.assumeTrue` skips when a meaningful precondition is absent; put it before side effects. Runner reporting may differ. A known broken behavior is not a successful test: JUnit 4 has no built-in equivalent of Playwright's expected-failure inversion. Track the issue and keep a failing test in an appropriate non-blocking workflow, or temporarily ignore it with a reason; do not mistake `@Test(expected = ...)` for an expected failing assertion.

This JUnit 4.13.2 example checks a fixture that is available only in the configured integration job. A missing variable skips the test. An empty fixture fails it.

```kotlin
import java.io.File
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

class EnvironmentTest {
    @Test fun exportFixtureContainsData() {
        val path = System.getenv("TEST_EXPORT_FIXTURE")
        assumeTrue("Requires the export fixture", !path.isNullOrBlank())
        assertTrue("Export is empty", File(requireNotNull(path)).readText().isNotBlank())
    }
}
```

## Timeouts and steps

Sources: [JUnit Test](https://junit.org/junit4/javadoc/4.13/org/junit/Test.html), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

JUnit `@Test(timeout = ...)` is not a Playwright slow annotation and executes the test method on a different thread; it may conflict with UI threading and rules. Prefer a bounded Compose `waitUntil` for external conditions and virtual-clock control for Compose work. Diagnose stuck idleness rather than globally increasing timeouts. Break a long journey into clearly named helper functions or tests with focused assertions; these are not automatically reported as nested Playwright steps.

## Metadata and conditions

Sources: [JUnit categories](https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html), [Robolectric configuration](https://robolectric.org/configuring/)

Use categories for supported selection and issue links or ownership in project metadata; a custom annotation alone does not create reporter output. Use `@Config` for actual Robolectric SDK or resource qualifiers rather than assuming a browser or physical device. Conditional skips are for non-applicable environments, not for suppressing intermittent failures. Inspect reports for skipped tests and regularly remove obsolete ignores.

## Related References

- [Test Tags](test-tags.md)
- [Test Suite Structure](test-suite-structure.md)
- [Synchronization & Waiting](synchronization.md)

## Sources

- https://junit.org/junit4/javadoc/4.13/org/junit/Ignore.html
- https://junit.org/junit4/javadoc/4.13/org/junit/Assume.html
- https://junit.org/junit4/javadoc/4.13/org/junit/Test.html
- https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://robolectric.org/configuring/
