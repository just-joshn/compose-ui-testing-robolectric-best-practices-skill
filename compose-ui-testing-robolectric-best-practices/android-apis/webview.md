# WebView and embedded web content

## Table of Contents

1. [Choose the right layer](#choose-the-right-layer)
2. [Navigation, frames, and failures](#navigation-frames-and-failures)
3. [Security and diagnostics](#security-and-diagnostics)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choose the right layer

Sources: [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric), [Espresso-Web](https://developer.android.com/training/testing/espresso/web), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Use Robolectric to test loading, error, and retry UI around a fake WebView wrapper. Test the wrapper with the installed WebView provider on a device or emulator. Use a web test for behavior confined to the page.

Use Compose semantics to find the wrapper. On a device, use Espresso-Web's `onWebView().withElement(...).perform(...).check(...)` sequence to reach the page's DOM. Espresso-Web uses JavaScript. Forcing JavaScript on may reload the page and test a different configuration than production.

## Navigation, frames, and failures

Sources: [Espresso-Web](https://developer.android.com/training/testing/espresso/web), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Use a controlled test page with stable identifiers and explicit readiness, not an arbitrary sleep. Verify opening a page, native loading indicator to content, navigation/back, URL policy, error fallback and retry. If navigation invalidates an Espresso-Web element reference, reset the interaction and reselect; scope to the correct WebView when several exist.

Use the web or device test framework's frame APIs for nested or cross-origin frames, dynamic insertion, source changes, and lazy loading. Same-origin restrictions still apply. Test the host's response with a local page. Use the provider's sandbox and a supported flow to test provider-owned payment or sign-in content. Keep real credentials and payment data out of tests.

## Security and diagnostics

Sources: [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview), [WebView native bridge risks](https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges)

Keep JavaScript disabled unless needed, and never expose a JavaScript interface to untrusted content. Validate permitted schemes and hosts and open foreign links appropriately. Test the app's allow/deny decisions separately; exercise real navigation and bridges on device. Inspect the failing URL, page readiness, provider version and sanitized logs; capture only non-sensitive diagnostics. Avoid retrying every failure silently: assert the failure and the user-visible recovery path.

## Related References

- [Android System UI](system-ui.md)
- [Views, Espresso & UiAutomator Interoperability](../advanced/interoperability.md)
- [Android background work and offline data](background-work.md)

## Sources

- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/testing/espresso/web
- https://developer.android.com/develop/ui/views/layout/webapps/webview
- https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges
