# Error and Edge Case Testing

## Table of Contents

1. [Model failures at the boundary](#model-failures-at-the-boundary)
2. [Loading, empty and validation states](#loading-empty-and-validation-states)
3. [Recovery and fidelity](#recovery-and-fidelity)
4. [Related References](#related-references)
5. [Sources](#sources)

## Model failures at the boundary

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis)

Inject a per-test repository fake or state holder with explicit outcomes. Cover distinct app behavior for invalid request, unauthenticated, forbidden, missing, server/unavailable, timeout, connection failure, malformed response and cancellation; don't merely loop over status codes if the UI treats them differently. Assert the specific error, available retry or sign-in action, and that stale content isn't presented as fresh. Test client mapping of HTTP responses at the data boundary; use a real service contract test for actual server status and payload behavior.

Compose has no general React-style error boundary. Test a fallback only if the app explicitly handles that failure and exposes a fallback state; an uncaught composition exception is a test failure, not evidence of recovery. Do not deliberately crash from malformed fake data and assume Compose catches it.

## Loading, empty and validation states

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis)

Control completion explicitly: hold a fake request pending, assert skeleton or progress and disabled submission, then release it and assert success and disappearance of loading. Avoid sleeps and never-completing requests that prevent idleness; if an idling resource tracks a deliberately pending request, don't wait for idle before releasing it. For an empty response assert the empty message and create action; for failure during upload assert the failure and retry without assuming a simulated interruption represents real network behavior.

This host test uses the [v2 Compose JUnit rule](../core/test-suite-structure.md#v2-apis). `LoadState` and `ResultsScreen` are app types.

```kotlin
import androidx.compose.ui.test.ExperimentalTestApi
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@OptIn(ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class ResultsTest {
    @get:Rule val rule = createComposeRule()

    @Test fun emptyResultsShowCreateAction() {
        rule.setContent { ResultsScreen(state = LoadState.Empty, onCreate = {}) }
        rule.onNodeWithText("No items yet").assertIsDisplayed()
        rule.onNodeWithText("Create item").assertIsDisplayed()
    }
}
```

For forms test required and malformed input, correction clearing errors, and no submit callback on invalid input. Separately feed field-level server validation errors into the state and verify both messages; this proves rendering, not that the server enforces them.

## Recovery and fidelity

Sources: [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Configure a fake to fail once then succeed; assert the error, tap Retry, assert success and the expected request count. Model offline → refresh → failure → online → retry → content with a controllable connectivity abstraction, including cached/degraded UI if the app supports it. This verifies app decisions only. Verify Android connectivity callbacks, actual transport interruption, background work and provider integration separately on suitable emulator/device and controlled service environments. Use `waitUntil` for external completion, Compose clock only for work driven by that clock, and always release resources.

## Related References

- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Debugging & Troubleshooting](debugging.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/training/testing/fundamentals/strategies
