# WebView and Embedded Web Content

## Table of Contents

1. [Choose the right layer](#choose-the-right-layer)
2. [Navigation, frames, and failures](#navigation-frames-and-failures)
3. [Security and diagnostics](#security-and-diagnostics)
4. [Related References](#related-references)
5. [Sources](#sources)

## Choose the right layer

Sources: [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric), [Espresso-Web](https://developer.android.com/training/testing/espresso/web), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Robolectric is appropriate for an app-owned WebView wrapper's loading, error, and retry UI with a fake boundary; it is not a browser engine. Use an instrumented device or emulator with an actual WebView for native-to-web integration. Use a web test for web-only behavior; neither an isolated web test nor fake wrapper validates the installed WebView provider.

Compose semantics find the native wrapper, not arbitrary DOM elements. On device, Espresso-Web can target a specific WebView and its DOM; use its documented `onWebView().withElement(...).perform(...).check(...)` sequence. It relies on JavaScript; forcing JavaScript on for a test may reload the page and can differ from production configuration.

## Navigation, frames, and failures

Sources: [Espresso-Web](https://developer.android.com/training/testing/espresso/web), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Use a controlled test page with stable identifiers and explicit readiness, not an arbitrary sleep. Verify opening a page, native loading indicator to content, navigation/back, URL policy, error fallback and retry. If navigation invalidates an Espresso-Web element reference, reset the interaction and reselect; scope to the correct WebView when several exist.

For embedded frames, nested or cross-origin pages, dynamic insertion, changed source and lazy loading, exercise the actual page in a suitable web or device test and use that harness's supported frame APIs. Do not assume Compose can traverse a DOM or that same-origin restrictions disappear. Test provider-owned payment or sign-in content only in the provider's approved sandbox and supported flow; avoid real credentials and sensitive payment data. A local replacement page verifies only the host's response, not provider behavior.

## Security and diagnostics

Sources: [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview), [WebView native bridge risks](https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges)

Keep JavaScript disabled unless needed, and never expose a JavaScript interface to untrusted content. Validate permitted schemes and hosts and open foreign links appropriately. Test the app's allow/deny decisions separately; exercise real navigation and bridges on device. Inspect the failing URL, page readiness, provider version and sanitized logs; capture only non-sensitive diagnostics. Avoid retrying every failure silently: assert the failure and the user-visible recovery path.

## Related References

- [Android System UI](system-ui.md)
- [Views, Espresso & UiAutomator Interoperability](../advanced/interoperability.md)
- [Android Background Work and Offline Data](background-work.md)

## Sources

- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/training/testing/espresso/web
- https://developer.android.com/develop/ui/views/layout/webapps/webview
- https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges
