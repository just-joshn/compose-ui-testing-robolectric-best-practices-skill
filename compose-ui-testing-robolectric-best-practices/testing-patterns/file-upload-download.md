# File upload and download testing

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

Start with a pending fake transfer. Emit a progress value and check its semantics, then complete the transfer and check success. For cancellation, verify that the fake received the request, progress stopped, and success never appeared. For retry, fail the transfer, click Retry, check for two attempts, then return success. For work outside Compose, control the scheduler or wait for a visible result.

Use the real client in an integration test for cancellation, partial transfers, and retry. Check whether the server discards partial data or continues processing after cancellation.

## Download and authentication

Sources: [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files), [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)

Test format choice and suggested filename, write completion, failure, and CSV, JSON, PDF or spreadsheet content at the appropriate stream/serializer boundary. In a controlled service test assert response status, content type and disposition where applicable, and check authenticated and unauthenticated access with separate clients. Never infer authenticated download access from a fake or a success label.

On device, test the selected destination and provider's actual behavior; content URI grants and user-chosen names are not equivalent to a browser download directory. Close streams and remove only test-owned files.

## Selection and retry example

Sources: [Compose testing](https://developer.android.com/develop/ui/compose/testing), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose UI releases](https://developer.android.com/jetpack/androidx/releases/compose-ui), [Robolectric local tests](https://developer.android.com/training/testing/local-tests/robolectric)

This Robolectric example uses Compose UI test 1.8.0 and JUnit 4.13.2. Supply the app's `UploadScreen` and a `FakeUploadController` that accepts file display names, records attempts, and updates the screen when a transfer fails or completes.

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

## Related References

- [File operations testing](file-operations.md)
- [API testing](api-testing.md)

## Sources

- https://developer.android.com/training/data-storage/shared/documents-files
- https://developer.android.com/training/data-storage/shared/photopicker
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/privacy-and-security/security-best-practices
- https://developer.android.com/develop/ui/compose/testing
- https://developer.android.com/jetpack/androidx/releases/compose-ui
- https://developer.android.com/training/testing/local-tests/robolectric
