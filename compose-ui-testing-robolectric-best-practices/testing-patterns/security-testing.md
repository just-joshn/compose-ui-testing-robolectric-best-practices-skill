# Security Testing

## Table of Contents

1. [Defensive UI assertions](#defensive-ui-assertions)
2. [Verify real enforcement](#verify-real-enforcement)
3. [Authorization boundary example](#authorization-boundary-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## Defensive UI assertions

Sources: [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use fake session and repository states to assert sign-out, expiry messaging, restricted actions, validation and redaction of sensitive details. Test input length boundaries and ordinary text display, including harmless special characters. Check recovery and reset screens show appropriate generic messages and never expose tokens. A fake clock tests client expiry handling, not server expiry or concurrent-session policy.

Test separate users and roles with isolated state. For each, assert the UI gives the intended access-denied or reauthentication state and does not display another user's data. Hiding a button is not authorization.

## Verify real enforcement

Sources: [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices), [Network security configuration](https://developer.android.com/privacy-and-security/security-config)

In an authorized isolated service environment, verify role and ownership decisions, session expiration and concurrent session policy, reset-token lifetime and single use, and applicable CSRF protections. Check expected response security headers and actual TLS configuration where relevant. Keep credentials out of source, logs and artifacts. Service tests—not Robolectric fakes—establish server enforcement.

Review and test the release manifest and network security configuration, exported component and URI-grant policy, private data storage and WebView configuration at their real integration boundaries. Browser-specific CSP, script execution and CSRF semantics require appropriate web/server tests; a Compose `Text` assertion cannot verify a WebView or backend. Do not treat absence of an error message as evidence of security. Use only defensive assertions; do not reproduce exploits.

## Authorization boundary example

Sources: [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

In an authorized **live service** environment, use distinct isolated users. This JUnit 4.13.2 example assumes app-specific `ownerApi` and `otherUserApi` clients with independently configured credentials and a contract returning 403 for a non-owner. It creates only test-owned data.

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Test

@Test fun nonOwnerCannotReadPrivateDocument() {
    val created = ownerApi.createPrivateDocument("Test document")
    assertEquals(201, created.status)
    val id = created.body.id
    try {
        assertEquals(200, ownerApi.getDocument(id).status)
        assertEquals(403, otherUserApi.getDocument(id).status)
    } finally {
        assertEquals(204, ownerApi.deleteDocument(id).status)
    }
}
```

Adapt the expected denial to the documented contract, including services that conceal existence with 404. In a separate Robolectric test inject an expired session and assert the sign-in prompt and absence of private content; that checks presentation, not server enforcement. Do not put real tokens or response bodies containing personal data in test output.

## Related References

- [API Testing](api-testing.md)
- [File Operations Testing](file-operations.md)

## Sources

- https://developer.android.com/privacy-and-security/security-best-practices
- https://developer.android.com/privacy-and-security/security-config
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
