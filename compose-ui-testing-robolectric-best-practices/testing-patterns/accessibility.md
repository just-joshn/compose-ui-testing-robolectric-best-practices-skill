# Accessibility Testing

## Table of Contents

1. [Manual and Automated Testing](#manual-and-automated-testing)
2. [Semantics](#semantics)
3. [Accessibility Checks (Device Tests)](#accessibility-checks-device-tests)
4. [Focus Navigation Tests](#focus-navigation-tests)
5. [Input Mode](#input-mode)
6. [Coverage across flows](#coverage-across-flows)
7. [Semantic state fixture](#semantic-state-fixture)
8. [Related References](#related-references)
9. [Sources](#sources)

## Manual and Automated Testing

An essential way of testing accessibility is a form of manual testing: by turning accessibility services, like TalkBack or Switch Access, on, and checking if everything works as expected.

In conjunction with manual verification, you should also use automated testing to flag any potential issues that could impact user experience as you make continual changes to your app.

Existing Compose testing APIs allow you to write automated tests that interact with semantic elements and to assert the properties defined in your UI.

## Semantics

The semantics framework is primarily used for accessibility, so tests take advantage of the information exposed by semantics about the UI hierarchy. Developers decide what and how much to expose.

For example, given a button like this that consists of an icon and a text element, the default semantics tree only contains the text label "Like". This is because some composables, such as `Text`, already expose some properties to the semantics tree. You can add properties to the semantics tree by using a `Modifier`.

```kotlin
MyButton(
    modifier = Modifier.semantics { contentDescription = "Add to favorites" }
)
```

## Accessibility Checks (Device Tests)

### Enable the Checks

For automated accessibility testing, you can also use the Accessibility Test Framework—the same underlying framework that powers Accessibility Scanner and accessibility checks in Espresso—to perform some accessibility-related checks automatically, starting with Compose 1.8.0.

To enable the checks, add the `ui-test-junit4-accessibility` dependency, call `enableAccessibilityChecks()` in the `AndroidComposeTestRule`, and trigger an action or `tryPerformAccessibilityChecks`:

```kotlin
@Rule
@JvmField
val composeTestRule = createAndroidComposeRule<ComponentActivity>()

@Test
fun noAccessibilityLabel() {
    composeTestRule.setContent {
        Box(
            modifier = Modifier
                .size(50.dp, 50.dp)
                .background(color = Color.Gray)
                .clickable { }
                .semantics {
                    contentDescription = ""
                }
        )
    }

    composeTestRule.enableAccessibilityChecks()

    // Any action (such as performClick) will perform accessibility checks too:
    composeTestRule.onRoot().tryPerformAccessibilityChecks()
}
```

This specific test fails with an exception and a message that the item may not have a label readable by accessibility services.

Other available checks look for accessibility issues with color contrast, small touch target size, or elements' traversal order.

### Requirements and Limits

#### `enableAccessibilityChecks`

Enables accessibility checks that will be run before every action that is expected to change the UI.

This requires API 34+ (Android U), and currently does not work on Robolectric.

Enabling accessibility checks is currently only supported for `AndroidComposeTestRule`.

If you have a custom `ComposeTestRule` implementation that delegates to `AndroidComposeTestRule`, make sure to call this function on the `AndroidComposeTestRule` instead.

### Run and Disable the Checks

```kotlin
// Enable accessibility checks with default configuration:
composeTestRule.enableAccessibilityChecks()

// Accessibility checks are run automatically when performing an action:
composeTestRule.onNodeWithText("Submit").performClick()

// You can also manually run accessibility checks:
composeTestRule.onRoot().tryPerformAccessibilityChecks()

// When disabling accessibility checks..
composeTestRule.disableAccessibilityChecks()

// .. they no longer run when performing an action:
composeTestRule.onNodeWithTag("list").performScrollToIndex(15)
```

### Configure the AccessibilityValidator

If you're mixing Views with Compose and you're already using an `AccessibilityValidator`, or you need to configure one, you can set it in the rule:

```kotlin
// Optionally, set AccessibilityValidator manually
val accessibilityValidator = AccessibilityValidator()
    .setThrowExceptionFor(
        AccessibilityCheckResult.AccessibilityCheckResultType.WARNING
    )

composeTestRule.enableAccessibilityChecks(accessibilityValidator)

composeTestRule.onRoot().tryPerformAccessibilityChecks()
```

### Share the Configuration with Espresso

If you have a hybrid application with both Compose and Views, and you use both Compose Test and Espresso, then you should set up accessibility checks in both frameworks and share the configuration in the following way:

```kotlin
// Enable accessibility checks in both Espresso and Compose, and share the configuration
val accessibilityValidator = AccessibilityChecks.enable()
androidComposeTestRule.enableAccessibilityChecks(accessibilityValidator)
```

In combination with manual testing, automated tests using both Compose APIs as well as the Accessibility Test Framework can help you detect possible problems early on in the development process.

## Focus Navigation Tests

Automating focus navigation tests ensures your app delivers a consistent and predictable user experience across hardware keyboards, D-pads, and accessibility tools. Compose provides built-in testing APIs to simulate key input and verify focus states.

### Set Up Focus Tests

By default, Compose testing environments initialize in touch mode. To configure whether your test environment starts in touch mode or keyboard mode, see the [default input mode configuration](#input-mode).

### Verify Focus Targets

You can verify whether a UI element can receive focus by performing a click or requesting focus, and then asserting its state using `assertIsFocused()` and `assertIsNotFocused()`.

#### `requestFocus`

Requests the focus system to give focus to this node by invoking the `RequestFocus` semantics action.

```kotlin
// Ensure your node is within the focus path (otherwise, you won't get the event).
composeTestRule.onNodeWithTag("myComponent").requestFocus()
```

### One-Dimensional Focus Traversal

Simulate Tab and Shift+Tab key presses using `performKeyInput` to verify that focus advances through the UI in appearance order. As a best practice, verify both forward navigation (`Key.Tab`) and reverse navigation (`Key.Tab` with `Key.ShiftLeft` held down) to ensure two-way traversal integrity:

```kotlin
@Test
fun tabKey_navigatesInAppearanceOrder() {
    composeTestRule.setContent {
        AppTheme {
            CardListScreen()
        }
    }

    val firstCard = composeTestRule.onNodeWithTag("card_1")
    val secondCard = composeTestRule.onNodeWithTag("card_2")
    val thirdCard = composeTestRule.onNodeWithTag("card_3")

    firstCard.performClick()
    firstCard.assertIsFocused()

    // Press Tab -> Moves to second card
    firstCard.performKeyInput {
        pressKey(Key.Tab)
    }
    secondCard.assertIsFocused()
    firstCard.assertIsNotFocused()

    // Press Tab -> Moves to third card
    secondCard.performKeyInput {
        pressKey(Key.Tab)
    }
    thirdCard.assertIsFocused()

    // Press Shift + Tab -> Moves backward to second card
    thirdCard.performKeyInput {
        withKeyDown(Key.ShiftLeft) {
            pressKey(Key.Tab)
        }
    }
    secondCard.assertIsFocused()
}
```

### Two-Dimensional Directional Traversal

Simulate arrow keys or D-pad directional keys using `Key.DirectionDown`, `Key.DirectionUp`, `Key.DirectionRight`, and `Key.DirectionLeft`.

### Text Field Focus Behavior

Verify that single-line text fields advance focus on Tab, while multi-line text fields retain focus:

```kotlin
@Test
fun textField_handlesTabAccordingToLineLimits() {
    composeTestRule.setContent {
        AppTheme {
            FormScreen()
        }
    }

    val singleLineNode = composeTestRule.onNodeWithTag("single_line_field")
    val multiLineNode = composeTestRule.onNodeWithTag("multi_line_field")
    val submitButtonNode = composeTestRule.onNodeWithTag("submit_button")

    // Single-line field advances focus on Tab
    singleLineNode.performClick()
    singleLineNode.assertIsFocused()
    singleLineNode.performKeyInput { pressKey(Key.Tab) }
    multiLineNode.assertIsFocused()

    // Multi-line field keeps focus and inserts '\t'
    multiLineNode.performKeyInput { pressKey(Key.Tab) }
    multiLineNode.assertIsFocused()
    submitButtonNode.assertIsNotFocused()

    // Shift + Tab escapes multi-line field to previous target
    multiLineNode.performKeyInput {
        withKeyDown(Key.ShiftLeft) { pressKey(Key.Tab) }
    }
    singleLineNode.assertIsFocused()
}
```

## Input Mode

The `ComposeUiTestConfig` class is included, starting in version 1.13, in the `junit4` and `ui-test` parts of the `androidx.compose.ui` AndroidX artifact (`androidx.compose.ui:ui-test-junit4:1.13.0-alpha01+` and `androidx.compose.ui:ui-test:1.13.0-alpha01+`).

Tests can fail during migration if they rely on non-touch input modes configured through instrumentation APIs before the test starts. Within the setup functions for tests, the system enforces `InputMode.Touch` by default at the start of each test for more determinism and to prevent state leakage, overriding ambient device state and pre-test setup.

### Set the Input Mode for a Test Class

To resolve this, specify the required input mode in `ComposeUiTestConfig`:

```kotlin
class FocusTest {
    @get:Rule
    val rule = createComposeRule(
        config = ComposeUiTestConfig(inputMode = InputMode.Keyboard)
    )

    @Test
    fun testFocus() {}
}
```

### Set the Input Mode per Test

To configure the input mode for individual test cases instead of the entire test class, pass `ComposeUiTestConfig` to `runComposeUiTest`:

```kotlin
class FocusTest {
    @Test
    fun testTouchMode() = runComposeUiTest {
        // Runs with the default InputMode.Touch
    }

    @Test
    fun testKeyboardMode() = runComposeUiTest(
        ComposeUiTestConfig(inputMode = InputMode.Keyboard)
    ) {
        // Runs with InputMode.Keyboard
    }
}
```

## Coverage across flows

Sources: [Compose accessibility testing](https://developer.android.com/develop/ui/compose/accessibility/testing), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics), [Focus testing](https://developer.android.com/develop/ui/compose/touch-input/focus/testing-focus)

Check critical screens and states, not just the first screen. Assert meaningful labels, roles, toggle and expanded state, error descriptions and live-region semantics where the UI provides them. A semantic live region is not proof that TalkBack actually announces the right content: verify with the service on a device. Unlike web ARIA landmarks or axe rules, Compose semantics and Android accessibility checks use Android's own model.

Exercise keyboard-only operation, forward and reverse traversal, dismissal of dialogs and restoration of focus to the trigger. If a modal promises to contain focus, traverse its controls and verify focus remains in the modal, rather than inferring focus from text. Test a shortcut immediately after launch as well as when an embedded or hosted surface has focus; host window routing requires a realistic device integration test. Check contrast and touch targets with device accessibility checks and manual inspection; assess high-contrast and reduced-motion behavior against actual supported Android settings, not browser media emulation. Record narrowly scoped known exceptions and revisit them; disabling all checks or relying only on automation leaves gaps.

## Semantic state fixture

Sources: [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This JUnit 4 test uses Material 3, Foundation, and the v2 Compose rule. It verifies the switch state and click action through semantics. Use TalkBack on a device to verify the spoken result.

```kotlin
import androidx.compose.material3.Switch
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class SemanticsTest {
    @get:Rule val rule = createComposeRule()

    @Test fun switchExposesChangingState() {
        rule.setContent {
            var checked by remember { mutableStateOf(false) }
            Switch(checked = checked, onCheckedChange = { checked = it },
                modifier = Modifier.semantics { contentDescription = "Email alerts" })
        }
        val toggle = rule.onNodeWithContentDescription("Email alerts")
        toggle.assertIsOff().performClick().assertIsOn()
        toggle.performClick().assertIsOff()
    }
}
```

For a dialog, drive open, keyboard traversal and dismiss through the actual app, asserting focus on the intended trigger afterward. A semantic state check is not evidence that the screen reader announced a live region; exercise that on device. Do not suppress all automated violations merely to make CI green.

## Related References

- [Semantics & Finders](../core/semantics-finders.md)
- [Component Testing](component-testing.md)
- [Debugging & Troubleshooting](../debugging/debugging.md)
- [Device Configuration](../advanced/device-configuration.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
- https://developer.android.com/develop/ui/compose/accessibility/testing
- https://developer.android.com/develop/ui/compose/accessibility/semantics
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing/semantics
- https://developer.android.com/develop/ui/compose/testing/migrate-v2
- https://developer.android.com/develop/ui/compose/touch-input/focus/testing-focus
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/ComposeTestRule
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/AndroidComposeTestRule
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/ComposeUiTestConfig
- https://developer.android.com/jetpack/androidx/releases/compose-ui
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/v2/package-summary
