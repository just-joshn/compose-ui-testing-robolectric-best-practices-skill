# Drag and drop testing

## Table of Contents

1. [Gesture and state](#gesture-and-state)
2. [Platform drag and accessibility](#platform-drag-and-accessibility)
3. [Drag and undo fixture](#drag-and-undo-fixture)
4. [Related References](#related-references)
5. [Sources](#sources)

## Gesture and state

Sources: [Compose gestures](https://developer.android.com/develop/ui/compose/touch-input/pointer-input/understand-gestures), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

For a reorderable list, begin on the actual handle, move through the gesture's touch slop or long-press threshold as required, then release. Assert the complete order, not merely that a drag callback fired. For a board, assert the item is absent from the source and present in the target, including counts; exercise multiple stages, same-column reorder, cancellation and undo. If the app persists the order, recreate or reload using a controlled repository; separately verify real persistence in an integration test.

Use `performTouchInput` with coordinates relative to the tagged node. Call `down`, move as the gesture requires, then release or cancel. For diagrams, check grid snapping, resize handles, and bounds relative to the container. Verify the preview and target highlight before release and check that both disappear afterward. For multiple selection, assert the count and which items remain selected. Wait for the expected UI state.

## Platform drag and accessibility

Sources: [Compose drag and drop](https://developer.android.com/develop/ui/compose/touch-input/user-interactions/drag-and-drop), [Accessibility principles](https://developer.android.com/guide/topics/ui/accessibility/principles)

Test the drop handler with accepted and rejected inputs. Use an emulator or device with a source and target app to check cross-app drag, URI permissions, and system preview. Use web tests for HTML `DataTransfer` and iframe dragging. Provide keyboard or accessible reorder actions and assert the resulting order.

## Drag and undo fixture

Sources: [Compose gestures](https://developer.android.com/develop/ui/compose/touch-input/pointer-input/understand-gestures), [Compose test APIs](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary), [Compose v2 JUnit rules](https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary)

This in-app gesture fixture uses JUnit 4, Foundation, Material 3, and the v2 Compose rule. It models a threshold-based move and undo. Adapt the test to the board's actual hit testing and persistence contract. Use a device for cross-app drag and drop.

```kotlin
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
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
class DragTest {
    @get:Rule val rule = createComposeRule()

    @Test fun moveAndUndo() {
        rule.setContent {
            var active by remember { mutableStateOf(false) }
            var distance by remember { mutableFloatStateOf(0f) }
            Column {
                Text(if (active) "Active: Ticket" else "Backlog: Ticket")
                Box(Modifier.size(200.dp, 80.dp).testTag("handle")
                    .pointerInput(Unit) {
                        detectDragGestures(
                            onDragStart = { distance = 0f },
                            onDragEnd = { if (distance > 20f) active = true },
                            onDrag = { change, amount ->
                                change.consume()
                                distance += amount.x
                            }
                        )
                    }) { Text("Drag ticket") }
                Button(onClick = { active = false }) { Text("Undo") }
            }
        }
        rule.onNodeWithText("Backlog: Ticket").assertIsDisplayed()
        rule.onNodeWithTag("handle").performTouchInput {
            down(center)
            moveTo(center + androidx.compose.ui.geometry.Offset(40f, 0f))
            moveTo(center + androidx.compose.ui.geometry.Offset(80f, 0f))
            up()
        }
        rule.onNodeWithText("Active: Ticket").assertIsDisplayed()
        rule.onNodeWithText("Backlog: Ticket").assertDoesNotExist()
        rule.onNodeWithText("Undo").performClick()
        rule.onNodeWithText("Backlog: Ticket").assertIsDisplayed()
    }
}
```

The example measures movement in pointer pixels. For a board, drag to the actual target and check both columns, their counts, cancellation, and order after reload. A direct callback test covers the handler. Use injected touch input to verify gesture recognition.

## Related References

- [Canvas drawing testing](canvas-drawing.md)
- [Accessibility Testing](accessibility.md)
- [Assertions & Actions](../core/assertions-actions.md)

## Sources

- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/v2/package-summary
- https://developer.android.com/develop/ui/compose/touch-input/pointer-input/understand-gestures
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/touch-input/user-interactions/drag-and-drop
- https://developer.android.com/guide/topics/ui/accessibility/principles
