# Form Testing Patterns

## Table of Contents

1. [Inputs and validation](#inputs-and-validation)
2. [Dynamic and asynchronous flows](#dynamic-and-asynchronous-flows)
3. [Validation and correction fixture](#validation-and-correction-fixture)
4. [Related References](#related-references)
5. [Sources](#sources)

## Inputs and validation

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose text input](https://developer.android.com/develop/ui/compose/text/user-input), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics)

Find fields by their accessible label or a stable test tag, then use `performTextInput`, `performTextClearance`, and `performClick`; assert displayed values and enabled or checked state through semantics. Text input appends, so clear first when replacing. A click toggles a checkbox: assert its initial state before clicking rather than assuming an idempotent check operation. For dropdowns, open the actual menu and select a labeled option; date pickers require their own interaction rather than HTML input APIs.

Test empty required fields, invalid format, boundary values and valid correction separately. Assert the error appears at the intended trigger (typing, focus loss, or submit), clears when corrected, and invalid submission does not invoke the callback. Include accessible error semantics, not just color. For reset, assert each default, including switches and selection, and exercise both confirm and cancel on a dirty-form dialog.

## Dynamic and asynchronous flows

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android testing fundamentals](https://developer.android.com/training/testing/fundamentals/test-doubles)

- For autocomplete, provide controlled suggestions, type a query, wait for observable results, select one, and assert the value and dependent fields. Test no results, dismissal and custom input if supported; key-event-specific behavior needs keyboard input rather than assuming text injection sends individual hardware keys.
- Toggle conditional fields on and off; verify whether their data is retained or discarded according to the product contract. Exercise dependent selections and the empty/loading cases.
- For a wizard, assert each step, validation preventing Next, Back preserving entered values, confirmation and final submission. Test restoration separately if promised.
- Hold a fake repository response pending to assert loading and disabled submit, then complete with success or validation error and assert the UI and callback payload. A fake proves the UI's handling of a modeled response, not server validation or persistence; cover those with an integration test against the real service.
- Avoid sleeps and direct state mutation as substitutes for user input. If an error does not appear, check its validation trigger, focus, merged semantics tree and asynchronous idleness.

## Validation and correction fixture

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose text input](https://developer.android.com/develop/ui/compose/text/user-input), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This JUnit 4 fixture uses Material 3 and the v2 Compose rule. The simple format rule illustrates the form's UI behavior. Use the app's own validator for its full email requirements.

```kotlin
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class FormTest {
    @get:Rule val rule = createComposeRule()

    @Test fun invalidThenCorrectedAndReset() {
        val submissions = mutableListOf<String>()
        rule.setContent {
            var email by remember { mutableStateOf("") }
            var attempted by remember { mutableStateOf(false) }
            val valid = email.contains("@") && !email.endsWith("@")
            Column {
                TextField(email, { email = it }, Modifier.testTag("email"),
                    label = { Text("Email") }, isError = attempted && !valid)
                if (attempted && !valid) Text("Enter a valid email")
                Button(onClick = {
                    attempted = true
                    if (valid) submissions.add(email)
                }) { Text("Submit") }
                Button(onClick = { email = ""; attempted = false }) { Text("Reset") }
            }
        }
        rule.onNodeWithText("Submit").performClick()
        rule.onNodeWithText("Enter a valid email").assertIsDisplayed()
        rule.runOnIdle { assertEquals(emptyList<String>(), submissions) }
        rule.onNodeWithTag("email").performTextInput("missing@")
        rule.onNodeWithText("Enter a valid email").assertIsDisplayed()
        rule.onNodeWithTag("email").performTextClearance()
        rule.onNodeWithTag("email").performTextInput("a@example.com")
        rule.onNodeWithText("Enter a valid email").assertDoesNotExist()
        rule.onNodeWithText("Submit").performClick()
        rule.runOnIdle { assertEquals(listOf("a@example.com"), submissions) }
        rule.onNodeWithText("Reset").performClick()
        rule.onNodeWithTag("email").performTextInput("new")
        rule.onNodeWithTag("email").assert(
            SemanticsMatcher.expectValue(
                androidx.compose.ui.semantics.SemanticsProperties.EditableText,
                androidx.compose.ui.text.AnnotatedString("new")
            )
        )
    }
}
```

Test a checkbox with `assertIsOff()` before clicking, then `assertIsOn()`; unlike a check operation, a click toggles. For an autocomplete or wizard, use the same pattern with a named fake suggestion source and observable step text: select the suggestion, assert dependent fields, navigate back and verify retained data. A deferred fake response can hold loading open before completion; direct callback invocation bypasses the form.

For a real wizard, the following **test body contract** assumes the app fixture has a tagged `name` field and the displayed English labels shown. Put it in a separate test after setting the wizard content; import `androidx.compose.ui.test.*`. The names are fixture semantics, not framework APIs.

```kotlin
rule.onNodeWithText("Next").performClick()
rule.onNodeWithText("Name is required").assertIsDisplayed()
rule.onNodeWithText("Guest details").assertIsDisplayed()
rule.onNodeWithTag("name").performTextInput("Ada")
rule.onNodeWithText("Next").performClick()
rule.onNodeWithText("Room selection").assertIsDisplayed()
rule.onNodeWithText("Previous").performClick()
rule.onNodeWithTag("name").assertTextContains("Ada")
rule.onNodeWithText("Next").performClick()
rule.onNodeWithText("Room selection").assertIsDisplayed()
```

Add separate tests for selecting the date and room, submitting confirmation, rejected response, and reset confirmation. The assertion before correction catches implementations that navigate despite validation errors.

## Related References

- [Component Testing](component-testing.md)
- [Accessibility Testing](accessibility.md)
- [Assertions & Actions](../core/assertions-actions.md)
- [Synchronization & Waiting](../core/synchronization.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/text/user-input
- https://developer.android.com/develop/ui/compose/accessibility/semantics
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/training/testing/fundamentals/test-doubles
