# Android Platform Services

## Table of Contents

1. [Permissions and location](#permissions-and-location)
2. [Clipboard, notifications, and media](#clipboard-notifications-and-media)
3. [Related References](#related-references)
4. [Sources](#sources)

## Permissions and location

Sources: [Android runtime permissions](https://developer.android.com/training/permissions/requesting), [Compose testing](https://developer.android.com/develop/ui/compose/testing), [Android location](https://developer.android.com/develop/sensors-and-location/location/permissions)

Keep permission decisions and location acquisition behind app-owned boundaries. In a local UI test, provide deterministic granted, denied, rationale, and revoked states; verify the feature's result or its manual-entry fallback. For tracking, emit an initial coordinate followed by a second, and assert the displayed position changes. Include unavailable and stale data, approximate location, and cancellation when the screen leaves. A coordinate fake tests the app's response, not GPS accuracy or permission dialogs.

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

- **Clipboard:** inject a clipboard boundary for deterministic copy/paste tests. Assert the copied link or pasted editable text, including empty content; use a device for actual system clipboard behavior and privacy restrictions.
- **Notifications:** fake the app's notification publisher and assert title, content, and target passed on enable. Exercise the app's deep-link handling separately. On Android 13+ check notification permission and channels on device; simulated callback delivery does not prove display or a real notification tap.
- **Camera and microphone:** return fake available device choices, successful preview state, denied access, and acquisition failure; assert camera selection and an audio-only fallback as applicable. A synthetic frame or fake source cannot validate capture, recording, device switching, or privacy indicators. Test these on suitable hardware, including real lifecycle release.
- Test permission combinations deliberately, not just all-granted. Keep sensitive data out of logs and avoid requiring real hardware for every UI state.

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
