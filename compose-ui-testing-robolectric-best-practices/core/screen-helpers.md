# Screen helpers

## Table of Contents

1. [Encapsulate interactions](#encapsulate-interactions)
2. [Compose helpers and navigation](#compose-helpers-and-navigation)
3. [Related References](#related-references)
4. [Sources](#sources)

## Encapsulate interactions

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose testing](https://developer.android.com/develop/ui/compose/testing)

A screen helper wraps a semantics provider so each test can name an action and assert its result. Create helpers per test. Give shared dialogs and navigation bars their own helpers. Prefer text, content descriptions, roles, and stable tags over positional indexes. Use the unmerged tree only when the merged tree lacks the node you need.

Use this JUnit 4 helper for an editable node tagged `email` and a button labeled `Continue`. Import the v2 `createComposeRule` in the test class with Compose UI testing 1.11.0-alpha03 or newer.

```kotlin
import androidx.compose.ui.test.SemanticsNodeInteractionsProvider
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput

class LoginScreen(private val ui: SemanticsNodeInteractionsProvider) {
    fun enterEmail(value: String) = ui.onNodeWithTag("email").performTextInput(value)
    fun continueLogin() = ui.onNodeWithText("Continue").performClick()
}
```

After `setContent`, create `val login = LoginScreen(rule)`. Call `login.enterEmail(...)` and `login.continueLogin()`, then assert the success or error node. Resolve nodes against the current tree instead of caching fetched nodes across recompositions. Use a function for an action that needs no object state.

## Compose helpers and navigation

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Navigation testing](https://developer.android.com/guide/navigation/testing/compose)

Build a screen helper from smaller helpers for controls used across screens. If a navigation action returns a destination helper, still assert the destination or callback in the test. Keep flows, assertions, and test data visible. Use Navigation's test APIs to check transitions through the graph. A callback test checks the navigation request.

## Related References

- [Semantics & Finders](semantics-finders.md)
- [Fixtures & hooks](fixtures-hooks.md)
- [Assertions & Actions](assertions-actions.md)

## Sources

- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/guide/navigation/testing/compose
