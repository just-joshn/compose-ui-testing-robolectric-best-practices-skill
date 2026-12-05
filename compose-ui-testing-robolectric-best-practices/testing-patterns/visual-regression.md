# Visual Regression Testing

## Table of Contents

1. [Screenshots on Robolectric](#screenshots-on-robolectric)
2. [GraphicsMode](#graphicsmode)
3. [Compose Preview Screenshot Testing](#compose-preview-screenshot-testing)
4. [SemanticsNodeInteraction.captureToImage](#semanticsnodeinteractioncapturetoimage)
5. [Capturing Animation Frames](#capturing-animation-frames)
6. [Robolectric Versus Device Tests](#robolectric-versus-device-tests)
7. [Custom Semantics Properties for Visual Properties](#custom-semantics-properties-for-visual-properties)
8. [Baseline strategy and troubleshooting](#baseline-strategy-and-troubleshooting)
9. [Capturing a deterministic component](#capturing-a-deterministic-component)
10. [Related References](#related-references)
11. [Sources](#sources)

## Screenshots on Robolectric

A screenshot test is an automated test that takes a screenshot of a piece of UI and then compares it against a previously approved reference image. If the images don't match, the test fails and produces an HTML report to help you compare and find the differences.

Screenshot tests have a different workflow than regular tests because a failed test doesn't always mean that there is an error.

You can run other UI tests with Robolectric, such as screenshot tests. However the fidelity is lower as different devices render screens slightly differently.

You must decide whether Robolectric's implementation is good enough for each use case, but here are some recommendations:

- Use Robolectric for isolated UI behavior tests for components, feature or application tests. In general these tests check the state management and behavior of the UIs and don't interact with external dependencies.

- Use Robolectric to take screenshots when the pixel accuracy is not critical. For example, to test how a component reacts to different font sizes or themes.

Robolectric can take screenshots natively, but you need a third-party library to perform screenshot testing with it.

## GraphicsMode

A Configurer annotation for controlling which graphics shadow implementation is used for the android.graphics package.

#### `NATIVE`

Use graphics shadows libraries backed by native Android graphics code.

#### `LEGACY`

Use legacy graphics shadows that are no-ops and fakes.

### Linux arm64 (Robolectric 4.18)

Robolectric's native runtime now includes Linux arm64 (aarch64) native libraries, so tests that use native SQLite (the default) and native graphics (`@GraphicsMode(NATIVE)`) can run on Linux arm64 environments, such as GitHub's `ubuntu-24.04-arm` runners, AWS Graviton machines, and arm64 Docker containers on Apple silicon. No configuration is needed (#11625, #11633). As on Apple silicon, the legacy SQLite mode (`SQLiteMode.Mode.LEGACY`) isn't supported on Linux arm64.

### Preview in the Simulator

Starting with Robolectric 4.15, it's possible to launch an interactive preview of your app or tests in a Robolectric environment.

Note that the Robolectric simulator is highly experimental and is still largely in the proof-of-concept stage.

The Robolectric simulator can be a useful way to preview how your UI would look in a Robolectric environment.

This can be helpful, for instance, when debugging failing Robolectric tests.

Also note that UI rendered in the Robolectric simulator may not match an Android emulator or device 100%.

## Compose Preview Screenshot Testing

The experimental Compose Preview Screenshot Testing tool is an integration with Compose Previews, which runs the tests on the host, using Layoutlib to render the screenshots.

### Setup with AGP Test Suites

Starting with Android Gradle Plugin (AGP) 9.5.0-alpha03 and Compose Preview Screenshot Testing engine 0.0.1-alpha16, screenshot testing is integrated with AGP's native test suites framework.

In your project's root `gradle.properties` file, enable screenshot testing and test suite support:

```properties
android.experimental.enableScreenshotTest=true
android.experimental.testSuiteSupport=true
```

In your module's `build.gradle.kts` file, define a screenshot test suite within the `testOptions` block:

```kotlin
android {
    testOptions {
        screenshotTests.create("screenshotTest") { // suiteName can be customized (for example, "uiTests")
            engineVersion = "0.0.1-alpha16"
            targetVariants.add("demoDebug") // Add specific variants to test

            dependencies {
                implementation(libs.androidx.compose.ui.tooling)
                implementation("com.android.tools.screenshot:screenshot-validation-api:0.0.1-alpha16")
            }
        }
    }
}
```

### Define Preview Tests

Annotate composables with `@PreviewTest` and standard `@Preview` or multi-preview annotations:

```kotlin
package com.example.app

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import com.android.tools.screenshot.PreviewTest
import com.example.app.ui.theme.AppTheme

@PreviewTest
@Preview(showBackground = true)
@Composable
fun ForYouScreenPreview() {
    AppTheme {
        ForYouScreen(isSyncing = false)
    }
}
```

### Generate and Verify Screenshots

AGP test suites generate dedicated Gradle tasks based on your suite name, target, and variants.

Render composable previews and store the golden baseline reference images:

- **Linux and macOS** : `./gradlew update{SuiteName}{Target}{Variant}TestSuite` (for example, `./gradlew updateScreenshotTestDefaultDemoDebugTestSuite`)
- **Windows** : `gradlew updateScreenshotTestDefaultDemoDebugTestSuite`

Render fresh screenshots and compare them against reference images:

- **Linux and macOS** : `./gradlew test{SuiteName}{Target}{Variant}TestSuite` (for example, `./gradlew testScreenshotTestDefaultDemoDebugTestSuite`)
- **Windows** : `gradlew testScreenshotTestDefaultDemoDebugTestSuite`

If differences are detected or tests fail, AGP generates an HTML test report.

- **Report location** : `{module}/build/reports/tests/{taskName}/index.html` (for example, `app/build/reports/tests/testScreenshotTestDefaultDemoDebugTestSuite/index.html`)

### Migrate from the Legacy Plugin

To migrate from the legacy standalone screenshot plugin to AGP test suites, update your Gradle configuration and task commands.

| Concept | Legacy setup (deprecated) | AGP test suites (recommended) |
| --- | --- | --- |
| Update task | ./gradlew updateDebugScreenshotTest | ./gradlew update{SuiteName}{Target}{Variant}TestSuite |
| Test task | ./gradlew validateDebugScreenshotTest | ./gradlew test{SuiteName}{Target}{Variant}TestSuite |
| Reference path | src/screenshotTestDebug/reference | src/{suiteName}{Target}{Variant}/reference |
| Report path | build/reports/screenshotTest/debug/ | build/reports/tests/{taskName}/ |

## SemanticsNodeInteraction.captureToImage

Captures the underlying semantics node's surface into an `ImageBitmap`.

```kotlin
@RequiresApi(value = 26)
fun SemanticsNodeInteraction.captureToImage(timeoutMillis: Long): ImageBitmap
```

This can be used to capture nodes in a normal composable, as well as across multiple roots. Popups and Dialogs (if API >= 28) are specific cases of this, where they can be captured together with their anchor.

For example, selecting the root node (via `onRoot()`) when a popup or dialog is present will detect multiple roots. In this scenario, the resulting image is cropped to the combined bounding box of all nodes across the different roots. If a Dialog is present among the roots, the image is cropped to the window's visible display frame.

## Capturing Animation Frames

`ComposeTestRule` exposes its test clock as `mainClock`. You can set the `autoAdvance` property to false to control the clock in your test code. After initiating the animation you want to test, the clock can be moved forward with `advanceTimeBy`.

If, after any call to `advanceTimeBy`, you want to assert anything related to rendering (e.g. `SemanticsNodeInteraction.captureToImage`), you will need a call to `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` or `androidx.compose.ui.test.junit4.ComposeTestRule.runOnIdle` to make sure that any triggered draw pass has been completed.

If you change a state variable that is read during draw, calling `advanceTimeBy` will not produce the desired update to the UI. Use `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` for this case.

## Robolectric Versus Device Tests

In summary, Robolectric provides enough fidelity to run most UI tests but some cases will still require device tests, for example those related to system UI like edge-to-edge or picture-in-picture, or when relying on unsupported features, like `WebView`.

## Custom Semantics Properties for Visual Properties

Using custom Semantics properties to expose visual properties such as colors, font size or rounded corner radius is not recommended, as it can pollute production code and wrong implementations can lead to bugs that are hard to find.

## Baseline strategy and troubleshooting

Sources: [Screenshot testing](https://developer.android.com/training/testing/ui-tests/screenshot), [Compose Preview Screenshot Testing](https://developer.android.com/studio/preview/compose-screenshot-testing), [Animation testing](https://developer.android.com/develop/ui/compose/animation/testing)

Choose component captures for variants, disabled states and long content; use selected whole-screen captures for layout relationships. A root capture is not automatically a full scrollable screen: capture meaningful scroll positions separately. Cover representative phone and tablet dimensions, themes, font scales, locale and RTL, with distinct baseline names. Do not create a baseline for every combination without a risk-based reason.

Make data, time, image loading, size, density and fonts deterministic. Replace volatile content with fixed fixtures where possible; masking is comparator-specific and can conceal a regression. For an animation, explicitly advance the Compose clock to the desired frame and wait for drawing; unrelated external animations may require separate control. A threshold is comparator-specific: start strictly, inspect differences, and allow only justified small rendering variance rather than hiding large changes.

Generate and compare goldens in the same pinned host, SDK, renderer and dependency environment; keep separate baselines where those differ. On failure inspect expected, actual and diff images before accepting an intentional change, then regenerate with the configured tool and review the changed files. Blank captures often mean content or drawing was not ready; platform-only differences call for environment alignment, not blind updates. Robolectric, Layoutlib and device rendering are distinct; use device screenshots when hardware or system fidelity matters. Functional and accessibility checks remain necessary.

## Capturing a deterministic component

Sources: [Screenshot testing](https://developer.android.com/training/testing/ui-tests/screenshot), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This JUnit 4 example uses the v2 Compose rule, Material 3, and native graphics. It checks capture dimensions. Use the project's comparator or Compose Preview Screenshot Testing to check a baseline and generate diffs.

```kotlin
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.unit.dp
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.GraphicsMode

@OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class CardCaptureTest {
    @get:Rule val rule = createComposeRule()

    @Test fun captureFixedCard() {
        rule.setContent {
            MaterialTheme {
                Card(Modifier.width(240.dp).testTag("card")) {
                    Column(Modifier.padding(16.dp)) {
                        Text("Monthly report")
                        Text("Updated Jan 1, 2025")
                    }
                }
            }
        }
        val image = rule.onNodeWithTag("card").captureToImage()
        assertTrue(image.width > 0 && image.height > 0)
    }
}
```

Pin renderer, density, fonts, locale and configuration for both baseline and CI. Replace volatile content with injected fixed values rather than masking the whole area. Keep baselines distinct for component state, size and locale; inspect expected, actual and diff before accepting updates. A high tolerance can hide missing text, and a component capture cannot catch a neighboring layout shift.

## Related References

- [Testing Animations](animations.md)
- [Clock Control](../advanced/clock-control.md)
- [Runtime Modes](../core/runtime-modes.md)
- [Device Configuration](../advanced/device-configuration.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/animation/testing
- https://developer.android.com/develop/ui/compose/testing/common-patterns
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/MainTestClock
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/SemanticsNodeInteraction
- https://robolectric.org/javadoc/4.18/org/robolectric/annotation/GraphicsMode.html
- https://robolectric.org/javadoc/4.18/org/robolectric/annotation/GraphicsMode.Mode.html
- https://robolectric.org/simulator/
- https://github.com/robolectric/robolectric/releases/tag/robolectric-4.18
- https://developer.android.com/training/testing/ui-tests/screenshot
- https://developer.android.com/studio/preview/compose-screenshot-testing
- https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites
- https://robolectric.org/upgrade_to_version_4
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
