# Advanced network testing

## Table of Contents

1. [Choose what to replace](#choose-what-to-replace)
2. [Conditional responses and retries](#conditional-responses-and-retries)
3. [Recorded data and network conditions](#recorded-data-and-network-conditions)
4. [Retry and conditional response recipe](#retry-and-conditional-response-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Choose what to replace

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Inject a fake repository into Compose UI tests for loading, empty, success and error states. For request headers, method, body, serialization and response transformation, test the actual HTTP client against a controlled local server instead; a repository fake bypasses that entire path. Verify auth headers without printing credentials. Check that transformations, such as a displayed discount, happen at the intended layer.

Match the GraphQL operation name and variables on the test server. Cover queries, mutations, partial data with errors, and unknown operations. Reject unexpected requests. Test schemas and service behavior separately.

## Conditional responses and retries

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Create a fake per test. Return no results for "empty", fail for "error", and return a known result for an ordinary query. Script two failures before success to test retry. Check retry UI, final content, and request count. Hold a response until the loading indicator appears, then release it and check the result. Control the coroutine scheduler or wait for external work with a bounded condition.

## Recorded data and network conditions

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

A repository fake does not record network traffic. To test parsing, serve sanitized response fixtures from a controlled server. Version the fixtures and refresh them when the API contract changes. Remove sensitive headers and user data. Fail when a fixture is missing instead of forwarding to the live service.

Simulate offline, timeout, slow response and recovery at the repository boundary for UI behavior. Test actual connectivity changes, bandwidth and OS network callbacks on a device or emulator with controlled network conditions; fake delays do not establish radio or throughput behavior. Restore network conditions and close servers in teardown.

## Retry and conditional response recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use the rule and imports in the [authentication example](authentication.md#role-and-anonymous-access-recipe). Supply `SearchRepository`, `SearchResult`, and `SearchRoute` from the app. "Search" starts the request, "Retry" repeats it, and failures display "Search failed".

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

Add separate empty and successful query cases. If your repository completes outside Compose, use an idling resource or a bounded `waitUntil` for an observable result.

## Related References

- [Third-party service testing](third-party.md)
- [Synchronization & Waiting](../core/synchronization.md)
- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
