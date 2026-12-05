# Test data factories & generators

## Table of Contents

1. [Builders and relationships](#builders-and-relationships)
2. [Scenarios and reproducibility](#scenarios-and-reproducibility)
3. [Seeding and cleanup](#seeding-and-cleanup)
4. [Related References](#related-references)
5. [Sources](#sources)

## Builders and relationships

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Kotlin data classes](https://kotlinlang.org/docs/data-classes.html)

Give factories defaults and let tests override them by name. Keep related records consistent, including totals and ownership. Use named factory functions or `copy` for traits such as sold out or featured.

```kotlin
data class Product(val id: String, val priceCents: Int, val stock: Int)
data class Order(val items: List<Product>) {
    val totalCents get() = items.sumOf { it.priceCents }
}
fun product(id: String = "p1") = Product(id, priceCents = 500, stock = 10)
val soldOut = product().copy(stock = 0)
val order = Order(listOf(product("p1"), product("p2").copy(priceCents = 900)))
```

Pass these values into a fresh repository fake or screen state. Assert the displayed result and callbacks. Test serialization, pricing, and network behavior with the client or service that implements them.

## Scenarios and reproducibility

Sources: [JUnit parameterized tests](https://junit.org/junit4/javadoc/4.13/org/junit/runners/Parameterized.html), [Robolectric configuration](https://robolectric.org/configuring/)

Use explicit cases for success, invalid input, empty, error, and loading. A table-driven loop is convenient for pure logic; use separate tests or a compatible parameterized Robolectric runner when independent reporting and setup are important. JUnit permits one `@RunWith` runner per class, so do not combine `Parameterized` and `RobolectricTestRunner` as two annotations; check the runner integration supported by your installed version.

Keep secrets and personal data out of JSON and CSV fixtures. Test parsing separately. For generated data, seed a generator per test and report the seed and version on failure. Keep specific regression and edge cases as fixed inputs.

## Seeding and cleanup

Sources: [Room database testing](https://developer.android.com/training/data-storage/room/testing-db), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Seed a per-test fake or in-memory database with factory values. For an actual integration API, use an authorized isolated test environment and record returned IDs for cleanup even on failure. Namespace IDs by run, fork, and test; do not use a timestamp alone or delete other runs' data. Rollback only protects writes made within the same transaction; otherwise use dedicated resources. See fixture guidance for lifecycle and the separate backend contract suite for real API behavior.

## Related References

- [Fixtures & hooks](fixtures-hooks.md)
- [Global setup & teardown](global-setup.md)
- [Test Suite Structure](test-suite-structure.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://kotlinlang.org/docs/data-classes.html
- https://junit.org/junit4/javadoc/4.13/org/junit/runners/Parameterized.html
- https://robolectric.org/configuring/
- https://developer.android.com/training/data-storage/room/testing-db
- https://docs.gradle.org/current/userguide/java_testing.html
