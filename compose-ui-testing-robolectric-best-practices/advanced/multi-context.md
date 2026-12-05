# Multiple Windows and External Activities

## Table of Contents

1. [App surfaces and external launches](#app-surfaces-and-external-launches)
2. [Coordination and cleanup](#coordination-and-cleanup)
3. [Launch and return recipe](#launch-and-return-recipe)
4. [Related References](#related-references)
5. [Sources](#sources)

## App surfaces and external launches

Sources: [Android intents](https://developer.android.com/guide/components/intents-filters), [Android deep links](https://developer.android.com/training/app-links/deep-linking), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

For an in-app dialog or bottom sheet, open it, interact, dismiss it, and check that the original screen remains. For external help, sharing, or sign-in, inject a fake launcher before the action. Assert the requested destination and the originating screen's response to success, cancellation, or an unavailable handler.

Use device tests for Activity, browser, and chooser transitions, App Links verification, and intent resolution. Use a provider test environment for OAuth and validate provider state there. Test the app's interpretation of an incoming deep link separately.

## Coordination and cleanup

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

For an editor and preview, connect two state holders to a shared fake repository. Make an edit and assert the preview update or refresh. Use separate lifecycle owners where applicable. Wait for an observable result, close scenarios, and cancel collectors in teardown. Exercise OS multi-window scheduling on a device.

## Launch and return recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use the [authentication example's rule and imports](authentication.md#role-and-anonymous-access-recipe). Supply `HelpRoute`, `SignInRoute`, and a test launcher. The launcher records the destination and delivers a synthetic result through `complete`.

```kotlin
@Test fun unavailableExternalHelpShowsFallback() {
    val launcher = FakeLauncher()
    compose.setContent { HelpRoute(launcher) }
    compose.onNodeWithText("Open help").performClick()
    compose.runOnIdle {
        org.junit.Assert.assertEquals("https://example.com/help", launcher.destination)
        launcher.complete(HelpResult.UNAVAILABLE)
    }
    compose.onNodeWithText("Copy help link").assertIsDisplayed()
    compose.onNodeWithText("Settings").assertIsDisplayed()
}

@Test fun cancelledSignInReturnsToOrigin() {
    val launcher = FakeLauncher()
    compose.setContent { SignInRoute(launcher) }
    compose.onNodeWithText("Continue with identity provider").performClick()
    compose.runOnIdle { launcher.complete(SignInResult.CANCELLED) }
    compose.onNodeWithText("Sign in").assertIsDisplayed()
    compose.onNodeWithText("Welcome").assertDoesNotExist()
}
```

For an incoming redirect, supply a fixture that delivers the callback to the app and renders `CallbackRoute`.

```kotlin
@Test fun callbackResultOpensHome() {
    val callback = CallbackFixture(result = CallbackResult.Success("Ada"))
    compose.setContent { callback.CallbackRoute() }
    compose.runOnIdle { callback.deliverCallback("synthetic-callback") }
    compose.onNodeWithText("Welcome, Ada").assertIsDisplayed()
    compose.onNodeWithText("Sign in").assertDoesNotExist()
}
```

## Related References

- [Multi-User and Collaboration Testing](multi-user.md)
- [Authentication Testing](authentication.md)
- [Views, Espresso & UiAutomator Interoperability](interoperability.md)

## Sources

- https://developer.android.com/guide/components/intents-filters
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
