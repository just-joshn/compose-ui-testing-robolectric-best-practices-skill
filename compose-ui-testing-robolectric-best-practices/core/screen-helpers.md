# Screen Helpers

## Table of Contents

1. [Encapsulate interactions](#encapsulate-interactions)
2. [Compose helpers and navigation](#compose-helpers-and-navigation)
3. [Related References](#related-references)
4. [Sources](#sources)

## Encapsulate interactions

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose testing](https://developer.android.com/develop/ui/compose/testing)

A screen helper is a small test-only wrapper around a semantics provider, not a browser page or a retained Activity. It centralizes meaningful finders and actions while the test states the outcome. Create one per test; split reusable dialogs and navigation bars into component helpers rather than building a large inheritance hierarchy. Prefer semantic text, content descriptions, roles and stable tags over positional indexes. Use unmerged semantics only when the behavior really needs it.

The following is a JUnit 4 Compose test helper using the Compose UI test API. Assumes the screen exposes an editable node tagged `email` and a button labeled `Continue`; import the installed version's v2 `createComposeRule` (1.11.0-alpha03 or newer) in the test class.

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

After `setContent`, call `LoginScreen(rule).enterEmail(...)`, then `continueLogin()`, and assert the specific success or error node in the test. Do not cache fetched semantics nodes across recomposition; interactions should resolve against the current tree. A helper factory can be a function if a class adds no value.

## Compose helpers and navigation

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Navigation testing](https://developer.android.com/guide/navigation/testing/compose)

Compose a dashboard helper from independently scoped toolbar and dialog helpers when several screens reuse those controls. A method may return a new helper after a navigation action, but the caller must still assert the destination or navigation callback; returning an object does not prove navigation occurred. Keep assertions visible in tests except for a focused reusable invariant, and avoid hiding long flows, fixed delays, or test data in helpers. Test actual Navigation integration with its testing support; a callback fake proves only the app's request.

## Related References

- [Semantics & Finders](semantics-finders.md)
- [Fixtures & Hooks](fixtures-hooks.md)
- [Assertions & Actions](assertions-actions.md)

## Sources

- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/guide/navigation/testing/compose
