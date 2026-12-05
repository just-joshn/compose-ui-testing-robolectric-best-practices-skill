# Real-Time Data and Connections

## Table of Contents

1. [Model the stream boundary](#model-the-stream-boundary)
2. [Connection and recovery](#connection-and-recovery)
3. [Related References](#related-references)
4. [Sources](#sources)

## Model the stream boundary

Sources: [Android data layer](https://developer.android.com/topic/architecture/data-layer), [Compose state](https://developer.android.com/develop/ui/compose/state), [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test)

Inject a fresh stream fake before composing the screen. Use replaying state for the current connection status and start collecting one-off events before emitting them. Assert what changes: an incoming message appears, a reply has the expected payload, a price updates, or a collaborator's cursor appears. For SSE, emit ordered updates and check intermediate states when they matter.

Use the real client and a controlled server to test handshakes, frame encoding, subscriptions, SSE delivery, ordering, authentication, and connection errors. Test platform networking on a device when it affects behavior. Close collectors and connections in teardown.

This host test uses the [v2 Compose JUnit rule](../core/test-suite-structure.md#v2-apis). `ChatScreen` is an app-defined composable taking the latest message and an `onSend: (String) -> Unit` callback.

```kotlin
import androidx.compose.runtime.mutableStateOf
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
class ChatScreenTest {
    @get:Rule val rule = createComposeRule()

    @Test fun incomingMessageIsRendered() {
        val message = mutableStateOf("Connecting")
        rule.setContent { ChatScreen(message = message.value, onSend = {}) }
        rule.runOnIdle { message.value = "Alice: Hello" }
        rule.onNodeWithText("Alice: Hello").assertIsDisplayed()
    }
}
```

In a separate UI test, enter a reply and assert the callback payload.

## Connection and recovery

Sources: [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first)

Drive explicit connecting → connected → disconnected → reconnecting → connected states. Assert user-visible status, pending-send behavior, retry policy and the eventual restored data; test malformed input, duplicate or out-of-order updates according to the app's contract. Use an injected scheduler or test dispatcher to control retry/backoff, rather than sleeping. A Compose idle wait does not automatically wait for independent network jobs; coordinate those jobs or wait for a bounded observable condition.

To test cross-user synchronization, use a controlled backend and independently authenticated clients.

## Related References

- [Android Background Work and Offline Data](background-work.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Coroutines in Compose Tests](../testing-patterns/coroutines.md)

## Sources

- https://developer.android.com/topic/architecture/data-layer
- https://developer.android.com/develop/ui/compose/state
- https://developer.android.com/kotlin/flow/test
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/topic/architecture/data-layer/offline-first
