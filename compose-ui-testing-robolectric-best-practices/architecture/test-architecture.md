# Choosing Test Types: Robolectric or Device

## Table of Contents

1. [Recommendations](#recommendations)
2. [Robolectric UI Tests](#robolectric-ui-tests)
3. [Device Tests](#device-tests)
4. [Robolectric for Unit Tests](#robolectric-for-unit-tests)
5. [Source Sets](#source-sets)
6. [Layered Feature Coverage](#layered-feature-coverage)
7. [Related References](#related-references)
8. [Sources](#sources)

## Recommendations

You must decide whether Robolectric's implementation is good enough for each use case, but here are some recommendations:

- Use Robolectric for isolated UI behavior tests for components, feature or application tests. In general these tests check the state management and behavior of the UIs and don't interact with external dependencies.

- Use Robolectric to take screenshots when the pixel accuracy is not critical. For example, to test how a component reacts to different font sizes or themes.

## Robolectric UI Tests

Robolectric can also run UI tests such as Espresso or Compose tests.

Most UI tests don't interact with the framework and you can run them on Robolectric.

### Behavior Tests

You can run behavior tests on Robolectric as the fidelity needed for it is more than enough. For example, when a Compose test verifies that the UI has changed after clicking a button.

### Screenshot Tests

You can run other UI tests with Robolectric, such as screenshot tests. However the fidelity is lower as different devices render screens slightly differently.

Robolectric can take screenshots natively, but you need a third-party library to perform screenshot testing with it.

## Device Tests

Robolectric is not a complete replacement for an emulator because it doesn't support all the features and APIs. For example, Robolectric doesn't have a screen like an emulator does, and some APIs are only partially supported. However, it emulates enough parts of Android to run unit tests and most UI tests reliably.

In summary, Robolectric provides enough fidelity to run most UI tests but some cases will still require device tests, for example those related to system UI like edge-to-edge or picture-in-picture, or when relying on unsupported features, like `WebView`.

Instrumented tests: It is good practice to also run instrumented tests. That is, tests that run directly on-device.

### `ComposeTestRule.enableAccessibilityChecks`

Enables accessibility checks that will be run before every action that is expected to change the UI.

This requires API 34+ (Android U), and currently does not work on Robolectric.

## Robolectric for Unit Tests

Robolectric was conceived as a way to enable "unit testing" in Android apps. For example, you can simulate the launch of an Activity and test the logic inside it, calling all the lifecycle methods.

In most cases, only use Robolectric for unit testing as a last resort: with legacy code or when using APIs that depend on Android classes. When possible, refactor your code so that it's testable without Robolectric shadows, or test the feature using a different type of test, such as a UI test.

In general, if you implement a testable architecture you shouldn't need to use Robolectric for unit testing as your code should be testable in isolation, with no dependencies on the Android framework.

## Source Sets

You can convert an instrumented test to Robolectric by moving it to the `test` source set and setting up the Robolectric dependencies.

```kotlin
android {
  testOptions {
    unitTests {
      isIncludeAndroidResources = true
    }
  }
}
```

## Layered Feature Coverage

Sources: [Android testing strategies](https://developer.android.com/training/testing/fundamentals/strategies), [Android Robolectric guide](https://developer.android.com/training/testing/local-tests/robolectric)

Choose the lowest layer that proves the intended claim; there is no universal percentage or required duplication across layers.

| Feature or risk | Focused layer | Complement |
| --- | --- | --- |
| Required fields, formatting, business rules | Plain JVM unit tests | Compose component tests for messages, enabled state, callback and accessibility semantics |
| CRUD, pagination, authorization, response contracts | Service/API tests against the real service | Client integration tests and UI states using representative fakes |
| Search, empty results, loading or retry | Robolectric component/feature tests | Service tests for actual search and failures |
| Navigation, onboarding and retained state | Feature tests using real in-app navigation where supported | Device journey for OS, deep links and production-like lifecycle |
| Sign-in, checkout, third-party flows | Hermetic feature tests for app-side decisions | Small device end-to-end tests with controlled backend and provider sandbox |
| Responsive appearance and accessibility | Component tests at selected configurations | Device checks for rendering and system accessibility behavior |
| Real-time connection, OS UI, WebView or hardware | Device/integration or dedicated service tests | Fakes for deterministic app-side rendering only |

For inventory, test duplicate SKU and permissions at the backend, form validation and empty/list/confirmation UI locally, and a few manager/staff journeys with real wiring in a safe environment. Avoid testing every validation permutation through an end-to-end UI, or claiming a component fake validates a backend contract. Seeding through a test API can shorten integration setup but does not replace testing a user's creation flow where it is the subject.

## Related References

- [Configuration](../core/configuration.md)
- [Test Doubles: Shadows and Mocks](test-doubles.md)
- [Visual Regression Testing](../testing-patterns/visual-regression.md)
- [Accessibility Testing](../testing-patterns/accessibility.md)
- [CI/CD Integration](../infrastructure-ci-cd/ci-cd.md)

## Sources

- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/reference/kotlin/androidx/compose/ui/test/junit4/ComposeTestRule
- https://developer.android.com/training/testing/fundamentals/strategies
