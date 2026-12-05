# Real-Time Data and Connections

## Table of Contents

1. [Model the stream boundary](#model-the-stream-boundary)
2. [Connection and recovery](#connection-and-recovery)
3. [Related References](#related-references)
4. [Sources](#sources)

## Model the stream boundary

Sources: [Android data layer](https://developer.android.com/topic/architecture/data-layer), [Compose state](https://developer.android.com/develop/ui/compose/state), [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test)

Replace an app-owned repository or transport with a per-test fake stream before mounting the screen. Start collection before emitting events; use a replaying state holder for current connection state and a deliberate event mechanism for individual messages. Assert both rendered updates and outbound commands: a chat message from Alice appears, sending a reply captures its payload, a live price changes from its previous value, and a collaborator's cursor/name is displayed. For event streams such as SSE, deliver multiple ordered updates and verify the final value as well as behavior where intermediate events matter.

Fake notification events and server messages test client handling only. They do not demonstrate a WebSocket handshake, frame protocol, subscription, SSE streaming, ordering over a real network, or backend delivery. Exercise the real client against a controlled test server for serialization, authentication, connection lifecycle, and error handling; use a device/network integration test where platform behavior matters. Clean up collectors and connections at teardown.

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

This deliberately tests only rendering; use a separate test to enter a reply and assert the captured callback payload, and an integration test for actual frames.

## Connection and recovery

Sources: [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first)

Drive explicit connecting → connected → disconnected → reconnecting → connected states. Assert user-visible status, pending-send behavior, retry policy and the eventual restored data; test malformed input, duplicate or out-of-order updates according to the app's contract. Use an injected scheduler or test dispatcher to control retry/backoff, rather than sleeping. A Compose idle wait does not automatically wait for independent network jobs; coordinate those jobs or wait for a bounded observable condition.

Keep fakes deterministic and per test; don't manufacture an “open” event on an object that has no connection. Verify retries and protocol errors at the transport integration layer and cross-user synchronization against a controlled backend with independently authenticated clients.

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
