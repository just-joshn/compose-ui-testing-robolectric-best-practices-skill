# Error and edge case testing

## Table of Contents

1. [Model failures at the boundary](#model-failures-at-the-boundary)
2. [Loading, empty and validation states](#loading-empty-and-validation-states)
3. [Recovery and fidelity](#recovery-and-fidelity)
4. [Related References](#related-references)
5. [Sources](#sources)

## Model failures at the boundary

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis)

Inject a per-test repository fake or state holder with explicit outcomes. Cover distinct app behavior for invalid request, unauthenticated, forbidden, missing, server/unavailable, timeout, connection failure, malformed response and cancellation; don't merely loop over status codes if the UI treats them differently. Assert the specific error, available retry or sign-in action, and that stale content isn't presented as fresh. Test client mapping of HTTP responses at the data boundary; use a real service contract test for actual server status and payload behavior.

Test fallback UI for errors the app handles. An uncaught composition exception fails the test. Compose does not catch it and render an application fallback.

## Loading, empty and validation states

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis)

Hold a fake request open. Assert the skeleton or progress indicator and disabled submission. Complete the request and check that content appears and loading ends. If an idling resource tracks the pending request, release it before waiting for idle. For an empty response, check the empty message and create action. For an upload failure, check the error and retry action.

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

Configure a fake to fail once and then succeed. Check the error, tap Retry, and check the result and request count. To test offline recovery, refresh while offline and assert failure or cached content. Reconnect, retry, and check that content returns. Use a device or controlled service to verify connectivity callbacks, transport interruption, background work, and provider integration. Use `waitUntil` for work outside the Compose clock. Release resources in teardown.

## Related References

- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Debugging & Troubleshooting](debugging.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/training/testing/fundamentals/strategies
