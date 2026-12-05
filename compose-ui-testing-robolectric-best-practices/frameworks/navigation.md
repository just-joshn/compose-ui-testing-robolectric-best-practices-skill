# Navigation Compose testing

## Table of Contents

1. [Screen and graph boundaries](#screen-and-graph-boundaries)
2. [Routes, links, and back stack](#routes-links-and-back-stack)
3. [Integration and environment](#integration-and-environment)
4. [Related References](#related-references)
5. [Sources](#sources)

## Screen and graph boundaries

Sources: [Testing Navigation Compose](https://developer.android.com/develop/ui/compose/navigation#testing), [Navigation testing](https://developer.android.com/guide/navigation/testing)

Test a destination composable with parsed arguments and a navigation callback. Click the control and assert the callback's ID. For graph behavior, use the app's `NavHost` with `TestNavHostController` and `ComposeNavigator`. Add compatible `navigation-testing` to the local test source set. See the [Navigation Compose setup](compose-integrations.md#navigation-compose). Check the start screen and click a control. Assert the destination content and check the route when it matters.

## Routes, links, and back stack

Sources: [Testing Navigation Compose](https://developer.android.com/develop/ui/compose/navigation#testing), [Navigation deep links](https://developer.android.com/guide/navigation/design/deep-link), [Navigation back stack](https://developer.android.com/guide/navigation/backstack)

Use representative IDs and query values for route arguments and filters. Check nested graphs, shared navigation controls, detail screens, and the back stack. Assert the screen or typed route arguments rather than a destination index. For missing or invalid arguments, check the app's documented fallback.

For protected destinations, exercise signed-out and signed-in state via a fake session boundary and verify the app's redirect and intended return destination. This checks client routing, not server authorization. Separately validate real deep-link intent resolution, verified app links, external auth flows, and system back behavior on a device. Make transitions wait for observable UI state rather than an arbitrary delay.

## Integration and environment

Sources: [Android app modularization](https://developer.android.com/topic/modularization), [Test different screen sizes](https://developer.android.com/training/testing/different-screens), [Navigation testing](https://developer.android.com/guide/navigation/testing)

Use isolated screen tests for form and loading states and graph tests for navigation choices. Install the app to verify manifest behavior and dynamic module delivery. Test HTTP status codes against the service. For a web component, test server-side rendering, hydration, middleware, image optimization, and browser history in its web stack.

Run the selected local variant during development and an installed representative build for platform integration. Keep variant-specific endpoints and credentials in test configuration rather than hardcoded secrets; reset test session data per test. Test layout and navigation at representative window sizes and locales.

## Related References

- [Compose Integrations](compose-integrations.md)
- [State and lifecycle in Compose tests](state-lifecycle.md)
- [Android System UI](../android-apis/system-ui.md)

## Sources

- https://developer.android.com/develop/ui/compose/navigation#testing
- https://developer.android.com/guide/navigation/testing
- https://developer.android.com/guide/navigation/design/deep-link
- https://developer.android.com/guide/navigation/backstack
- https://developer.android.com/topic/modularization
- https://developer.android.com/training/testing/different-screens
