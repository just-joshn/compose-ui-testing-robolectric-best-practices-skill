# Third-Party Service Testing

## Table of Contents

1. [Identity and payment](#identity-and-payment)
2. [Email and SMS](#email-and-sms)
3. [Analytics](#analytics)
4. [Payment outcome and analytics recipe](#payment-outcome-and-analytics-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Identity and payment

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Wrap provider SDKs in app-owned interfaces and inject fakes before constructing the screen. For OAuth or SSO, return known user profiles for each provider, cancellation and errors; assert welcome, retry and signed-out states. This does not verify provider identity, SAML assertions, callbacks or secure token exchange: use a test tenant and backend/device integration coverage.

For payment, script approved, declined, cancelled and pending outcomes and assert order confirmation or error UI. Record the intended amount and currency at the gateway; do not use real card data or real charges. A successful fake is not a payment or proof of provider capture. Verify SDK handoff and backend order/capture behavior with the provider's supported sandbox, including asynchronous completion.

## Email and SMS

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Script send and verification results at the account gateway. Enter a synthetic code or deliver a synthetic verification link to the app and assert confirmed, invalid, expired and resend states. These do not prove delivery, link ownership or code validity. Use isolated private test inboxes or provider test facilities for delivery integration; test actual deep-link resolution on a device. Avoid real personal data, public inboxes and logging secrets.

## Analytics

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Inject a no-op analytics implementation for unrelated tests. For tracking behavior, inject a recording fake, perform the purchase action and assert the event name and allowed properties, such as currency and amount, after the state transition. Check consent and absence of sensitive fields. A recorded local event does not prove network delivery or provider ingestion; check that in a controlled integration environment without polluting production analytics.

## Payment outcome and analytics recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

With the JUnit 4 Robolectric Compose rule and imports in [Authentication Testing](authentication.md#role-and-anonymous-access-recipe), these are **app-owned fixtures**: `PaymentFake` returns the next scripted result and records `amountMinor` and `currency`; `RecordingAnalytics` records locally; `CheckoutRoute` retries after a decline and records a purchase only after success. No SDK or payment-provider API is implied.

```kotlin
@Test fun declineThenApprovalRecordsOnePurchase() {
    val payment = PaymentFake(listOf(PaymentResult.Declined, PaymentResult.Approved))
    val analytics = RecordingAnalytics(consent = true)
    compose.setContent { CheckoutRoute(payment, analytics) }
    compose.onNodeWithText("Pay").performClick()
    compose.onNodeWithText("Payment declined").assertIsDisplayed()
    compose.onNodeWithText("Try again").performClick()
    compose.onNodeWithText("Order confirmed").assertIsDisplayed()
    compose.runOnIdle {
        org.junit.Assert.assertEquals(2, payment.requests.size)
        org.junit.Assert.assertTrue(payment.requests.all {
            it.amountMinor == 9999 && it.currency == "USD"
        })
        org.junit.Assert.assertEquals(1, analytics.events.count { it.name == "purchase" })
        org.junit.Assert.assertTrue(analytics.events.single().properties.keys
            .all { it in setOf("amountMinor", "currency") })
    }
}
```

Run a separate consent-disabled case asserting no event. Test cancelled and pending payment states without showing an order as confirmed. This fake neither charges nor verifies capture, consent enforcement by an SDK, or analytics ingestion.

## Related References

- [Authentication Testing](authentication.md)
- [Complex Authentication Flow Patterns](authentication-flows.md)
- [Advanced Network Testing](network-advanced.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/apis
