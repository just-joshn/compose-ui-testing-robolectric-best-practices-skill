# Canvas drawing testing

## Table of Contents

1. [Drawing and interaction](#drawing-and-interaction)
2. [Graphics fidelity and animation](#graphics-fidelity-and-animation)
3. [Interactive chart fixture](#interactive-chart-fixture)
4. [Related References](#related-references)
5. [Sources](#sources)

## Drawing and interaction

Sources: [Compose drawing overview](https://developer.android.com/develop/ui/compose/graphics/draw/overview), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics)

Canvas draws pixels without exposing individual shapes as semantic nodes. Give the Canvas a label or test tag and expose accessible controls or alternatives for chart data. Check data mapping and selection independently of screenshots. Use coordinates relative to the Canvas bounds to select a point, draw a stroke, drag a shape, or pinch. Assert the selection, saved model, zoom, or bounds. A background alone can produce a nonempty bitmap.

For visual behavior, capture the node after rendering has settled and compare it with a reviewed baseline. Keep density, size, fonts, data, and the clock deterministic. Use normalized positions for gesture input when the Canvas can resize. [Compare screenshots pixel for pixel](../operations/procedures.md#10-match-existing-compose-screenshots-pixel-for-pixel) when the reference must match exactly.

## Graphics fidelity and animation

Sources: [Compose animation tests](https://developer.android.com/develop/ui/compose/animation/testing), [Robolectric testing guidance](https://developer.android.com/training/testing/local-tests/robolectric), [Android OpenGL ES](https://developer.android.com/develop/ui/views/graphics/opengl)

Advance the Compose clock and wait for the draw pass before capture. For a game, test repeatable model steps and selected frames. Measure frame rate on hardware. Test chart libraries through their public APIs and displayed output. Use representative devices for GPU and OpenGL ES rendering, driver support, lifecycle, interaction, and performance. Test WebGL and browser Canvas code in the browser.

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

To test a stroke, use `down`, `moveTo`, and `up` on the Canvas and assert saved points or the resulting drawing. For a pinch, assert zoom. For an animation, compare the selected frame with its expected rendering.

## Related References

- [Visual Regression Testing](visual-regression.md)
- [Drag and drop testing](drag-drop.md)
- [Testing Animations](animations.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/develop/ui/compose/graphics/draw/overview
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
- https://developer.android.com/develop/ui/compose/accessibility/semantics
- https://developer.android.com/develop/ui/compose/animation/testing
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/views/graphics/opengl
