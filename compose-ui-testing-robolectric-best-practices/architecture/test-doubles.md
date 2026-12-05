# Test Doubles: Shadows and Mocks

## Table of Contents

1. [Test APIs and Isolation](#test-apis-and-isolation)
2. [Test Data and Fakes](#test-data-and-fakes)
3. [No Mocking Frameworks Required](#no-mocking-frameworks-required)
4. [Shadows](#shadows)
5. [Compose Test Example](#compose-test-example)
6. [Custom Shadows](#custom-shadows)
7. [Mocking and Spying on Android Classes](#mocking-and-spying-on-android-classes)
8. [Activity Lifecycle](#activity-lifecycle)
9. [Threads and Executors](#threads-and-executors)
10. [Choosing the Service Boundary](#choosing-the-service-boundary)
11. [Related References](#related-references)
12. [Sources](#sources)

## Test APIs and Isolation

Unlike traditional emulator-based Android tests, Robolectric tests run inside a sandbox which allows the Android environment to be precisely configured to the desired conditions for each test, isolates each test from its neighbors, and extends the Android framework with test APIs which provide minute control over the Android framework's behavior and visibility of state for assertions.

While much of the Android framework will work as expected inside a Robolectric test, some Android components' regular behavior doesn't translate well to unit tests: hardware sensors need to be simulated, system services need to be loaded with test fixture data. In those cases, Robolectric provides a test double that's suitable for most unit testing scenarios.

## Test Data and Fakes

Test doubles are objects that look and act as components in your app but they're created in your test to provide a specific behavior or data.

There are various types of test doubles:

|  |  |
| --- | --- |
| Fake | A test double that has a "working" implementation of the class, but it is implemented in a way that makes it good for tests but unsuitable for production. Example: an in-memory database. Fakes don't require a mocking framework and are lightweight. They are preferred. |
| Mock | A test double that behaves how you program it to behave and that has expectations about its interactions. Mocks will fail tests if their interactions don't match the requirements that you define. Mocks are usually created with a mocking framework to achieve all this. Example: Verify that a method in a database was called exactly once. |
| Stub | A test double that behaves how you program it to behave but doesn't have expectations about its interactions. Usually created with a mocking framework. Fakes are preferred over stubs for simplicity. |
| Dummy | A test double that is passed around but not used, such as if you just need to provide it as a parameter. Example: an empty function passed as a click callback. |
| Spy | A wrapper over a real object which also keeps track of some additional information, similar to mocks. They are usually avoided for adding complexity. Fakes or mocks are therefore preferred over spies. |
| Shadow | Fake used in Robolectric. |

When tests have no control over the creation of the systems under test, replacing components for test doubles becomes more involved and requires the architecture of your app to follow a testable design.

A hermetic test avoids all external dependencies, such as fetching data from the internet. This improves reliability and performance.

## No Mocking Frameworks Required

An alternate approach to Robolectric is to use mock frameworks such as Mockito or to mock out the Android SDK. While this is a valid approach, it often yields tests that are essentially reverse implementations of the application code.

Robolectric allows a test style that is closer to black box testing, making the tests more effective for refactoring and allowing the tests to focus on the behavior of the application instead of the implementation of Android. You can still use a mocking framework along with Robolectric if you like.

## Shadows

Robolectric works by creating a runtime environment that includes the real Android framework code. This means when your tests or code under test calls into the Android framework, you get a more realistic experience as for the most part the same code is executed as would be on a real device. However, there are limitations:

- Android native code cannot execute on your development machine.

- There are no Android system services running on your development machine.

- Android includes next to no APIs suitable for testing.

Robolectric fills these gaps with a set of classes known as Shadows. Each shadow can modify or extend the behavior of a corresponding class in the Android OS.

You can also use Robolectric's fakes (called shadows) as dependencies for unit tests. For example, if your class uses a Bundle or you need to fake a Bluetooth connection.

Shadow classes always need a public no-arg constructor so that the Robolectric framework can instantiate them.

They are associated to the class that they Shadow with an `@Implements` annotation on the class declaration.

Shadow methods must be marked with the `@Implementation` annotation.

```java
@Implements(ImageView.class)
public class ShadowImageView extends ShadowView {
  @Implementation
  protected void setImageResource(int resId) {
    // Implementation goes here
  }
}
```

### Test APIs

Many test APIs are extensions to individual Android classes, and can be accessed using the `shadowOf()` method:

```kotlin
// Retrieve all the toasts that have been displayed
val toasts = shadowOf(application).shownToasts
```

Additional test APIs are accessible as static methods on special classes called shadows, which correspond to Android framework classes:

```kotlin
// Simulate a new display being plugged into the device
ShadowDisplayManager.addDisplay("xlarge-port")
```

## Compose Test Example

A typical UI test for Compose looks like this:

```kotlin
class MyComposeTest {

    @get:Rule val composeTestRule = createComposeRule()
    // use createAndroidComposeRule<YourActivity>() if you need access to
    // an activity

    @Test
    fun myTest() {
        // Start the app
        composeTestRule.setContent {
            MyAppTheme {
                MainScreen(uiState = fakeUiState, /*...*/)
            }
        }

        composeTestRule.onNodeWithText("Continue").performClick()

        composeTestRule.onNodeWithText("Welcome").assertIsDisplayed()
    }
}
```

## Custom Shadows

Custom shadows are structured much the same as normal shadow classes.

They must include the `@Implements` annotation on the class definition.

Your shadow class may also extend one of the stock Robolectric shadows if you like.

Custom Shadows get hooked up to Robolectric using the `@Config` annotation on the test class or test method, using the `shadows` array attribute.

It is important to note that methods called on the real object will still be intercepted and redirected by Robolectric.

Methods on your shadow class are able to call through to the Android OS code, using `Shadow.directlyOn()`.

If you would like your custom shadows to be applied to all tests in your suite or a certain package, you can configure shadows through the `robolectric.properties` file.

Note, by default `Shadows.shadowOf()` method will not work with custom shadows. You can instead use `Shadow.extract()` and cast the return value to the custom Shadow class you implemented.

Typically `@Implementation` methods should have the `protected` modifier. The intention is to reduce the API surface area of the Shadows; the test author should always call such methods on the Android framework class directly.

### Don't override `equals`, `hashCode` and `toString` in shadows

Avoid this unless you are mimicking behaviour in the class being shadowed.

To test equality for comparisons in tests prefer helpers or assertion library extensions.

Prefer adding a `describe()` method instead of shadowing `toString()`.

### Write high quality shadows that promote testing behavior rather than implementation

Rather than using shadows as glorified argument captors, prefer writing a shadow that encourages testing behaviour. For example, don't add a method that exposes registered listeners, rather add an `@Implementation` for a method that would invoke those listeners.

### Use Caution When Shadowing Your Own Code

Robolectric provides a lot of power which requires responsible usage. Shadows are ideal for testing interaction with the Android framework as the framework doesn't support dependency injection and makes liberal use of static code.

Before writing custom shadows for your own code, consider if you can't better refactor your code and use a popular mocking library such as Mockito.

## Mocking and Spying on Android Classes

DON'T mock or spy on Android classes that will be acted on by other Android code (e.g. `Context`, `SharedPreferences`, and many others). Stubbing is very brittle and can lead to breakages on Robolectric or Android Platform upgrades. The small exceptions to this rule are classes with very narrow responsibilities, such as event listeners.

DO test layout inflation in your Robolectric test and ensure that click listeners are set up correctly by testing the Activity and layout interaction directly, rather than mocking the `LayoutInflater` or providing an abstraction over the `View`.

## Activity Lifecycle

ActivityScenario provides APIs to start and drive an Activity's lifecycle state for testing. It works with arbitrary activities and works consistently across different versions of the Android framework.

This class is a replacement of ActivityController in Robolectric and ActivityTestRule in ATSL.

```java
try(ActivityScenario<MyActivity> scenario = ActivityScenario.launch(MyActivity.class)) {
  scenario.onActivity(activity -> {
    assertThat(activity.getSomething()).isEqualTo("something");
  });
}
```

### Robolectric 4.2 Deprecations

| Deprecated symbol | Replacement |
| --- | --- |
| Robolectric#setupActivity | ActivityScenario |

## Threads and Executors

DO limit the number of threads that are running during each test. Rogue threads often cause test pollution because they are not automatically cleaned up between tests.

Oftentimes threads are inadvertently spawned when using third-party libraries (e.g., for networking) or background processing components. One of the main sources of additional threads during tests are ExecutorServices that maintain thread pools.

If possible, mock dependent components that spawn threads, or use `MoreExecutors.directExecutor()`. If it's necessary to run multiple threads during a test, make sure to explicitly stop all threads and ExecutorServices to avoid test pollution.

## Choosing the Service Boundary

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies)

Choose the boundary according to the claim, not whether a service is owned by your team. A hermetic UI or feature test can fake your own repository as well as a third-party payment, email, analytics, maps, OAuth or feature-flag adapter. Use real app logic up to that boundary and a fresh configurable fake per test. A fake payment approval or decline proves only the app's response, not a transaction or provider behavior.

| Goal | Boundary and complementary coverage |
| --- | --- |
| Loading, empty, failure, retry or a rare flag state | Fake repository or adapter; assert user-visible state and meaningful requests |
| Serialization, auth headers, pagination, validation and API errors | Exercise the real client against a controlled server, then run service contract tests against the real implementation |
| Database queries and persistence | Test the real database implementation separately with isolated test data; seed and clean up owned records |
| OAuth, payment or email integration | Controlled provider sandbox and device/integration tests when supported; no real money or personal accounts |
| Critical sign-in or checkout journey | A small device end-to-end suite against a safe test environment, alongside fast hermetic tests |

Use recorded responses only after removing secrets and personal data; review and refresh fixtures against current contracts. A partial fake built from real responses still cannot prove the unmodified full integration. Avoid blanket “always mock external” or “never mock owned services”: each misses a useful test layer. Keep contract checks beyond matching top-level keys: include relevant status, types, validation, error shape and semantics. Separate fast per-change hermetic runs from intentionally configured integration runs; don't silently select real services based only on CI environment.

## Related References

- [Choosing Test Types: Robolectric or Device](test-architecture.md)
- [Coroutines in Compose Tests](../testing-patterns/coroutines.md)
- [Organizing Reusable Compose Test Code](helpers-vs-fixtures.md)
- [Error and Edge Case Testing](../debugging/error-testing.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles

- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/training/testing/local-tests/robolectric
- https://robolectric.org
- https://robolectric.org/best-practices
- https://robolectric.org/extending
- https://robolectric.org/javadoc/4.18/org/robolectric/shadows/ShadowView.html
- https://robolectric.org/androidx_test
- https://robolectric.org/upgrade_to_version_4/
- https://developer.android.com/reference/kotlin/androidx/test/core/app/ActivityScenario
- https://robolectric.org/writing-a-test
- https://robolectric.org/configuring
- https://developer.android.com/training/testing/fundamentals/strategies
