# Security testing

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

Use an authorized, isolated service environment to verify role and ownership rules, session expiry and concurrency, reset-token lifetime and single use, and applicable CSRF protections. Check expected response headers and TLS configuration. Keep credentials out of source, logs, and artifacts.

Review the release manifest and test exported components, URI grants, private storage, network security configuration, and WebView settings. Use web or server tests for browser content security policy, script execution, and CSRF. Assert the expected defensive behavior. A missing error message does not verify enforcement.

## Authorization boundary example

Sources: [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

In an authorized **live service** environment, use distinct isolated users. This JUnit 4.13.2 example assumes app-specific `ownerApi` and `otherUserApi` clients with independently configured credentials and a contract returning 403 for a non-owner. It creates only test-owned data.

```kotlin
import org.junit.Assert.assertEquals
import org.junit.Test

class DocumentAuthorizationTest {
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
}
```

Adapt the expected denial to the documented contract, including services that conceal existence with 404. In a separate Robolectric test inject an expired session and assert the sign-in prompt and absence of private content; that checks presentation, not server enforcement. Do not put real tokens or response bodies containing personal data in test output.

## Related References

- [API testing](api-testing.md)
- [File operations testing](file-operations.md)

## Sources

- https://developer.android.com/privacy-and-security/security-best-practices
- https://developer.android.com/privacy-and-security/security-config
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
