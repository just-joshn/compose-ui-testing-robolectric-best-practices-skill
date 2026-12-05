# State and Lifecycle in Compose Tests

## Table of Contents

1. [Observable state and forms](#observable-state-and-forms)
2. [Asynchrony, overlays, and transitions](#asynchrony-overlays-and-transitions)
3. [Injection and restoration](#injection-and-restoration)
4. [Related References](#related-references)
5. [Sources](#sources)

## Observable state and forms

Sources: [Compose state](https://developer.android.com/develop/ui/compose/state), [Compose testing](https://developer.android.com/develop/ui/compose/testing), [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test)

Test observable output rather than internal state-holder implementation. For shared cart or theme state, interact on one screen, navigate, and assert the badge or theme-dependent UI remains correct. For pure calculations, unit-test the state holder directly; UI correctness alone does not prove all state transitions. Supply state and events to stateless components, and test both displayed value and callback. Include empty, disabled, boundary, and content-slot cases.

For forms exercise empty submit, invalid and corrected input, blur validation if the app uses it, password confirmation, checkboxes, dynamic add/remove fields, and enabled submission. Hold a fake async validator in a pending state to check its loading indicator, then complete it and verify availability or error. Test success and failure outcomes rather than blindly assuming navigation means a server accepted a request.

## Asynchrony, overlays, and transitions

Sources: [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Compose animations testing](https://developer.android.com/develop/ui/compose/animation/testing)

Test derived totals and counter changes through semantics; for debounced search use a controlled scheduler and capture requests, then verify the latest response wins when earlier work completes late. Compose's clock is not a general network clock. Register idling resources or wait on a bounded external condition when work is outside Compose.

Exercise menus, dropdown selection, autocomplete, dialogs (confirm and cancel), sort and pagination, snackbars, and multi-step forms using their visible semantics. Dialogs or popups can be separate roots: inspect the semantics tree instead of assuming a parent-child relationship. Check keyboard/focus and dismissal where supported. For timed disappearance or an animation intermediate frame, control the test clock; also assert the final state. Do not disable animations in a test intended to verify them.

For loading, empty, error and retry, make a deterministic fake fail once then succeed. Assert the fallback and restored content; don't assume Compose has a React-style error boundary for arbitrary exceptions. Check observable cleanup by leaving and re-entering a screen and ensuring subscriptions or callbacks are not duplicated, rather than relying on absence of a framework warning.

## Injection and restoration

Sources: [Hilt testing](https://developer.android.com/training/dependency-injection/hilt-testing), [Compose state saving](https://developer.android.com/develop/ui/compose/state-saving), [Compose state](https://developer.android.com/develop/ui/compose/state)

Directly construct a ViewModel with fakes for a unit test. When testing actual Hilt wiring, configure the test application and rule order, replace production bindings with `@TestInstallIn` where shared or `@UninstallModules` for an individual test, and install the fake before the activity is created. See [Compose Integrations](compose-integrations.md#hilt) for setup. Reset fake data for each test.

`remember` survives recomposition, not recreation; `rememberSaveable` uses saved state for supported values. Test recomposition, save/restore, and actual activity recreation as distinct scenarios. Test persisted data through its real storage boundary and process-recreation scenarios on device when needed; reloading a fake is not persistence. Lifecycle-aware collection needs an appropriate owner and lifecycle state; check stop/resume behavior instead of treating a permanently active collector as proof.

## Related References

- [Compose Integrations](compose-integrations.md)
- [Navigation Compose Testing](navigation.md)
- [State Restoration Testing](../testing-patterns/state-restoration.md)
- [Synchronization & Waiting](../core/synchronization.md)

## Sources

- https://developer.android.com/develop/ui/compose/state
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/kotlin/flow/test
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/develop/ui/compose/testing/apis
- https://developer.android.com/develop/ui/compose/animation/testing
- https://developer.android.com/training/dependency-injection/hilt-testing
- https://developer.android.com/develop/ui/compose/state-saving
