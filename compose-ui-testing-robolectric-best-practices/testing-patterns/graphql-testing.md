# GraphQL Testing

## Table of Contents

1. [Response and operation coverage](#response-and-operation-coverage)
2. [Client and service layers](#client-and-service-layers)
3. [Partial response example](#partial-response-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## Response and operation coverage

Sources: [GraphQL specification: response](https://spec.graphql.org/October2021/#sec-Response), [GraphQL specification: operations](https://spec.graphql.org/October2021/#sec-Language.Operations)

Test named queries and mutations, typed variables, nested fields and expected values. An execution response can contain both partial `data` and `errors`; request errors can omit `data`. Assert the expected data and error paths together rather than treating a successful HTTP status as GraphQL success. Error extension codes are service-specific, not universally guaranteed.

For a mutation, check the submitted variables, resulting state and cleanup. Cover invalid variables, service-specific validation and authorization errors, partial results, null propagation and transport failures. Keep reusable operation documents or generated operation types instead of duplicating strings.

## Client and service layers

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [GraphQL specification: validation](https://spec.graphql.org/October2021/#sec-Validation)

In Robolectric, inject a fake repository returning explicit success, partial data, validation or authentication failure; assert the UI's rendering and retry action. Use a controlled server with the real client to verify operation name, variable names/types, serialization, authentication headers and decoding. Run schema and authorization checks against the real service in a dedicated environment. A fake error does not prove server authorization.

When data is null, inspect the errors and paths without logging credentials or sensitive data. For an unknown field, compare the operation against the deployed schema or an authorized schema artifact; introspection may be disabled. For ignored variables, check exact case, declarations, types and the client's serialized request.

## Partial response example

Sources: [GraphQL response](https://spec.graphql.org/October2021/#sec-Response), [GraphQL operations](https://spec.graphql.org/October2021/#sec-Language.Operations), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

For a **controlled-server JVM** client test, the app-specific fixture below exposes the real client's decoded response and the recorded request. Its operation document declares `$id: ID!` and selects `user { id name }`. The server fixture returns a user with a null name and an error at `user.name`; it is not a live schema or authorization test.

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

@Test fun partialDataAndErrorAreBothPreserved() {
    val response = graphFixture.queryUser(id = "42")
    assertEquals("UserById", graphFixture.recordedOperationName)
    assertEquals(mapOf("id" to "42"), graphFixture.recordedVariables)
    assertEquals("42", response.data!!.user!!.id)
    assertNull(response.data!!.user!!.name)
    assertEquals(listOf("user", "name"), response.errors.single().path)
}
```

For mutations, record the variables and verify returned state; on a dedicated live service, create a test-owned resource, query it, and clean it up in `finally`. Separately test invalid variables and authorization against that service's documented error contract.

## Related References

- [API Testing](api-testing.md)

## Sources

- https://spec.graphql.org/October2021/#sec-Response
- https://spec.graphql.org/October2021/#sec-Language.Operations
- https://spec.graphql.org/October2021/#sec-Validation
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
