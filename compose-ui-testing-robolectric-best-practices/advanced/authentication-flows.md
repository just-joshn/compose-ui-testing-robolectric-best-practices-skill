# Complex authentication flow patterns

## Table of Contents

1. [Verification and password reset](#verification-and-password-reset)
2. [Session expiry and persistence](#session-expiry-and-persistence)
3. [Logout](#logout)
4. [Expiry and verification recipes](#expiry-and-verification-recipes)
5. [Related References](#related-references)
6. [Sources](#sources)

## Verification and password reset

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Use a fake account gateway to register until the screen asks the user to check their inbox. Deliver a test deep link and return verification success. Also test invalid, expired, and used links. For password reset, check request confirmation, valid and expired links, mismatched or weak passwords, and successful reset. Assert accessible text and the destination screen in each case. Do not change the production API to return verification tokens for tests.

Use a test backend and a private inbox to verify email delivery, password reset, and sign-in with the new password. Check App Links verification and intent resolution on a device. Keep links and credentials out of logs.

## Session expiry and persistence

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Inject a wall clock and session gateway before creating the screen. Set the clock near expiry and check for the warning and extension button. Return a successful refresh and check that the warning disappears. On failed refresh or expiry, check that the app asks the user to sign in. `mainClock` drives Compose frames rather than session timestamps.

For "remember me", reopen the session store against the same storage and check that the session survives. For a memory-only session, discard it and check that the protected screen no longer opens. Test the storage implementation in an integration test and process restart on a device. Recreating an activity leaves the process alive.

## Logout

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Sign out and assert that the app displays the signed-out screen and clears the injected credential store. Try opening a protected screen again. For "sign out everywhere", check the confirmation, gateway request, and result. Verify revocation across test sessions against the backend. Clean up test accounts and stores after each case.

## Expiry and verification recipes

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use the rule and imports in the [authentication example](authentication.md#role-and-anonymous-access-recipe). Supply `SessionFixture` with an injected wall clock, a refresh result, and `SessionRoute`. Supply `VerificationFixture` with a way to deliver a link event and set its result. The app should observe fixture changes and render the labels below.

```kotlin
@Test fun refreshFailureRequiresSignIn() {
    val fixture = SessionFixture(expiresInSeconds = 60, refreshSucceeds = false)
    compose.setContent { fixture.SessionRoute() }
    compose.onNodeWithText("Session expiring").assertIsDisplayed()
    compose.onNodeWithText("Extend session").performClick()
    compose.onNodeWithText("Session expired").assertIsDisplayed()
    compose.onNodeWithText("Sign in").assertIsDisplayed()
}

@Test fun refreshSuccessKeepsProtectedScreen() {
    val fixture = SessionFixture(expiresInSeconds = 60, refreshSucceeds = true)
    compose.setContent { fixture.SessionRoute() }
    compose.onNodeWithText("Session expiring").assertIsDisplayed()
    compose.onNodeWithText("Extend session").performClick()
    compose.onNodeWithText("Session expiring").assertDoesNotExist()
    compose.onNodeWithText("Account").assertIsDisplayed()
}

@Test fun verificationLinkCanExpire() {
    val fixture = VerificationFixture(result = VerificationResult.EXPIRED)
    compose.setContent { fixture.VerificationRoute() }
    compose.onNodeWithText("Check your email").assertIsDisplayed()
    compose.runOnIdle { fixture.deliverLink("synthetic-link") }
    compose.onNodeWithText("Link expired").assertIsDisplayed()
    compose.onNodeWithText("Resend").performClick()
    compose.onNodeWithText("Check your email").assertIsDisplayed()
}
```

Assert "Email verified" for success. Use separate fixtures for invalid and used links. The `runOnIdle` block delivers the event to the app directly. It bypasses Android intent resolution and the provider callback.

## Related References

- [Authentication testing](authentication.md)
- [Clock Control](clock-control.md)
- [Third-party service testing](third-party.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
