# Test annotations & organization

## Table of Contents

1. [Skip and known failures](#skip-and-known-failures)
2. [Timeouts and steps](#timeouts-and-steps)
3. [Metadata and conditions](#metadata-and-conditions)
4. [Related References](#related-references)
5. [Sources](#sources)

## Skip and known failures

Sources: [JUnit Ignore](https://junit.org/junit4/javadoc/4.13/org/junit/Ignore.html), [JUnit Assume](https://junit.org/junit4/javadoc/4.13/org/junit/Assume.html), [JUnit Test](https://junit.org/junit4/javadoc/4.13/org/junit/Test.html)

Use `@Ignore("reason and issue")` to skip a class or method. Put `Assume.assumeTrue` before side effects when the test has a precondition. Runners may report an unmet assumption differently. JUnit 4's `@Test(expected = ...)` checks for an exception. It cannot invert the result of a test for a known bug. Keep that test in a non-blocking job or temporarily ignore it with an issue link.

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

JUnit runs a method annotated with `@Test(timeout = ...)` on a separate thread, which may conflict with UI threading and rules. Use bounded `waitUntil` for external conditions and the Compose clock for frames. Diagnose stuck idleness before changing timeouts. Split a long test into named helpers or focused tests. JUnit does not report helper calls as nested steps.

## Metadata and conditions

Sources: [JUnit categories](https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html), [Robolectric configuration](https://robolectric.org/configuring/)

Use categories to select tests and project metadata for owners and issue links. A custom annotation needs reporter support to appear in results. Set the simulated SDK and resource qualifiers with `@Config`. Use conditional skips only when a test does not apply to the environment. Inspect reports for skips and remove obsolete ignores.

## Related References

- [Test tags](test-tags.md)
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
