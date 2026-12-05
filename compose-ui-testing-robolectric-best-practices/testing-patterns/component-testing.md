# Component Testing

## Table of Contents

1. [Setup](#setup)
2. [Test in Isolation](#test-in-isolation)
3. [Access the Activity and Resources After Setting Your Own Content](#access-the-activity-and-resources-after-setting-your-own-content)
4. [Custom Semantics Properties](#custom-semantics-properties)
5. [Running Compose Tests on Robolectric](#running-compose-tests-on-robolectric)
6. [Best Practices](#best-practices)
7. [State, slots and dependency boundaries](#state-slots-and-dependency-boundaries)
8. [Controlled component and slot fixture](#controlled-component-and-slot-fixture)
9. [Related References](#related-references)
10. [Sources](#sources)

## Setup

First, add the following dependencies to the build.gradle file of the module containing your UI tests:

```groovy
// Test rules and transitive dependencies:
androidTestImplementation("androidx.compose.ui:ui-test-junit4:$compose_version")
// Needed for createComposeRule(), but not for createAndroidComposeRule<YourActivity>():
debugImplementation("androidx.compose.ui:ui-test-manifest:$compose_version")
```

This module includes a `ComposeTestRule` and an implementation for Android called `AndroidComposeTestRule`. Through this rule you can set Compose content or access the activity.

### Write a Test

You construct the rules using factory functions, either `createComposeRule` or, if you need access to an activity, `createAndroidComposeRule`. A typical UI test for Compose looks like this:

```kotlin
class MyComposeTest {

    @get:Rule val composeTestRule = createComposeRule()
    // use createAndroidComposeRule<YourActivity>() if you need access to
    // an activity

    @Test
    fun myTest() {
        // Start the app
        composeTestRule.setContent {
            MyAppTheme {
                MainScreen(uiState = fakeUiState, /*...*/)
            }
        }

        composeTestRule.onNodeWithText("Continue").performClick()

        composeTestRule.onNodeWithText("Welcome").assertIsDisplayed()
    }
}
```

## Test in Isolation

`ComposeTestRule` lets you start an activity displaying any composable: your full application, a single screen, or a small element.

It's also a good practice to check that your composables are correctly encapsulated and they work independently, allowing for easier and more focused UI testing.

This doesn't mean you should *only* create unit UI tests. UI tests scoping larger parts of your UI are also very important.

## Access the Activity and Resources After Setting Your Own Content

Oftentimes you need to set the content under test using `composeTestRule.setContent` and you also need to access activity resources, for example to assert that a displayed text matches a string resource. However, you can't call `setContent` on a rule created with `createAndroidComposeRule()` if the activity already calls it.

A common pattern to achieve this is to create an `AndroidComposeTestRule` using an empty activity such as `ComponentActivity`.

```kotlin
class MyComposeTest {

    @get:Rule
    val composeTestRule = createAndroidComposeRule<ComponentActivity>()

    @Test
    fun myTest() {
        // Start the app.
        composeTestRule.setContent {
            MyAppTheme {
                MainScreen(uiState = exampleUiState, /*...*/)
            }
        }
        val continueLabel = composeTestRule.activity.getString(R.string.next)
        composeTestRule.onNodeWithText(continueLabel).performClick()
    }
}
```

Note that `ComponentActivity` needs to be added to your app's `AndroidManifest.xml` file. Enable that by adding this dependency to your module:

```kotlin
debugImplementation("androidx.compose.ui:ui-test-manifest:$compose_version")
```

## Custom Semantics Properties

### Define the Property

You can create custom semantics properties to expose information to tests. To do this, define a new `SemanticsPropertyKey` and make it available using the `SemanticsPropertyReceiver`.

```kotlin
// Creates a semantics property of type Long.
val PickedDateKey = SemanticsPropertyKey<Long>("PickedDate")
var SemanticsPropertyReceiver.pickedDate by PickedDateKey
```

### Set the Property in the Modifier

Now use that property in the `semantics` modifier:

```kotlin
val datePickerValue by remember { mutableStateOf(0L) }
MyCustomDatePicker(
    modifier = Modifier.semantics { pickedDate = datePickerValue }
)
```

### Assert the Property in a Test

From tests, use `SemanticsMatcher.expectValue` to assert the value of the property:

```kotlin
composeTestRule
    .onNode(SemanticsMatcher.expectValue(PickedDateKey, 1445378400)) // 2015-10-21
    .assertExists()
```

### When to Use Custom Semantics Properties

You should only use custom Semantics properties when it's hard to match a specific item using the given finders and matchers.

Using custom Semantics properties to expose visual properties such as colors, font size or rounded corner radius is not recommended, as it can pollute production code and wrong implementations can lead to bugs that are hard to find.

## Running Compose Tests on Robolectric

### Convert an Instrumented Test

Robolectric can also run UI tests such as Espresso or Compose tests. You can convert an instrumented test to Robolectric by moving it to the `test` source set and setting up the Robolectric dependencies.

```kotlin
android {
  testOptions {
    unitTests {
      isIncludeAndroidResources = true
    }
  }
}
```

### Robolectric Versus Device Tests

You can run behavior tests on Robolectric as the fidelity needed for it is more than enough. For example, when a Compose test verifies that the UI has changed after clicking a button.

You must decide whether Robolectric's implementation is good enough for each use case, but here are some recommendations:

- Use Robolectric for isolated UI behavior tests for components, feature or application tests. In general these tests check the state management and behavior of the UIs and don't interact with external dependencies.

In summary, Robolectric provides enough fidelity to run most UI tests but some cases will still require device tests, for example those related to system UI like edge-to-edge or picture-in-picture, or when relying on unsupported features, like `WebView`.

## Best Practices

DON'T mock or spy on Android classes that will be acted on by other Android code (e.g. `Context`, `SharedPreferences`, and many others). Stubbing is very brittle and can lead to breakages on Robolectric or Android Platform upgrades. The small exceptions to this rule are classes with very narrow responsibilities, such as event listeners.

## State, slots and dependency boundaries

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose state](https://developer.android.com/develop/ui/compose/state), [Test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Mount the smallest useful composable with `setContent`, supplying its real theme and required composition locals. Exercise parameter variants, disabled and loading states, and changes to observable state after the first composition. For state-hoisted fields, host the value and update callback in a test wrapper so input causes recomposition; also capture callback payloads. For internally owned state, assert user-visible semantics before and after interaction rather than inspecting implementation fields.

Supply representative content to composable slots (for example title, body and footer) and verify each appears and its actions work. Capture navigation, selection and submission callbacks; exercise keyboard as well as touch where supported. Provide a controlled fake repository, feature flag or authentication state at an explicit boundary before composition and test loading, success, empty and error states. That does not validate a real API or identity provider. Use a larger integration test for wiring. Avoid browser framework mount hooks, DOM refs and broad Android framework mocks; they are not Compose test mechanisms.

## Controlled component and slot fixture

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose state](https://developer.android.com/develop/ui/compose/state), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This JUnit 4 fixture uses the v2 Compose rule, Material 3 and Foundation. The parent owns the value. The test checks the slot and callback payload independently.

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

@Composable
private fun NameEditor(value: String, onChange: (String) -> Unit,
                       onSave: (String) -> Unit, header: @Composable () -> Unit) {
    Column {
        header()
        TextField(value, onChange, Modifier.testTag("name"))
        Button(onClick = { onSave(value) }, enabled = value.isNotBlank()) { Text("Save") }
    }
}

@OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class EditorTest {
    @get:Rule val rule = createComposeRule()

    @Test fun parentStateAndPayload() {
        val saves = mutableListOf<String>()
        rule.setContent {
            var name by remember { mutableStateOf("") }
            MaterialTheme {
                NameEditor(name, { name = it }, { saves.add(it) }) { Text("Profile") }
            }
        }
        rule.onNodeWithText("Profile").assertIsDisplayed()
        rule.onNodeWithText("Save").assertIsNotEnabled()
        rule.onNodeWithTag("name").performTextInput("Ada")
        rule.onNodeWithText("Save").assertIsEnabled().performClick()
        rule.runOnIdle { assertEquals(listOf("Ada"), saves) }
        rule.onNodeWithTag("name").performTextClearance()
        rule.onNodeWithText("Save").assertIsNotEnabled()
    }
}
```

For a dependency fake, inject an interface into the screen and drive its loading, success and error states explicitly; this tests rendering and callback wiring, not real network behavior. Avoid reading a `remember` implementation variable in place of asserting the rendered result.

## Related References

- [Robolectric Test Dependencies](../core/configuration.md#robolectric-test-dependencies)
- [Test Suite Structure](../core/test-suite-structure.md)
- [Semantics & Finders](../core/semantics-finders.md)
- [Assertions & Actions](../core/assertions-actions.md)
- [State Restoration Testing](state-restoration.md)
- [Accessibility Testing](accessibility.md)
- [Device Configuration](../advanced/device-configuration.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/develop/ui/compose/testing/common-patterns
- https://developer.android.com/training/testing/local-tests/robolectric
- https://robolectric.org/getting-started
- https://robolectric.org/best-practices
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/state
- https://developer.android.com/training/testing/fundamentals/test-doubles
