# Organizing reusable Compose test code

## Table of Contents

1. [Choose the smallest abstraction](#choose-the-smallest-abstraction)
2. [Screen helpers and data builders](#screen-helpers-and-data-builders)
3. [Lifecycle fixtures](#lifecycle-fixtures)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choose the smallest abstraction

Sources: [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies), [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html)

| Need | Choose | Avoid |
| --- | --- | --- |
| Small, stateless data or assertion utility | Function receiving its inputs | A global mutable fake or a wrapper around every one-line assertion |
| Repeated multi-step screen interaction | Small screen/component helper holding the test rule | A locator-only class, or one helper for the whole app |
| Setup and cleanup of a resource | JUnit rule, `@Before`/`@After`, or `try/finally` | Cleanup hidden in a screen helper or shared singleton |

Start with finders and actions inline. Extract repeated actions by what the user does and keep the assertion in the test. Give each fixture responsibility for its own resource.

## Screen helpers and data builders

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use a JUnit 4 Compose rule and a screen with the labels in the example.

```kotlin
import androidx.compose.ui.test.junit4.ComposeTestRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput

class BookingScreen(private val rule: ComposeTestRule) {
    fun enterGuest(name: String) {
        rule.onNodeWithText("Guest name").performTextInput(name)
    }
    fun reserve() = rule.onNodeWithText("Reserve").performClick()
}

data class Member(val name: String, val email: String)
fun member(name: String = "Alex", email: String = "alex@example.test") =
    Member(name, email)
```

The test constructs `BookingScreen(rule)`, supplies app state, calls `enterGuest` and `reserve`, then asserts the confirmation with a semantic finder. For parallel tests creating real accounts, generate unique identifiers per test and remove only owned data. A static example address is suitable only for isolated in-memory data.

## Lifecycle fixtures

Sources: [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html), [Robolectric best practices](https://robolectric.org/best-practices)

Use a per-test rule or `try/finally` to stop servers, remove temporary files, unregister idling resources, and close executors. If `ExternalResource.before()` throws after allocating a resource, clean it up there. JUnit skips `after()` when `before()` fails. Set the order of dependent rules. Use a fixture to seed or delete a database and pass its fakes to the screen.

For example, create a fake repository per test; install it before launching the activity, then close its executor in teardown. A test that needs a real local service belongs in a separately configured integration suite, with isolated data and teardown. Avoid a monolithic fixture that implicitly signs in, seeds inventory and controls payments even for tests that do not need them.

## Related References

- [Test Doubles: Shadows and Mocks](test-doubles.md)
- [Test Suite Structure](../core/test-suite-structure.md)
- [Synchronization & Waiting](../core/synchronization.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/strategies
- https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://robolectric.org/best-practices
