# Test Data Factories & Generators

## Table of Contents

1. [Builders and relationships](#builders-and-relationships)
2. [Scenarios and reproducibility](#scenarios-and-reproducibility)
3. [Seeding and cleanup](#seeding-and-cleanup)
4. [Related References](#related-references)
5. [Sources](#sources)

## Builders and relationships

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Kotlin data classes](https://kotlinlang.org/docs/data-classes.html)

Use small, deterministic factories with readable defaults and explicit overrides; model relationships so totals and ownership remain consistent. Traits such as sold-out or featured are named factory functions or `copy` overrides, not mutable global state.

```kotlin
data class Product(val id: String, val priceCents: Int, val stock: Int)
data class Order(val items: List<Product>) {
    val totalCents get() = items.sumOf { it.priceCents }
}
fun product(id: String = "p1") = Product(id, priceCents = 500, stock = 10)
val soldOut = product().copy(stock = 0)
val order = Order(listOf(product("p1"), product("p2").copy(priceCents = 900)))
```

Pass these values into a fresh fake repository or screen state, and assert user-visible output and callbacks. Such a fake does not verify serialization, server pricing, or network behavior; cover contracts separately at the real boundary.

## Scenarios and reproducibility

Sources: [JUnit parameterized tests](https://junit.org/junit4/javadoc/4.13/org/junit/runners/Parameterized.html), [Robolectric configuration](https://robolectric.org/configuring/)

Use explicit cases for success, invalid input, empty, error, and loading. A table-driven loop is convenient for pure logic; use separate tests or a compatible parameterized Robolectric runner when independent reporting and setup are important. JUnit permits one `@RunWith` runner per class, so do not combine `Parameterized` and `RobolectricTestRunner` as two annotations; check the runner integration supported by your installed version.

Use checked-in JSON or CSV only for clear, non-sensitive examples and validate parsing separately. For generated data use a locally seeded generator, record seed and version in failure output, and avoid a global random generator shared between concurrent tests. Fixed edge cases remain essential; random-looking input alone is not coverage.

## Seeding and cleanup

Sources: [Room database testing](https://developer.android.com/training/data-storage/room/testing-db), [Gradle test execution](https://docs.gradle.org/current/userguide/java_testing.html)

Seed a per-test fake or in-memory database with factory values. For an actual integration API, use an authorized isolated test environment and record returned IDs for cleanup even on failure. Namespace IDs by run, fork, and test; do not use a timestamp alone or delete other runs' data. Rollback only protects writes made within the same transaction; otherwise use dedicated resources. See fixture guidance for lifecycle and the separate backend contract suite for real API behavior.

## Related References

- [Fixtures & Hooks](fixtures-hooks.md)
- [Global Setup & Teardown](global-setup.md)
- [Test Suite Structure](test-suite-structure.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://kotlinlang.org/docs/data-classes.html
- https://junit.org/junit4/javadoc/4.13/org/junit/runners/Parameterized.html
- https://robolectric.org/configuring/
- https://developer.android.com/training/data-storage/room/testing-db
- https://docs.gradle.org/current/userguide/java_testing.html
