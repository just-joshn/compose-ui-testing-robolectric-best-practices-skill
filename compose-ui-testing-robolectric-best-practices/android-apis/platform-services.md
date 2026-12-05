# Android platform services

## Table of Contents

1. [Permissions and location](#permissions-and-location)
2. [Clipboard, notifications, and media](#clipboard-notifications-and-media)
3. [Related References](#related-references)
4. [Sources](#sources)

## Permissions and location

Sources: [Android runtime permissions](https://developer.android.com/training/permissions/requesting), [Compose testing](https://developer.android.com/develop/ui/compose/testing), [Android location](https://developer.android.com/develop/sensors-and-location/location/permissions)

Inject permission state and location data into the UI. Test granted and denied permissions, the rationale, and revocation. Check the result or manual-entry fallback. For tracking, emit two coordinates and check that the displayed position updates. Cover unavailable, stale, and approximate values, and cancellation when the user leaves the screen. Verify GPS and permission dialogs on a device.

Request only permissions the feature needs, at the moment of use. Check each relevant result independently: camera granted does not imply microphone granted. Test the real system dialog, one-time grants, revocation, and foreground/background behavior on appropriate API-level devices. Do not assume an empty permission setup simulates a user denial.

This host test uses the [v2 Compose JUnit rule](../core/test-suite-structure.md#v2-apis) and an app-defined `NearbyScreen(permissionGranted: Boolean, onManualEntry: () -> Unit)`.

```kotlin
import androidx.compose.ui.test.ExperimentalTestApi
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@OptIn(ExperimentalTestApi::class)
@RunWith(RobolectricTestRunner::class)
class NearbyScreenTest {
    @get:Rule val rule = createComposeRule()

    @Test fun deniedOffersManualEntry() {
        var selected = false
        rule.setContent {
            NearbyScreen(permissionGranted = false, onManualEntry = { selected = true })
        }
        rule.onNodeWithText("Location access denied").assertIsDisplayed()
        rule.onNodeWithText("Enter ZIP code").performClick()
        rule.runOnIdle { assertTrue(selected) }
    }
}
```

The fixture's exact text and API are application-specific. Reset fakes for each test; include the granted path and assert the requested operation, not merely the fake's configured value.

## Clipboard, notifications, and media

Sources: [Copy and paste](https://developer.android.com/develop/ui/views/touch-and-input/copy-paste), [Notification permission](https://developer.android.com/develop/ui/views/notifications/notification-permission), [CameraX architecture](https://developer.android.com/media/camera/camerax/architecture), [Android runtime permissions](https://developer.android.com/training/permissions/requesting)

- Inject a clipboard fake to check the copied link, pasted text, and empty content. Test system clipboard behavior and privacy restrictions on a device.
- Fake the notification publisher and check the title, content, and tap destination. Test deep-link handling separately. On Android 13 and later, check permission, channels, display, and tap behavior on a device.
- Supply fake media choices, preview state, permission denial, and acquisition failure. Check camera selection and any audio-only fallback. Use hardware to check capture, recording, camera switching, privacy indicators, and resource release.
- Test mixed permission results as well as all-granted. Keep sensitive data out of logs.

## Related References

- [Android System UI](system-ui.md)
- [Test Doubles: Shadows and Mocks](../architecture/test-doubles.md)
- [Synchronization & Waiting](../core/synchronization.md)

## Sources

- https://developer.android.com/training/permissions/requesting
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/develop/sensors-and-location/location/permissions
- https://developer.android.com/develop/ui/views/touch-and-input/copy-paste
- https://developer.android.com/develop/ui/views/notifications/notification-permission
- https://developer.android.com/media/camera/camerax/architecture
