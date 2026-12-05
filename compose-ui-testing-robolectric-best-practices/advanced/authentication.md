# Authentication Testing

## Table of Contents

1. [Choosing the boundary](#choosing-the-boundary)
2. [Role and session fixtures](#role-and-session-fixtures)
3. [Login and external identity](#login-and-external-identity)
4. [Troubleshooting](#troubleshooting)
5. [Role and anonymous access recipe](#role-and-anonymous-access-recipe)
6. [Related References](#related-references)
7. [Sources](#sources)

## Choosing the boundary

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

For a screen that requires a signed-in user, inject a fresh in-memory session before creating its ViewModel or composing the screen. This avoids repeating login or saving real credentials. Start with an anonymous session to test login, signup, public screens, and protected navigation. Assert the destination or visible error.

For a small integration suite, use a dedicated test environment and test accounts; authenticate through the supported API when UI login is not under test. Avoid assuming that a session created by one client automatically populates another client's credential store. Keep credentials and session artifacts out of source control and logs; expire and clean them up.

## Role and session fixtures

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Create independent fixtures for admin, member, guest, and anonymous states. Test visible and disabled actions, denied screens, and sign-in redirects. UI gating is not authorization: verify enforcement separately against the real test backend. Mutating parallel tests need isolated accounts and data; include both shard and worker identity in allocations, and clean up in teardown. A shared read-only session is appropriate only if it remains immutable.

Test session refresh, expiry and failed refresh as explicit fake results, including a user-visible reauthentication path. For live integration sessions, validate freshness before reuse and regenerate expired credentials. Do not mask refresh defects by silently reauthenticating in the test that is intended to verify refresh.

## Login and external identity

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Drive labels and buttons through semantics: valid login, invalid credentials, required field errors, forgot-password navigation, and signup. A small login helper can centralize finders and actions, but assertions should remain visible in each test.

For OAuth, SSO, and MFA, inject an app-owned identity gateway returning success, cancellation, failure, or challenge; verify screen transitions and retries. This does not test provider authentication, callback validation, token exchange, or system browser behavior. Cover those with a dedicated provider test tenant and device/backend integration tests, including state and redirect validation. MFA should not be disabled in all integration coverage. Do not add production-accessible authentication bypass endpoints or embed credentials in examples.

## Troubleshooting

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

- An unexpected login screen: check the fake was installed before ViewModel construction and is not reset between setup and composition.
- An intermittent 401 in integration: inspect session lifetime and account isolation without logging tokens.
- A provider launches unexpectedly: replace the gateway before the action, rather than trying to intercept an external browser after launch.
- A missing node: inspect the semantics tree and wait for observable state, not a fixed sleep.

## Role and anonymous access recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Supply the app's `SessionStore`, which takes a nullable `Role`, and `UsersRoute`, which renders the management screen, denial, or sign-in. Use a fresh store per test. This example uses the v1 rule. See [Configuration](../core/configuration.md) for dependency versions.

In the test class, import `androidx.compose.ui.test.*`, `androidx.compose.ui.test.junit4.createComposeRule`, `org.junit.Rule`, `org.junit.Test`, `org.junit.runner.RunWith`, and `org.robolectric.RobolectricTestRunner`. Annotate the class with `@RunWith(RobolectricTestRunner::class)`.

```kotlin
@get:Rule val compose = createComposeRule()

@Test fun adminCanManageUsers() {
    val session = SessionStore(Role.ADMIN)
    compose.setContent { UsersRoute(session) }
    compose.onNodeWithText("User Management").assertIsDisplayed()
    compose.onNodeWithText("Remove user").assertIsEnabled()
}

@Test fun guestIsDenied() {
    val session = SessionStore(Role.GUEST)
    compose.setContent { UsersRoute(session) }
    compose.onNodeWithText("Access denied").assertIsDisplayed()
    compose.onNodeWithText("Remove user").assertDoesNotExist()
}

@Test fun anonymousIsAskedToSignIn() {
    compose.setContent { UsersRoute(SessionStore(null)) }
    compose.onNodeWithText("Sign in").assertIsDisplayed()
}
```

Add a member case using the app's permission rules. Verify denial against the test backend separately.

## Related References

- [Complex Authentication Flow Patterns](authentication-flows.md)
- [Third-Party Service Testing](third-party.md)
- [Multi-User and Collaboration Testing](multi-user.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/synchronization
