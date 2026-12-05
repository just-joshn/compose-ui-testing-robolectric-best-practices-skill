# Navigation Compose Testing

## Table of Contents

1. [Screen and graph boundaries](#screen-and-graph-boundaries)
2. [Routes, links, and back stack](#routes-links-and-back-stack)
3. [Integration and environment](#integration-and-environment)
4. [Related References](#related-references)
5. [Sources](#sources)

## Screen and graph boundaries

Sources: [Testing Navigation Compose](https://developer.android.com/develop/ui/compose/navigation#testing), [Navigation testing](https://developer.android.com/guide/navigation/testing)

Test destination composables in isolation with parsed arguments and navigation callbacks; clicking a control should invoke the expected callback with the expected ID. Separately mount the real app `NavHost` with a `TestNavHostController` and `ComposeNavigator`, using a compatible `navigation-testing` dependency in the local test source set. The existing [Compose Integrations](compose-integrations.md#navigation-compose) example shows graph setup. Assert the start screen, click a navigation control, and verify destination content; inspecting the current route is an additional graph assertion, not a substitute for displayed UI.

## Routes, links, and back stack

Sources: [Testing Navigation Compose](https://developer.android.com/develop/ui/compose/navigation#testing), [Navigation deep links](https://developer.android.com/guide/navigation/design/deep-link), [Navigation back stack](https://developer.android.com/guide/navigation/backstack)

Cover route arguments and filters with representative IDs and query values, nested graphs and shared app chrome, navigation to and from a detail screen, and back-stack behavior. Assert the resulting screen or extracted typed route arguments; avoid relying on a destination's position. Test missing or invalid arguments against the app's actual documented fallback rather than inventing a universal 404 behavior.

For protected destinations, exercise signed-out and signed-in state via a fake session boundary and verify the app's redirect and intended return destination. This checks client routing, not server authorization. Separately validate real deep-link intent resolution, verified app links, external auth flows, and system back behavior on a device. Make transitions wait for observable UI state rather than an arbitrary delay.

## Integration and environment

Sources: [Android app modularization](https://developer.android.com/topic/modularization), [Test different screen sizes](https://developer.android.com/training/testing/different-screens), [Navigation testing](https://developer.android.com/guide/navigation/testing)

Use isolated screen tests for most form and loading states, graph tests for navigation decisions, and installed-app tests for manifest and dynamically delivered module behavior. A graph fake cannot prove app-link verification, module delivery, or backend/API response codes. Android Compose has no SSR, hydration, web middleware, HTML image optimization or browser history equivalent: test those in the actual web/server stack when relevant rather than labeling a Compose test as coverage.

Run the selected local variant during development and an installed representative build for platform integration. Keep variant-specific endpoints and credentials in test configuration rather than hardcoded secrets; reset test session data per test. Test layout and navigation at representative window sizes and locales.

## Related References

- [Compose Integrations](compose-integrations.md)
- [State and Lifecycle in Compose Tests](state-lifecycle.md)
- [Android System UI](../android-apis/system-ui.md)

## Sources

- https://developer.android.com/develop/ui/compose/navigation#testing
- https://developer.android.com/guide/navigation/testing
- https://developer.android.com/guide/navigation/design/deep-link
- https://developer.android.com/guide/navigation/backstack
- https://developer.android.com/topic/modularization
- https://developer.android.com/training/testing/different-screens
