# Advanced Network Testing

## Table of Contents

1. [Choose the seam](#choose-the-seam)
2. [Conditional responses and retries](#conditional-responses-and-retries)
3. [Recorded data and network conditions](#recorded-data-and-network-conditions)
4. [Retry and conditional response recipe](#retry-and-conditional-response-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Choose the seam

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Inject a fake repository into Compose UI tests for loading, empty, success and error states. For request headers, method, body, serialization and response transformation, test the actual HTTP client against a controlled local server instead; a repository fake bypasses that entire path. Verify auth headers without printing credentials. Check that transformations, such as a displayed discount, happen at the intended layer.

For GraphQL, match operation name and variables at the client/server seam; include query results, mutation results, partial data with errors, and unknown operations. Fail unexpected requests rather than silently reaching the live network. Contract-test schemas and real service behavior separately.

## Conditional responses and retries

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Make a fresh fake per test: search “empty” returns no results, “error” returns a failure, and a normal query returns a known result. For retry, script two transient failures then success; assert the retry UI and final content, and verify the recorded request count. For loading, hold a controllable response until the test has asserted the loading indicator, then release it and assert the data. Coordinate injected coroutine schedulers or use bounded condition waits for external work; do not depend on real sleeps.

## Recorded data and network conditions

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Unlike browser HAR replay, an Android repository fake has no automatic traffic recording. Sanitized, versioned response fixtures can exercise parsers with a controlled server; avoid sensitive headers or real user data, and refresh contracts deliberately. Live fallback makes a test non-hermetic and can hide missing fixtures.

Simulate offline, timeout, slow response and recovery at the repository boundary for UI behavior. Test actual connectivity changes, bandwidth and OS network callbacks on a device or emulator with controlled network conditions; fake delays do not establish radio or throughput behavior. Restore network conditions and close servers in teardown.

## Retry and conditional response recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

With the JUnit 4 Robolectric Compose rule and imports in [Authentication Testing](authentication.md#role-and-anonymous-access-recipe), use an **app-owned** `SearchRepository` interface, `SearchResult` model, and `SearchRoute`. The route requests a search when “Search” is clicked and retries the same query on “Retry”; failures render “Search failed”. The fake is created per test and does not touch the network.

```kotlin
class ScriptedSearch : SearchRepository {
    val queries = mutableListOf<String>()
    override suspend fun search(query: String): SearchResult {
        queries += query
        return when {
            query == "empty" -> SearchResult.Empty
            query == "error" && queries.count { it == query } < 3 -> SearchResult.Error
            else -> SearchResult.Items(listOf("Result for: $query"))
        }
    }
}

@Test fun retryTwiceThenShowResult() {
    val repo = ScriptedSearch()
    compose.setContent { SearchRoute(repo) }
    compose.onNodeWithTag("search-input").performTextInput("error")
    compose.onNodeWithText("Search").performClick()
    compose.onNodeWithText("Search failed").assertIsDisplayed()
    compose.onNodeWithText("Retry").performClick()
    compose.onNodeWithText("Search failed").assertIsDisplayed()
    compose.onNodeWithText("Retry").performClick()
    compose.onNodeWithText("Result for: error").assertIsDisplayed()
    compose.runOnIdle { org.junit.Assert.assertEquals(listOf("error", "error", "error"), repo.queries) }
}
```

For asynchronous work outside Compose, synchronize with an idling resource or bounded `waitUntil` on observable state; the immediate fake above needs no sleep. Add separate `empty` and ordinary-query cases. HTTP headers, JSON serialization and GraphQL operation/variables are bypassed here; test them against a controlled server with the actual client.

## Related References

- [Third-Party Service Testing](third-party.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
