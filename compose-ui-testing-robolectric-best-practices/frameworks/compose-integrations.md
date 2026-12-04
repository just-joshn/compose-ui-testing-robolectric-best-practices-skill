# Compose Integrations

## Table of Contents

1. [Navigation Compose](#navigation-compose)
2. [Hilt](#hilt)
3. [Glance](#glance)
4. [A2UI](#a2ui)
5. [Related References](#related-references)
6. [Sources](#sources)

## Navigation Compose

Decouple the navigation code from your composable destinations to enable testing each composable in isolation, separate from the `NavHost` composable.

It is recommended to write tests that cover your app navigation requirements by testing the `NavHost`, navigation actions passed to your composables as well as your individual screen composables.

Wrap your app's `NavHost` in a composable which accepts a `NavHostController` as a parameter.

You can test your navigation implementation in multiple ways, by performing clicks on the UI elements and then either verifying the displayed destination or by comparing the expected route against the current route.

As you want to test your concrete app's implementation, clicks on the UI are preferable.

## Hilt

If you use Robolectric to test your UI layer, you can specify which application to use in the `robolectric.properties` file:

```properties
application = dagger.hilt.android.testing.HiltTestApplication
```

Alternatively, you can configure the application on each test individually by using Robolectric's `@Config` annotation:

```kotlin
@HiltAndroidTest
@Config(application = HiltTestApplication::class)
class SettingsScreenTest {

    @get:Rule var hiltRule = HiltAndroidRule(this)

    // Robolectric tests here.
}
```

## Glance

You can use any JVM-based Android unit testing framework, such as Robolectric, to provide the context.

## A2UI

The testing APIs simplify test setup while provisioning real `A2uiMessageProcessor` instances, running their coroutines bound to the Compose test environment.

## Related References

- [Component testing](../testing-patterns/component-testing.md)
- [Robolectric configuration](../core/configuration.md)
- [Test doubles](../architecture/test-doubles.md)

## Sources

- https://developer.android.com/develop/ui/compose/navigation#testing
- https://developer.android.com/training/dependency-injection/hilt-testing
- https://developer.android.com/develop/ui/compose/glance/testing
- https://developer.android.com/develop/ui/compose/agentic/testing
