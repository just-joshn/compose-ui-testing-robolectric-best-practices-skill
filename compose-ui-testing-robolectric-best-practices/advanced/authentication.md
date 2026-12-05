# Authentication testing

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

Use a dedicated environment and test accounts for integration tests. If the test does not cover the sign-in screen, authenticate through the supported API. Set up each client's credential store separately. Keep credentials and session files out of the repository and logs, and revoke sessions after use.

## Role and session fixtures

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Create fixtures for admin, member, guest, and anonymous states. Assert available and disabled actions, denial screens, and sign-in redirects. Verify authorization against the test backend. Give tests that write data separate accounts and records identified by shard and worker. Clean them up in teardown. Share a session only if tests leave it unchanged.

Test session refresh, expiry and failed refresh as explicit fake results, including a user-visible reauthentication path. For live integration sessions, validate freshness before reuse and regenerate expired credentials. Do not mask refresh defects by silently reauthenticating in the test that is intended to verify refresh.

## Login and external identity

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Use semantics to test successful sign-in, invalid credentials, required fields, password reset navigation, and sign-up. Put repeated finders and actions in a helper and keep assertions in each test.

Inject an identity gateway that returns success, cancellation, failure, or a challenge. Check how the app navigates or retries. Use a provider test tenant, backend tests, and a device to verify sign-in, callback state and redirects, token exchange, and system browser behavior. Keep MFA enabled in its integration tests. Keep authentication bypasses out of production and credentials out of examples.

## Troubleshooting

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

- If the login screen appears unexpectedly, install the fake before creating the ViewModel. Check whether setup resets the session.
- If integration tests return intermittent `401` responses, inspect session lifetime and account isolation without logging tokens.
- If the provider launches unexpectedly, replace the gateway before triggering the action.
- If a node is missing, inspect the semantics tree and wait for the expected state.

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

- [Complex authentication flow patterns](authentication-flows.md)
- [Third-party service testing](third-party.md)
- [Multi-user and collaboration testing](multi-user.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/synchronization
