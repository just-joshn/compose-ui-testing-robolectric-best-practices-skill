# Complex Authentication Flow Patterns

## Table of Contents

1. [Verification and password reset](#verification-and-password-reset)
2. [Session expiry and persistence](#session-expiry-and-persistence)
3. [Logout](#logout)
4. [Expiry and verification recipes](#expiry-and-verification-recipes)
5. [Related References](#related-references)
6. [Sources](#sources)

## Verification and password reset

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Use a fake account gateway to drive registration through “check your inbox”, then deliver a synthetic app-owned deep-link event and return verification success. Repeat with invalid, expired and already-used outcomes. For reset, cover request confirmation, valid link, mismatched or weak passwords, success and expired-link error; assert accessible text and navigation for each. Do not make production APIs return email tokens merely for tests.

The fake proves only app handling of supplied results. Test actual email delivery and reset/login with the new password against a controlled backend and private test inbox; separately exercise device intent resolution and verified App Links. Avoid public inboxes and never log links or credentials.

## Session expiry and persistence

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Inject an app clock and session gateway before creating the screen. Set the clock near expiry, assert the warning and extension button, return a refresh success and assert warning removal; also return failure or expire the session and assert sign-in. A Compose clock alone is not wall time or backend time.

For “remember me”, compare a new session-store instance backed by the same test storage with session-only state backed by memory. Activity recreation is not process death: test the actual storage implementation and process-restart behavior at the appropriate integration/device layer. Check that a protected screen no longer opens after session-only state is discarded.

## Logout

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Start signed in, sign out, assert the signed-out screen and that the injected credential store was cleared; attempt protected navigation again. For “sign out everywhere”, assert confirmation, a recorded gateway request, and success or failure UI. A fake request cannot establish that remote sessions were revoked: verify revocation across real test sessions in a backend integration test. Clean up test accounts and stores after each case.

## Expiry and verification recipes

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

These JUnit 4 test-body examples assume the same Robolectric Compose rule and imports as [Authentication Testing](authentication.md#role-and-anonymous-access-recipe). **Required app fixtures:** `SessionFixture` supplies a mutable injected wall clock, a scripted refresh outcome, and `SessionRoute`; `VerificationFixture` receives app-level link events and scripts verification outcomes. Their names are examples, not framework APIs. The app observes fixture changes and renders the quoted text.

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

For verification success, assert “Email verified”. Use separate fixtures for invalid and already-used links. `runOnIdle` delivers an app event, not a real Android intent or provider callback; the injected wall clock is distinct from the Compose animation clock.

## Related References

- [Authentication Testing](authentication.md)
- [Clock Control](clock-control.md)
- [Third-Party Service Testing](third-party.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
