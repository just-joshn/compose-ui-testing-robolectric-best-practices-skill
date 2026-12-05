# Multiple Windows and External Activities

## Table of Contents

1. [App surfaces and external launches](#app-surfaces-and-external-launches)
2. [Coordination and cleanup](#coordination-and-cleanup)
3. [Launch and return recipe](#launch-and-return-recipe)
4. [Related References](#related-references)
5. [Sources](#sources)

## App surfaces and external launches

Sources: [Android intents](https://developer.android.com/guide/components/intents-filters), [Android deep links](https://developer.android.com/training/app-links/deep-linking), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Browser tabs and popups have no one-to-one Compose equivalent. Test an in-app dialog, bottom sheet or support surface through its semantics: open, interact, dismiss, and confirm the original screen remains. For external help, sharing or sign-in, inject an app-owned launcher, record the requested destination, and return success, cancellation, or unavailable; assert the fallback (for example copy-link) and the originating screen's state. Set up the fake before the triggering action.

An asserted launch request is not proof that an external app opened or returned a result. Use an instrumented device test for actual Activity, browser or chooser transitions, and provider-backed tests for OAuth. Test the app's incoming deep-link handling independently; system link verification and resolution need a device. Do not change the production launch behavior just to keep the test in one window.

## Coordination and cleanup

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

For an editor and preview, connect two app state holders to a shared fake repository, edit, and assert the preview's observed update or explicit refresh. This only checks app-level coordination, not multi-window OS scheduling. Use separate state holders and lifecycle owners where applicable; close scenarios and cancel collectors in teardown. Wait for an observable condition instead of sleeping. Multi-user isolation and real collaboration are separate concerns.

## Launch and return recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

With the JUnit 4 Robolectric Compose rule and imports in [Authentication Testing](authentication.md#role-and-anonymous-access-recipe), provide an **app-owned** `FakeLauncher` and `HelpRoute`: clicking “Open help” records the destination and shows “Opening help”; `complete` delivers the app's simulated result. `HelpResult`, `destination` and `complete` are fixture APIs, not Android APIs.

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

The fixture overloads `complete` for the two app-owned result types. For an incoming redirect, assume the app-owned `CallbackFixture` exposes `deliverCallback` and renders `CallbackRoute`:

```kotlin
@Test fun callbackResultOpensHome() {
    val callback = CallbackFixture(result = CallbackResult.Success("Ada"))
    compose.setContent { callback.CallbackRoute() }
    compose.runOnIdle { callback.deliverCallback("synthetic-callback") }
    compose.onNodeWithText("Welcome, Ada").assertIsDisplayed()
    compose.onNodeWithText("Sign in").assertDoesNotExist()
}
```

Neither synthetic delivery nor the launcher fake confirms intent resolution, provider state validation, or a real browser return.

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
