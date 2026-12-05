# GraphQL testing

## Table of Contents

1. [Response and operation coverage](#response-and-operation-coverage)
2. [Client and service layers](#client-and-service-layers)
3. [Partial response example](#partial-response-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## Response and operation coverage

Sources: [GraphQL specification: response](https://spec.graphql.org/October2021/#sec-Response), [GraphQL specification: operations](https://spec.graphql.org/October2021/#sec-Language.Operations)

Test named queries and mutations with typed variables and nested fields. An execution response can contain both `data` and `errors`. A request error can omit `data`. Check returned values and error paths even on a successful HTTP status. Assert extension codes only where the service defines them.

For a mutation, check the submitted variables, resulting state and cleanup. Cover invalid variables, service-specific validation and authorization errors, partial results, null propagation and transport failures. Keep reusable operation documents or generated operation types instead of duplicating strings.

## Client and service layers

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [GraphQL specification: validation](https://spec.graphql.org/October2021/#sec-Validation)

In Robolectric, inject success, partial data, validation failure, or authentication failure. Check the UI result and retry action. Use the real client with a controlled server to check the operation name, variable names and types, serialization, authentication headers, and decoding. Test the schema and authorization against a dedicated service.

When data is null, inspect the errors and paths without logging credentials or sensitive data. For an unknown field, compare the operation against the deployed schema or an authorized schema artifact; introspection may be disabled. For ignored variables, check exact case, declarations, types and the client's serialized request.

## Partial response example

Sources: [GraphQL response](https://spec.graphql.org/October2021/#sec-Response), [GraphQL operations](https://spec.graphql.org/October2021/#sec-Language.Operations), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

In this JVM client test, the fixture exposes the decoded response and recorded request. The operation declares `$id: ID!` and selects `user { id name }`. Configure the test server to return a null name and an error at `user.name`.

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class GraphqlResponseTest {
    @Test fun partialDataAndErrorAreBothPreserved() {
        val response = graphFixture.queryUser(id = "42")
        assertEquals("UserById", graphFixture.recordedOperationName)
        assertEquals(mapOf("id" to "42"), graphFixture.recordedVariables)
        assertEquals("42", response.data!!.user!!.id)
        assertNull(response.data!!.user!!.name)
        assertEquals(listOf("user", "name"), response.errors.single().path)
    }
}
```

For mutations, record the variables and verify returned state; on a dedicated live service, create a test-owned resource, query it, and clean it up in `finally`. Separately test invalid variables and authorization against that service's documented error contract.

## Related References

- [API testing](api-testing.md)

## Sources

- https://spec.graphql.org/October2021/#sec-Response
- https://spec.graphql.org/October2021/#sec-Language.Operations
- https://spec.graphql.org/October2021/#sec-Validation
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
