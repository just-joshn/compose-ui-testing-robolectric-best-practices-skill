# Test tags

## Table of Contents

1. [JUnit categories](#junit-categories)
2. [Selection in Gradle](#selection-in-gradle)
3. [Organization](#organization)
4. [Related References](#related-references)
5. [Sources](#sources)

## JUnit categories

Sources: [JUnit Category](https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html), [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html)

JUnit 4 categories use marker classes or interfaces. Annotate a test class or method with one or more categories. `Modifier.testTag` identifies UI nodes for Compose finders. Verify category filtering with the project's Robolectric runner and Gradle task.

```kotlin
package example

interface Smoke
interface Slow
```

Import `org.junit.experimental.categories.Category` in the tests. Add `@Category(Smoke::class)` to `LoginTest`, then `@Category(Slow::class)` to its full-journey method to exclude that method from the fast run.

## Selection in Gradle

Sources: [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html), [Android command-line testing](https://developer.android.com/studio/test/command-line)

In the Android module's `build.gradle.kts`, configure the debug unit test task when AGP registers it. Change the task name for a different variant.

```kotlin
import org.gradle.api.tasks.testing.Test

tasks.withType<Test>().configureEach {
    if (name == "testDebugUnitTest") {
        useJUnit {
            includeCategories("example.Smoke")
            excludeCategories("example.Slow")
        }
    }
}
```

This runs smoke tests and excludes slow tests. Multiple includes match any listed category, then exclusions remove matching tests. For an intersection, define a category or suite for that set. `./gradlew :app:testDebugUnitTest --tests 'example.LoginTest'` selects a class. Check the reports for matched and skipped tests. JUnit Platform tags require a compatible platform and engine.

## Organization

Sources: [Gradle test grouping](https://docs.gradle.org/current/userguide/java_testing.html)

Choose a small documented vocabulary across speed, priority, feature, and pipeline (for example smoke, slow, auth, release). Run fast critical checks on changes and a broader suite separately. Do not silently quarantine flaky tests, duplicate meanings, or treat a category as proof of device coverage. Categories mark scope; separate tasks or CI configuration select it.

## Related References

- [Test annotations & organization](annotations.md)
- [Projects & dependencies](projects-dependencies.md)
- [Test Suite Structure](test-suite-structure.md)

## Sources

- https://junit.org/junit4/javadoc/4.13/org/junit/experimental/categories/Category.html
- https://docs.gradle.org/current/userguide/java_testing.html
- https://developer.android.com/studio/test/command-line
