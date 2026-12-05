# Logs and Error Diagnostics

## Table of Contents

1. [Capture Android logs](#capture-android-logs)
2. [Interpret and retain diagnostics](#interpret-and-retain-diagnostics)
3. [Related References](#related-references)
4. [Sources](#sources)

## Capture Android logs

Sources: [Robolectric ShadowLog 4.18](https://robolectric.org/javadoc/4.18/org/robolectric/shadows/ShadowLog.html), [JUnit ExternalResource](https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html)

Robolectric's `ShadowLog` captures `android.util.Log` entries in memory by default. Clear the log before the interaction and wait for relevant work before inspecting entries. This Robolectric 4.18 and JUnit 4 example assumes an app-defined synchronous `loadDashboard()` that logs under `Dashboard`.

```kotlin
import android.util.Log
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.shadows.ShadowLog

@RunWith(RobolectricTestRunner::class)
class DashboardLogTest {
    @Test fun dashboardHasNoUnexpectedErrors() {
        ShadowLog.clear()
        loadDashboard()
        val errors = ShadowLog.getLogsForTag("Dashboard")
            .filter { it.type == Log.ERROR }
        assertTrue("Unexpected Dashboard errors: $errors", errors.isEmpty())
    }
}
```

Use a per-test fixture if many tests share this policy. A narrow, documented allowlist may exclude a known expected error; don't suppress an entire tag or every warning. Check warnings and deprecations separately when relevant, including tag, level, message and throwable. Keep fixture cleanup and error reporting from masking the original test failure. ShadowLog is process-wide; avoid clearing or changing its configuration concurrently.

## Interpret and retain diagnostics

Sources: [Android Log reference](https://developer.android.com/reference/android/util/Log), [Compose debugging](https://developer.android.com/develop/ui/compose/testing/debug), [Robolectric ShadowLog 4.18](https://robolectric.org/javadoc/4.18/org/robolectric/shadows/ShadowLog.html)

An error log is not necessarily an uncaught exception, and absence of logged errors does not prove no crash occurred. Let uncaught exceptions fail the test; for intentionally handled exceptions assert the app's fallback and, if part of its contract, the logged event. ShadowLog captures Android `Log`, not arbitrary JVM logging, device logcat, browser console, WebView JavaScript errors or every background thread exception. Use the relevant logger's test sink, device logcat or WebView-specific instrumentation for those layers.

Keep useful failure artifacts such as sanitized log excerpts, stack traces, semantics dumps and screenshots in CI reports where supported. Record the action and timing, but redact credentials, session tokens, personal data and request bodies; restrict retention and access. Avoid treating an allowlist as a substitute for investigation.

## Related References

- [Debugging & Troubleshooting](debugging.md)
- [Error and Edge Case Testing](error-testing.md)
- [Debugging and Managing Flaky Tests](flaky-tests.md)

## Sources

- https://robolectric.org/javadoc/4.18/org/robolectric/shadows/ShadowLog.html
- https://junit.org/junit4/javadoc/4.13/org/junit/rules/ExternalResource.html
- https://developer.android.com/reference/android/util/Log
- https://developer.android.com/develop/ui/compose/testing/debug
