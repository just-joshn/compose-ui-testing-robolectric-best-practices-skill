# Third-party service testing

## Table of Contents

1. [Identity and payment](#identity-and-payment)
2. [Email and SMS](#email-and-sms)
3. [Analytics](#analytics)
4. [Payment outcome and analytics recipe](#payment-outcome-and-analytics-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Identity and payment

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Wrap provider SDKs in app-owned interfaces. Inject a fake before creating the screen. For OAuth or single sign-on, return known profiles, cancellations, and errors. Assert welcome, retry, and signed-out states. Use a test tenant with device and backend tests for provider identity, SAML assertions, callbacks, and token exchange.

Script approved, declined, cancelled, and pending payments. Check confirmation or error UI and record the requested amount and currency. Use the provider's sandbox to check SDK handoff, order creation, capture, and asynchronous completion. Keep real card data and charges out of tests.

## Email and SMS

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Android deep links](https://developer.android.com/training/app-links/deep-linking)

Script send and verification results at the account gateway. Enter a test code or deliver a test link and check confirmation, invalid and expired codes, and resend. Use private test inboxes or the provider's test tools to verify delivery, link ownership, and code validity. Verify deep links on a device. Keep personal data and secrets out of fixtures and logs.

## Analytics

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use a no-op analytics implementation in tests that do not check events. To test tracking, perform the purchase with a recording fake and check the event name and allowed properties after success. Verify consent and check for sensitive fields. Use an isolated integration environment to verify network delivery and provider ingestion.

## Payment outcome and analytics recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use the rule and imports in the [authentication example](authentication.md#role-and-anonymous-access-recipe). Supply `PaymentFake` to return the next result and record `amountMinor` and `currency`. `RecordingAnalytics` stores events in memory. `CheckoutRoute` retries after a decline and records a purchase only on approval.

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

Test consent disabled and assert no event. In cancelled and pending payment states, assert that the app does not confirm the order. Check SDK consent enforcement separately.

## Related References

- [Authentication testing](authentication.md)
- [Complex authentication flow patterns](authentication-flows.md)
- [Advanced network testing](network-advanced.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/app-links/deep-linking
- https://developer.android.com/develop/ui/compose/testing/apis
