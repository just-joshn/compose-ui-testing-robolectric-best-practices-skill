# File Upload and Download Testing

## Table of Contents

1. [Selection and validation](#selection-and-validation)
2. [Progress, cancellation and retry](#progress-cancellation-and-retry)
3. [Download and authentication](#download-and-authentication)
4. [Selection and retry example](#selection-and-retry-example)
5. [Related References](#related-references)
6. [Sources](#sources)

## Selection and validation

Sources: [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files), [Android photo picker](https://developer.android.com/training/data-storage/shared/photopicker)

Inject selected document metadata and a stream boundary into the UI test. Cover one file, multiple files, remove one, clear and replace, picker cancellation and image preview. Verify count, file names, content description and enabled upload state. Test allowed and unsupported types, size boundaries, file-count limits and image dimensions in the actual validation logic with valid representative image bytes. Provider display names are not guaranteed to be filesystem names; size can be unknown.

Picker MIME filtering is not a substitute for client or server validation. An injected selection does not exercise the picker, Android drag/drop, actual provider, URI permissions or the image decoder. Use device tests for those integrations, including a revoked or inaccessible URI.

## Progress, cancellation and retry

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Use a controllable fake transfer: start in pending state, emit a known progress value and assert accessible progress semantics, then emit completion and verify success. For cancel, assert the fake received cancellation, the UI leaves progress and does not show success. For retry, emit failure, click retry, assert exactly two attempts and then deliver success. Coordinate via observable state or the test scheduler rather than sleeps; Compose idleness alone does not wait for arbitrary external work.

Separately run a real-client integration test to establish whether network cancellation, partial transfers, retry and server-side processing actually occur. A fake's cancellation flag does not establish that uploaded bytes were discarded by a server.

## Download and authentication

Sources: [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files), [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)

Test format choice and suggested filename, write completion, failure, and CSV, JSON, PDF or spreadsheet content at the appropriate stream/serializer boundary. In a controlled service test assert response status, content type and disposition where applicable, and check authenticated and unauthenticated access with separate clients. Never infer authenticated download access from a fake or a success label.

On device, test the selected destination and provider's actual behavior; content URI grants and user-chosen names are not equivalent to a browser download directory. Close streams and remove only test-owned files.

## Selection and retry example

Sources: [Compose testing](https://developer.android.com/develop/ui/compose/testing), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose UI releases](https://developer.android.com/jetpack/androidx/releases/compose-ui), [Robolectric local tests](https://developer.android.com/training/testing/local-tests/robolectric)

This **Robolectric Compose UI** example uses Compose UI test 1.8.0 and JUnit 4.13.2. `UploadScreen` and `FakeUploadController` are app-specific fixtures: the controller accepts selected display names, records attempts, and synchronously exposes failure or completion to the screen. The labels are this example app's semantics, not Android APIs.

```kotlin
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner

@RunWith(RobolectricTestRunner::class)
class UploadTest {
    @get:Rule val compose = createComposeRule()

    @Test fun failedUploadCanBeRetried() {
        val transfer = FakeUploadController()
        compose.setContent { UploadScreen(transfer) }
        compose.runOnIdle { transfer.select("report.csv") }
        compose.onNodeWithText("report.csv").assertIsDisplayed()
        compose.onNodeWithText("Upload").performClick()
        compose.runOnIdle { transfer.fail() }
        compose.onNodeWithText("Upload failed").assertIsDisplayed()
        compose.onNodeWithText("Retry").performClick()
        compose.runOnIdle {
            assertEquals(2, transfer.attempts)
            transfer.complete()
        }
        compose.onNodeWithText("Upload complete").assertIsDisplayed()
    }
}
```

In sibling tests select two files and remove one, clear and replace a selection, and deliver cancellation without starting a transfer. Drive observable progress and cancellation in the same way; verify real transfer cancellation separately. This fake does not open the Android picker or upload bytes.

## Related References

- [File Operations Testing](file-operations.md)
- [API Testing](api-testing.md)

## Sources

- https://developer.android.com/training/data-storage/shared/documents-files
- https://developer.android.com/training/data-storage/shared/photopicker
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/privacy-and-security/security-best-practices
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/jetpack/androidx/releases/compose-ui
- https://developer.android.com/training/testing/local-tests/robolectric
