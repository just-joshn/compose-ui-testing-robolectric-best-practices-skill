# Canvas Drawing Testing

## Table of Contents

1. [Drawing and interaction](#drawing-and-interaction)
2. [Graphics fidelity and animation](#graphics-fidelity-and-animation)
3. [Interactive chart fixture](#interactive-chart-fixture)
4. [Related References](#related-references)
5. [Sources](#sources)

## Drawing and interaction

Sources: [Compose drawing overview](https://developer.android.com/develop/ui/compose/graphics/draw/overview), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics)

Canvas draws pixels, not a semantic node per shape. Attach an appropriate label or test tag to the drawing surface and expose meaningful accessible alternatives for chart data or controls. Check the chart's data-to-display mapping and selection state independently of screenshots. Use touch input relative to the measured surface to select a chart point, draw a stroke, drag a shape or pinch; assert the resulting selection, model or observable UI, including zoom and bounds. Do not assert merely that the bitmap is nonempty: a background alone can satisfy that condition.

For visual behavior, capture the node after rendering has settled and compare a reviewed baseline, optionally inspecting a meaningful pixel where appropriate. Keep density, size, fonts, data and clock deterministic. Pixel values and absolute coordinates are fragile when size or rendering changes; use bounded tolerances and normalized positions where appropriate.

## Graphics fidelity and animation

Sources: [Compose animation tests](https://developer.android.com/develop/ui/compose/animation/testing), [Robolectric testing guidance](https://developer.android.com/training/testing/local-tests/robolectric), [Android OpenGL ES](https://developer.android.com/develop/ui/views/graphics/opengl)

Control Compose animations with the test clock and wait for the draw pass before capture. For a game, test deterministic model steps and selected frames; a fake game loop is not a frame-rate measurement. Chart libraries should be tested through their actual documented public API and user-visible output, not guessed internal properties. Robolectric screenshots cannot establish GPU, OpenGL ES, hardware driver or real-device performance fidelity: test actual rendering, capability, lifecycle and interactions on representative devices. WebGL, browser canvas and browser-specific chart APIs are not Compose equivalents.

## Interactive chart fixture

Sources: [Compose drawing overview](https://developer.android.com/develop/ui/compose/graphics/draw/overview), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This JUnit 4 fixture uses Foundation Canvas and the v2 Compose rule. It tests data selection. Use a separate screenshot or device test for rasterization and GPU output.

```kotlin
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.unit.dp
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@OptIn(androidx.compose.ui.test.ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class ChartTest {
    @get:Rule val rule = createComposeRule()

    @Test fun selectsBarFromSurface() {
        val values = listOf(12, 19, 3)
        rule.setContent {
            var selected by remember { mutableIntStateOf(-1) }
            Column {
                Canvas(Modifier.size(240.dp, 100.dp).testTag("chart")
                    .pointerInput(values) {
                        detectTapGestures { point ->
                            selected = (point.x / (size.width / values.size.toFloat()))
                                .toInt().coerceIn(values.indices)
                        }
                    }) {
                    val barWidth = size.width / values.size
                    values.forEachIndexed { index, value ->
                        drawRect(Color.Blue,
                            topLeft = androidx.compose.ui.geometry.Offset(index * barWidth, size.height - value * 3),
                            size = androidx.compose.ui.geometry.Size(barWidth, value * 3f))
                    }
                }
                Text(if (selected < 0) "No selection" else "Selected ${values[selected]}")
            }
        }
        rule.onNodeWithText("No selection").assertIsDisplayed()
        rule.onNodeWithTag("chart").performTouchInput {
            click(androidx.compose.ui.geometry.Offset(width * .5f, height * .5f))
        }
        rule.onNodeWithText("Selected 19").assertIsDisplayed()
    }
}
```

For a drawing app, replace the tap with `down`, `moveTo`, and `up` on the surface and assert the saved stroke points or visible result. For pinch or animated charts, assert zoom or a selected deterministic frame; do not interpret an opaque nonempty background as evidence that a chart was drawn.

## Related References

- [Visual Regression Testing](visual-regression.md)
- [Drag and Drop Testing](drag-drop.md)
- [Testing Animations](animations.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/develop/ui/compose/graphics/draw/overview
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
- https://developer.android.com/develop/ui/compose/accessibility/semantics
- https://developer.android.com/develop/ui/compose/animation/testing
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/views/graphics/opengl
