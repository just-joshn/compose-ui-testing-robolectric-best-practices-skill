# API Testing

## Table of Contents

1. [Choose the boundary](#choose-the-boundary)
2. [Contracts and workflows](#contracts-and-workflows)
3. [Service workflow example](#service-workflow-example)
4. [Troubleshooting](#troubleshooting)
5. [Related References](#related-references)
6. [Sources](#sources)

## Choose the boundary

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies)

Use a fresh fake repository in a Compose/Robolectric test to control loading, empty, populated, validation, unauthorized, forbidden, missing, conflict, rate-limited and unavailable states. Assert visible messages, enabled actions and the request parameters captured at the app boundary. Exercise retry with a fake that fails once then succeeds; assert the attempt count and final state. This verifies the client's reaction, not HTTP serialization or server enforcement.

Test the real HTTP client separately against a controlled test server: check method, path, query, headers, JSON or form body and response mapping. Test the deployed service in a dedicated contract/integration suite. Separate credentials and roles in fixtures; inject test-only configuration and secrets from the environment, never source control or logs.

## Contracts and workflows

Sources: [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

- Cover GET/list pagination, filtering and sorting, POST creation, PUT replacement, PATCH partial updates and DELETE; assert the documented status, important headers, body fields and types, including nested collections and timestamps. Handle empty bodies without assuming JSON.
- Assert expected validation, authentication, permission, missing, conflict, unprocessable and rate-limit responses, including retry metadata where the contract specifies it. Do not assume all services use identical status codes.
- For multi-step orders or publish workflows, create isolated resources, use returned IDs, verify state transitions and side effects, and clean up in teardown even on failure. Do not rely on test order or fixed shared IDs.
- Seed a dedicated test environment through an API when testing UI consumption; use the UI to create data when creation itself is under test. Use server-side checks for persistence, uploads, webhooks and authorization. A fake request or visible success message cannot establish these.
- Validate full response schemas where supported by the service's contract; use focused field assertions for small contracts. For multipart uploads verify name, MIME type, bytes and size at the client boundary, then separately test actual server acceptance and rejection.

## Service workflow example

Sources: [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

This JUnit 4.13.2 **live service** test uses an app-specific `testApi` fixture, not an Android or JUnit API. `createItem`, `getItem`, `updateItem` and `deleteItem` return responses with the indicated fields; configure a dedicated test service and credentials in the fixture. The contract here specifies 201, 200, 204 and 404; yours may differ.

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

@Test fun createUpdateReadAndCleanup() {
    val created = testApi.createItem(title = "Hammer")
    assertEquals(201, created.status)
    val id = created.body.id
    try {
        val updated = testApi.updateItem(id, title = "Claw hammer")
        assertEquals(200, updated.status)
        val fetched = testApi.getItem(id)
        assertEquals(200, fetched.status)
        assertTrue(fetched.contentType.startsWith("application/json"))
        assertEquals("Claw hammer", fetched.body.title)
    } finally {
        assertEquals(204, testApi.deleteItem(id).status)
    }
    assertEquals(404, testApi.getItem(id).status)
}
```

Add service-specific validation and separate unauthenticated and restricted-role cases; check each documented status and error shape. A controlled-server test of the real client should also capture methods, serialized bodies and headers. This live workflow tests persistence only in the configured environment; it does not test Compose rendering.

## Troubleshooting

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Connection failures: verify endpoint, server availability and CI configuration. Unexpected 401: check which test client owns the credentials; do not assume a UI session shares them. JSON parsing failures: inspect status and content type first, and redact diagnostics. CI-only failures often indicate shared data, missing secrets or inconsistent service versions; isolate and clean up fixtures.

## Related References

- [GraphQL Testing](graphql-testing.md)
- [File Upload and Download Testing](file-upload-download.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/fundamentals/strategies
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
