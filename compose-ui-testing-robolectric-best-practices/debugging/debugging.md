# Debugging & Troubleshooting

## Table of Contents

1. [Semantics Tree Printing](#semantics-tree-printing)
2. [Semantics printing APIs](#semantics-printing-apis)
3. [Merged vs Unmerged Tree](#merged-vs-unmerged-tree)
4. [Failure Artifacts](#failure-artifacts)
5. [Debugging Robolectric Environment Issues](#debugging-robolectric-environment-issues)
6. [Debugging Rendering and Screenshots](#debugging-rendering-and-screenshots)
7. [Common Issues](#common-issues)
8. [Anti-Patterns to Avoid](#anti-patterns-to-avoid)
9. [Investigation workflow](#investigation-workflow)
10. [Related References](#related-references)
11. [Sources](#sources)

## Semantics Tree Printing

Sources: [Compose debugging](https://developer.android.com/develop/ui/compose/testing/debug), [SemanticsNodeInteraction](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/SemanticsNodeInteraction)

In a Robolectric test, write the tree to standard output so it is captured in the Gradle test report. Import `androidx.compose.ui.test.onRoot` and `androidx.compose.ui.test.printToString`, then call:

```kotlin
println(composeTestRule.onRoot().printToString())
```

For example, the report can include:

```
Node #1 at (...)px
 |-Node #2 at (...)px
   OnClick = '...'
   MergeDescendants = 'true'
    |-Node #3 at (...)px
    | Text = 'Hi'
    |-Node #5 at (83.0, 86.0, 191.0, 135.0)px
      Text = 'There'
```

To write to Android's log, import `androidx.compose.ui.test.printToLog` and call `composeTestRule.onRoot().printToLog("TAG")`. On Robolectric, inspect [the captured log entries](logging.md) for that tag.

## Semantics printing APIs

#### `printToLog`

Prints all the semantics nodes information into logs (as debug level).

By default this also prints all the sub-hierarchy.

This can be changed by setting a custom max depth in maxDepth.

Note that this will fetch the latest snapshot of nodes it sees in the hierarchy for the IDs it collected before.

So the output can change over time if the tree changes.

#### `printToString`

Prints all the semantics nodes information it holds into string.

By default this also prints all the sub-hierarchy.

This can be changed by setting a custom max depth in maxDepth.

Note that this will fetch the latest snapshot of nodes it sees in the hierarchy for the IDs it collected before.

So the output can change over time if the tree changes.

## Merged vs Unmerged Tree

Sources: [Compose debugging](https://developer.android.com/develop/ui/compose/testing/debug), [SemanticsNodeInteraction](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/SemanticsNodeInteraction)

Some nodes merge the semantics information of their children. For example, a button with two text elements merges the text element labels:

```kotlin
MyButton {
    Text("Hello")
    Text("World")
}
```

From a Robolectric test, print the merged semantics tree:

```kotlin
println(composeTestRule.onRoot().printToString())
```

This code prints the following output:

```
Node #1 at (...)px
 |-Node #2 at (...)px
   Role = 'Button'
   Text = '[Hello, World]'
   Actions = [OnClick, GetTextLayoutResult]
   MergeDescendants = 'true'
```

If you need to match a node of what would be the unmerged tree, you can set `useUnmergedTree` to `true`:

```kotlin
println(composeTestRule.onRoot(useUnmergedTree = true).printToString())
```

This code prints the following output:

```
Node #1 at (...)px
 |-Node #2 at (...)px
   OnClick = '...'
   MergeDescendants = 'true'
    |-Node #3 at (...)px
    | Text = '[Hello]'
    |-Node #5 at (83.0, 86.0, 191.0, 135.0)px
      Text = '[World]'
```

The `useUnmergedTree` parameter is available in all finders. For example, here it's used in an `onNodeWithText` finder.

```kotlin
composeTestRule
    .onNodeWithText("World", useUnmergedTree = true).assertIsDisplayed()
```

## Failure Artifacts

A `TestFailurePolicy` dictates what diagnostic artifacts the testing framework should capture when a test fails (such as screenshots or UI tree dumps), and provides a mechanism to execute custom `TestFailureHandler`s to process those artifacts or report the failure.

Debugging UI tests often requires inspecting the screen state and composition hierarchy when an assertion fails.

Compose provides a native failure handling pipeline to streamline diagnostics.

You can automatically capture screenshots and UI hierarchies upon failure, or register custom handlers to forward crash telemetry to external tools.

Note: The APIs associated with the failure handler pipeline (`TestFailurePolicy`, `TestFailureHandler`, and `FailureContext`) are included in `androidx.compose.ui:ui-test:1.13.0-alpha01+` and `androidx.compose.ui:ui-test-junit4:1.13.0-alpha01+`.

### Capture Screenshots and UI Hierarchies

To configure failure handling, pass a `TestFailurePolicy` object to `ComposeUiTestConfig`.

To capture screenshots and UI hierarchies upon test failure, set the `screenshotCaptureMode` and `uiHierarchyCaptureMode` properties in `TestFailurePolicy`.

```kotlin
class MyComposeTest {
    private val customConfig = ComposeUiTestConfig(
        failurePolicy = TestFailurePolicy(
            screenshotCaptureMode = TestFailurePolicy.CaptureMode.Enabled,
            uiHierarchyCaptureMode = TestFailurePolicy.CaptureMode.Enabled
        )
    )

    @Test
    fun myFirstTest() = runComposeUiTest(config = customConfig) {
        // ...
    }
}
```

### Custom Failure Handlers

To define custom behavior for test failures, add a `TestFailureHandler` to the `failureHandlers` list. Each handler receives a `FailureContext` object that contains the original error and a list of artifacts generated by the preceding pipeline handlers.

```kotlin
class MyComposeTestWithHandler {
    private val customConfig = ComposeUiTestConfig(
        failurePolicy = TestFailurePolicy(
            screenshotCaptureMode = TestFailurePolicy.CaptureMode.Enabled,
            failureHandlers = listOf(
                TestFailureHandler { context ->
                    val screenshot = context.artifacts.firstOrNull {
                        it.type == FailureArtifact.Type.Screenshot
                    }
                    // ...
                }
            )
        )
    )

    @get:Rule
    val rule = createComposeRule(config = customConfig)

    // ...
}
```

### Instrumented Suite-Wide Capture

You can enable failure artifact captures for an entire test suite by passing instrumentation runner arguments in your module's `build.gradle` file. This eliminates the need to update individual test files.

```kotlin
// build.gradle.kts
android {
    defaultConfig {
        // ...
        testInstrumentationRunnerArguments["androidx.compose.ui.test.failure.isUiHierarchyCaptureEnabled"] = "true"
        testInstrumentationRunnerArguments["androidx.compose.ui.test.failure.isScreenshotCaptureEnabled"] = "true"
    }
}
```

The framework evaluates both the local `TestFailurePolicy` and the suite-level runner arguments:

- If you explicitly set a mode to `CaptureMode.Enabled`/`Disabled` in your test `failurePolicy`, this overrides the runner argument.

- If you set a mode to `CaptureMode.Unspecified` (or leave `failurePolicy` as `null`), the framework falls back to the runner argument.

## Debugging Robolectric Environment Issues

### Debug Logging

If you are not sure if resources are being loaded for a particular library, enable debug logging by setting the system property `robolectric.logging.enabled = true` and run your tests. You should see lots of output like:

```
Loading resources for 'com.foo' from build/unpacked-libraries/library1...
```

### Robolectric Simulator

Starting with Robolectric 4.15, it's possible to launch an interactive preview of your app or tests in a Robolectric environment.

Note that the Robolectric simulator is highly experimental and is still largely in the proof-of-concept stage.

The Robolectric simulator can be a useful way to preview how your UI would look in a Robolectric environment.

This can be helpful, for instance, when debugging failing Robolectric tests.

Also note that UI rendered in the Robolectric simulator may not match an Android emulator or device 100%.

There are two ways to launch the simulator: with the simulator Gradle plugin or by invoking the simulator APIs from tests.

### Launch with the Gradle Plugin

To enable the Robolectric simulator with the Gradle plugin, add the plugin to the plugins block of your app's `build.gradle`/`build.gradle.kts` file:

```kotlin
id("org.robolectric.simulator") version "1.0.3"
```

Then, run `./gradlew simulate<variant>` (for example, `./gradlew simulateDebug` or `./gradlew simulateDemoDebug`) to start the simulator for the `<variant>` build variant. It will run the main Activity that is configured in your manifest.

To enable the simulator to work with JDK 23 and newer, you must add the following extra jvmArgs to your unit test configuration:

```kotlin
testOptions {
    unitTests {
        all { test ->
            test.jvmArgs(
                "--add-exports=java.desktop/sun.awt=ALL-UNNAMED",
                "--add-exports=java.base/sun.reflect.misc=ALL-UNNAMED",
                "--add-exports=java.base/sun.security.action=ALL-UNNAMED",
                "--add-exports=java.desktop/sun.swing=ALL-UNNAMED",
                "--add-exports=java.desktop/sun.lwawt.macosx=ALL-UNNAMED",
            )
        }
    }
}
```

### Launch from a Test

Inside a Robolectric test, you can also start the simulator using the standalone API. To do this, first add a dependency to the simulator in your project's `build.gradle`/`build.gradle.kts` file.

```kotlin
testImplementation("org.robolectric:simulator:4.18")
```

Next, you can create a `Simulator` object and start it using:

```kotlin
Simulator().start()
```

### Looper Warnings

Robolectric will warn users if a test fails with unexecuted tasks in the main Looper queue

If you see an test failures like 'Main looper has queued unexecuted runnables.', you may need to insert `shadowOf(getMainLooper()).idle()` calls to your test to drain the main Looper.

## Debugging Rendering and Screenshots

### Wait for Draw Before Capturing

If, after any call to `advanceTimeBy`, you want to assert anything related to rendering (e.g. `SemanticsNodeInteraction.captureToImage`), you will need a call to `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` or `androidx.compose.ui.test.junit4.ComposeTestRule.runOnIdle` to make sure that any triggered draw pass has been completed.

If you change a state variable that is read during draw, calling `advanceTimeBy` will not produce the desired update to the UI. Use `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` for this case.

### Robolectric Screenshots

Robolectric can take screenshots natively, but you need a third-party library to perform screenshot testing with it.

You can run other UI tests with Robolectric, such as screenshot tests. However the fidelity is lower as different devices render screens slightly differently.

#### RuntimeShader (Robolectric 4.18)

On SDK 33 and 34, the scalar and int[] `RuntimeShader` uniform setters now forward their values to native code. This can change how Material ripples are drawn in screenshot tests. You can temporarily restore the previous behavior by setting the `robolectric.runtimeShaderScalarUniform` system property to false. This property will be removed in a future release.

## Common Issues

### Assertion Fails After Launching a Task (v2 APIs)

Use `waitForIdle` or `runOnIdle` to execute queued tasks before asserting.

Any condition that depends on external work, such as data loading or Android's measure or draw (that is, measure or draw external to Compose), should use a more general concept such as `waitUntil()`:

```kotlin
composeTestRule.waitUntil(timeoutMs) { condition }
```

### UI Appears Paused

When a test is synchronized, your Compose app is advanced in time using a virtual clock. This means Compose tests don't run in real time, so they can pass as fast as possible.

However, if you don't use the methods that synchronize your tests, no recomposition will occur and the UI will appear to be paused.

```kotlin
@Test
fun counterTest() {
    val myCounter = mutableStateOf(0) // State that can cause recompositions.
    var lastSeenValue = 0 // Used to track recompositions.
    composeTestRule.setContent {
        Text(myCounter.value.toString())
        lastSeenValue = myCounter.value
    }
    myCounter.value = 1 // The state changes, but there is no recomposition.

    // Fails because nothing triggered a recomposition.
    assertTrue(lastSeenValue == 1)

    // Passes because the assertion triggers recomposition.
    composeTestRule.onNodeWithText("1").assertExists()
}
```

### Multiple Nodes Found Inside Android Views

When migrating complex UIs to Compose, you might encounter identical Compose elements nested inside multiple traditional Android Views—such as within a `RecyclerView` or a `ViewPager`. In these scenarios, a standard Compose search like `onNodeWithText("Save")` might fail with a "Multiple nodes found" error.

Use the `onRootWithViewInteraction` API on your test rule.

```kotlin
@Test
fun testComposeButtonInsideViewPagerItem() = runComposeUiTest {
    // Swipe to the desired page using Espresso
    Espresso.onView(withId(viewPagerViewId)).perform(swipeLeft())

    // Identify the specific container view using Espresso
    val fragmentB = Espresso.onView(withId(fragmentRootViewId))

    // The generic text "Save" is now unique within this view scope
    onRootWithViewInteraction(fragmentB)
        .onNode(hasText("Save"))
        .assertIsDisplayed()
}
```

The `onRootWithViewInteraction` API is included in `androidx.compose.ui:ui-test-junit4:1.12.0-alpha01+` and `androidx.compose.ui:ui-test:1.12.0-alpha01+`. This API is experimental and subject to change.

### Android libcore and OpenJDK Differences

Android libcore is a collection of Java libraries specifically designed for the Android platform. It provides essential functionalities for Android apps like networking, security, and file I/O. While libcore shares similarities with OpenJDK, it has its own implementation for some components, optimised for Android's resource constraints and security considerations.

Because of that, you may notice different behaviours when running your app on a device or emulator, and running your tests on the JVM with Robolectric.

#### Timezone handling

When using `SimpleDateFormat#parse()` to parse a timezone using the `Z` marker, Android supports time zones with a colon (i.e. 08:00), while OpenJDK doesn't (i.e. 0800).

#### Month names

When using `DateTimeFormatter.ofPattern(String)` to create a formatter displaying a short month name (using the `MMM` pattern), Android will use three-characters names (i.e. Jan), while OpenJDK will use three-characters names followed by a period (i.e. Jan.).

### Fidelity Limits

In summary, Robolectric provides enough fidelity to run most UI tests but some cases will still require device tests, for example those related to system UI like edge-to-edge or picture-in-picture, or when relying on unsupported features, like `WebView`.

## Anti-Patterns to Avoid

- Warning: In some cases, using mechanisms in a test like an external `CountDownLatch` instead of the `waitUntil` APIs could behave unexpectedly, since the test clock won't be advanced.

- DON'T mock or spy on Android classes that will be acted on by other Android code (e.g. `Context`, `SharedPreferences`, and many others). Stubbing is very brittle and can lead to breakages on Robolectric or Android Platform upgrades. The small exceptions to this rule are classes with very narrow responsibilities, such as event listeners.

## Investigation workflow

Sources: [Compose debugging](https://developer.android.com/develop/ui/compose/testing/debug), [Android command-line tests](https://developer.android.com/studio/test/command-line), [Android Robolectric guide](https://developer.android.com/training/testing/local-tests/robolectric)

Reproduce the exact Gradle variant and test. If it is intermittent, [force the selected test task to run](../infrastructure-ci-cd/test-execution.md#force-tests-to-run). Inspect the failure and the merged and unmerged semantics trees. A missing node can mean the wrong state or tree. Multiple nodes require a narrower matcher or root. Capture a screenshot after the relevant draw. Compare the same SDK, graphics mode, locale, and dimensions. The experimental Robolectric Simulator previews the app. It does not provide device fidelity or recorded browser traces.

For network and authentication failures, inspect when requests completed, their status, and their duration. Record whether credentials were present and omit their values. Wait for the expected result and check the UI. Use a controlled service to diagnose transport, authentication, or server behavior. Remove credentials and personal data from logs and CI artifacts.

If only CI fails, compare JDK, SDK, dependencies, variant, system properties, forks, and resources. Inspect test reports and artifacts. If resources fail to load, check configuration and Robolectric logs. For device-only failures, investigate framework, WebView, system UI, and rendering on the device. After the fix, repeat the focused test and run related tests.

## Related References

- [Debugging and Managing Flaky Tests](flaky-tests.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Semantics & Finders](../core/semantics-finders.md)
- [Runtime Modes](../core/runtime-modes.md)
- [Visual Regression Testing](../testing-patterns/visual-regression.md)
- [Logs and error diagnostics](logging.md)
- [Error and edge case testing](error-testing.md)

## Sources

- https://developer.android.com/develop/ui/compose/testing/debug
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/SemanticsNodeInteraction
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing/common-patterns
- https://robolectric.org/getting-started
- https://robolectric.org/configuring
- https://robolectric.org/simulator
- https://robolectric.org/javadoc/4.18/org/robolectric/annotation/LooperMode.Mode.html
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/MainTestClock
- https://developer.android.com/training/testing/local-tests/robolectric
- https://robolectric.org/upgrade_to_version_4
- https://developer.android.com/develop/ui/compose/testing/migrate-v2
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/TestFailurePolicy
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/interoperability
- https://robolectric.org/best-practices
- https://developer.android.com/jetpack/androidx/releases/compose-ui
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/v2/package-summary
- https://developer.android.com/studio/test/command-line
