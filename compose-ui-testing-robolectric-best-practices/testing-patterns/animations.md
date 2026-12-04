# Testing Animations

## Table of Contents

1. [Controlling the Clock](#controlling-the-clock)
2. [Frames and the Main Test Clock](#frames-and-the-main-test-clock)
3. [Asserting Intermediate States](#asserting-intermediate-states)
4. [Optimize animation tests](#optimize-animation-tests)
5. [Delays and Launched Effects](#delays-and-launched-effects)
6. [Visual Checks of Animation Frames](#visual-checks-of-animation-frames)
7. [Custom semantics properties](#custom-semantics-properties)
8. [Related References](#related-references)
9. [Sources](#sources)

## Controlling the Clock

Compose offers `ComposeTestRule` that lets you write tests for animations in a deterministic manner with full control over the test clock. This lets you verify intermediate animation values. In addition, a test can run quicker than the actual duration of the animation.

`ComposeTestRule` exposes its test clock as `mainClock`. You can set the `autoAdvance` property to false to control the clock in your test code. After initiating the animation you want to test, the clock can be moved forward with `advanceTimeBy`.

One thing to note here is that `advanceTimeBy` doesn't move the clock exactly by the specified duration. Rather, it rounds it up to the nearest duration that is a multiple of the frame duration.

### Disable Automatic Synchronization

When you call an assertion or action through the `ComposeTestRule` such as `assertExists()`, your test is synchronized with the Compose UI. In some cases you might want to stop this synchronization and control the clock yourself. For example, you can control time to take accurate screenshots of an animation at a point where the UI would still be busy. To disable automatic synchronization, set the `autoAdvance` property in the `mainClock` to `false`:

```kotlin
composeTestRule.mainClock.autoAdvance = false
```

Typically you will then advance the time yourself. You can advance exactly one frame with `advanceTimeByFrame()` or by a specific duration with `advanceTimeBy()`:

```kotlin
composeTestRule.mainClock.advanceTimeByFrame()
composeTestRule.mainClock.advanceTimeBy(milliseconds)
```

`MainTestClock` is responsible for driving all the recompositions, animations, and gestures. The API doesn't control Android's measure and draw passes.

### MainTestClock API

#### `advanceTimeBy`

Advances the clock by the given duration. The duration is rounded up to the nearest multiple of the frame duration by default to always produce the same number of frames regardless of the current time of the clock. Use `ignoreFrameDuration` to disable this behavior. The frame duration is platform dependent. For example, on a JVM (Android and Desktop) it is 16ms.

#### `advanceTimeByFrame`

Advances the main clock by the duration of one frame.

#### `autoAdvance`

Whether the clock should be advanced by the testing framework while awaiting idleness in order to process any pending work that is driven by this clock.

#### `currentTime`

The current time of this clock in milliseconds.

## Frames and the Main Test Clock

The clock that drives frames, recompositions and launched effects in compose tests.

This clock is ultimately responsible for driving all recompositions, all subscribers to `withFrameNanos` (all compose animations) and all coroutines launched with `LaunchedEffect` (for example gesture detection). It is important to realize that if this clock does not tick, recomposition will not happen and animations are frozen.

Measure, layout and draw passes may be driven by this clock, depending on the platform. On Desktop, these are all driven by this clock, but on Android only measure and layout are performed synchronously. The draw pass on Android is driven by the Choreographer and will not happen as a result of forwarding this clock. Note that the Choreographer will also perform measure and layout passes, but these are mostly redundant because we will already have done the measure and layout pass as a result of forwarding this clock to recompose. That means that measure, layout and draw passes can still occur on Android even if this clock is paused.

Therefore, when setting `autoAdvance` to `false` and taking control over this clock, there are several things to realize:

- Recomposition can only happen when a frame is produced by this clock, with one exception: the initial composition when calling setContent happens immediately.

- Callers of `withFrameNanos` can only get a frame time when a frame is produced by this clock.

- If there is both a pending recomposition and an animation awaiting a frame time, ticking this clock will *first* send the new frame time to the animation, and *then* perform recomposition. Any state changes made by the animation will be seen by the recomposition.

- Because animations receive their frame time *before* recomposition, an animation will not get its start time in the first frame after kicking it off by toggling a state variable. For example, with a frame time of 16ms; when you call `advanceTimeBy(32)` after you toggled a state variable to kick off an animation, the animation's play time will still be at 0ms. The first frame is produced when the clock has advanced 16ms and will run a recomposition. During that recomposition the animation will be scheduled to start. When the clock has advanced another 16ms, the animation gets its first frame time and initialize the play time to `t=0`.

- Because animations request the next frame during the current frame, calling `advanceTimeBy(160)` while an animation is running will produce 10 frames of 16ms rather than 1 frame of 160ms (assuming a frame time of 16ms). Measure and layout happens after each frame, but draw will not happen in between these frames.

- After modifying a state variable, recomposition needs to happen to reflect the new state in the UI. Advancing the clock by one frame will commit the changes and run exactly one recomposition and measure and layout if triggered.

- If, after any call to `advanceTimeBy`, you want to assert anything related to rendering (e.g. `SemanticsNodeInteraction.captureToImage`), you will need a call to `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` or `androidx.compose.ui.test.junit4.ComposeTestRule.runOnIdle` to make sure that any triggered draw pass has been completed.

- If you change a state variable that is read during draw, calling `advanceTimeBy` will not produce the desired update to the UI. Use `androidx.compose.ui.test.junit4.ComposeTestRule.waitForIdle` for this case.

## Asserting Intermediate States

### `hasPendingWork`

Returns whether the Compose UI has any pending work.

This performs a passive check of the `mainClock`, snapshot state, and recomposer to determine if there is any pending work. Unlike `waitForIdle`, calling this method does not advance the clock or drain the main message queue.

This is particularly useful when `autoAdvance` is disabled, allowing you to inspect the state of the UI while an animation or other work is still active. If `autoAdvance` is `true`, the testing framework continuously processes pending work. In that scenario, calling this method acts as a momentary snapshot and will generally return `false`. It may briefly return `true` if work is queued but the framework hasn't auto-advanced yet, making the result fleeting and unreliable for driving test logic.

## Optimize animation tests

Note: The `runWithoutImplicitWait` API is included in `androidx.compose.ui:ui-test-junit4:1.12.0-alpha03+` and `androidx.compose.ui:ui-test:1.12.0-alpha03+`.

When testing high-fidelity animations, you often need to disable auto-advance and manually step through frames to assert intermediate UI states. For these specific frame-by-frame loops, use the `runWithoutImplicitWait` method to execute your assertions. Standard node queries (like `onNodeWithTag` or `fetchSemanticsNode`) trigger implicit synchronizations that are redundant when you are manually controlling the clock, so bypassing them significantly speeds up your test runtimes.

Note: This API is a specialized performance optimization designed strictly for manual frame-by-frame animation testing. It is not intended for general-purpose UI tests and won't provide meaningful performance improvements outside of manual clock advancement loops.

```kotlin
@Test
fun runWithoutImplicitWaitSample() = runComposeUiTest {
    setContent { MainScreen() }
    mainClock.autoAdvance = false

    // Trigger an animation
    onNodeWithText("Start Animation").performClick()

    // Step through the animation frame-by-frame
    while (hasPendingWork()) {
        mainClock.advanceTimeByFrame()
        waitForIdle()
        runOnUiThread {
            // Suppress implicit synchronization inside this block to avoid redundant
            // waits on each node query, making the frame assertions execute much faster.
            runWithoutImplicitWait {
                val box1 = onNodeWithTag("Box1").fetchSemanticsNode()
                val box2 = onNodeWithTag("Box2").fetchSemanticsNode()
                val box3 = onNodeWithTag("Box3").fetchSemanticsNode()

                // Assert the exact intermediate state of all three properties for this frame
                assert(box1.boundsInRoot.right <= box2.boundsInRoot.left)
                assert(box2.boundsInRoot.right <= box3.boundsInRoot.left)
            }
        }
    }
}
```

### Usage guidelines

- Manual clock management: Use this API when `mainClock.autoAdvance` is set to `false` and the UI is in a known, stable state for the current frame.

- UI thread execution: To ensure the stability of the UI tree, call `runWithoutImplicitWait` on the UI thread, such as with `runOnUiThread`. Running it off the UI thread exposes your test to race conditions and stale state reads.

- Read-only assertions: The block should strictly contain read-only assertions. Any actions that mutate state should be performed outside of this block.

## Delays and Launched Effects

`delayed` `LaunchedEffect`s are resumed on their scheduled time. That means that code like `repeat(2) { delay(1000) }` will complete with a single call to `advanceTimeBy(2000)`.

The `runComposeUiTest` API automatically executes your test block within its own `runTest` scope. The test clock is synchronized with the Compose environment, so you no longer need to manage the scheduler manually.

```kotlin
@Test
fun testWithCoroutines() = runComposeUiTest {
    setContent {
        var status by remember { mutableStateOf("Loading...") }
        LaunchedEffect(Unit) {
            delay(1000)
            status = "Done!"
        }
        Text(text = status)
    }

    onNodeWithText("Loading...").assertIsDisplayed()
    mainClock.advanceTimeBy(1000 + 16 /* Frame buffer */)
    onNodeWithText("Done!").assertIsDisplayed()
}
```

## Visual Checks of Animation Frames

#### `SemanticsNodeInteraction.captureToImage`

Captures the underlying semantics node's surface into an `ImageBitmap`.

| Parameters |  |
|---|---|
| timeoutMillis: Long | The maximum time (in ms) to wait for the drawing to complete. Default is 2000 ms. |

#### Screenshots on Robolectric

Use Robolectric to take screenshots when the pixel accuracy is not critical. For example, to test how a component reacts to different font sizes or themes.

Note: Robolectric can take screenshots natively, but you need a third-party library to perform screenshot testing with it.

## Custom semantics properties

Warning: You should only use custom Semantics properties when it's hard to match a specific item using the given finders and matchers. Using custom Semantics properties to expose visual properties such as colors, font size or rounded corner radius is not recommended, as it can pollute production code and wrong implementations can lead to bugs that are hard to find.

## Related References

- [Clock Control](../advanced/clock-control.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Visual Regression Testing](visual-regression.md)
- [Runtime Modes](../core/runtime-modes.md)
- [Debugging and Managing Flaky Tests](../debugging/flaky-tests.md)

## Sources

- https://developer.android.com/develop/ui/compose/animation/testing
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/MainTestClock
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/ComposeUiTest
- https://developer.android.com/develop/ui/compose/testing/migrate-v2
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/package-summary
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/common-patterns
