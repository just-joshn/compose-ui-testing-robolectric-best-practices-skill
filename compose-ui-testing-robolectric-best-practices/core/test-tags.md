# Test Tags

## Table of Contents

1. [JUnit categories](#junit-categories)
2. [Selection in Gradle](#selection-in-gradle)
3. [Organization](#organization)
4. [Related References](#related-references)
5. [Sources](#sources)

## JUnit categories

Sources: [JUnit Category](https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html), [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html)

JUnit 4 categories are classes or interfaces, not Compose `Modifier.testTag` semantics IDs and not Playwright title tags. They may be attached at class or method level, including multiple categories. Category selection depends on the runner and Gradle integration: verify discovery with your actual Robolectric runner and test task rather than assuming an annotation filters itself.

```kotlin
package example
import org.junit.Test
import org.junit.experimental.categories.Category

interface Smoke
interface Slow

@Category(Smoke::class)
class LoginTest {
    @Test fun login() { /* app-specific assertion */ }
    @Test @Category(Slow::class) fun fullJourney() { /* app-specific assertion */ }
}
```

## Selection in Gradle

Sources: [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html), [Android command-line testing](https://developer.android.com/studio/test/command-line)

Example Kotlin DSL in an Android module using Gradle's JUnit 4 test integration; target only the existing variant task, and confirm categories are honored by its runner:

```kotlin
import org.gradle.api.tasks.testing.Test

tasks.named<Test>("testDebugUnitTest") {
    useJUnit {
        includeCategories("example.Smoke")
        excludeCategories("example.Slow")
    }
}
```

This includes smoke and excludes slow; multiple include categories select alternatives, while include plus exclusion narrows the result. For more complex intersections, define a purpose-specific marker or supported suite rather than assuming Playwright regex syntax. `./gradlew :app:testDebugUnitTest --tests 'example.LoginTest'` filters by class, not category. Verify counts and skipped results in reports; a successful no-match or filtered run is not full-suite evidence. JUnit Platform tags require a compatible platform and engine setup; they are not interchangeable with JUnit 4 categories.

## Organization

Sources: [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html)

Choose a small documented vocabulary across speed, priority, feature, and pipeline (for example smoke, slow, auth, release). Run fast critical checks on changes and a broader suite separately. Do not silently quarantine flaky tests, duplicate meanings, or treat a category as proof of device coverage. Categories mark scope; separate tasks or CI configuration select it.

## Related References

- [Test Annotations & Organization](annotations.md)
- [Projects & Dependencies](projects-dependencies.md)
- [Test Suite Structure](test-suite-structure.md)

## Sources

- https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
