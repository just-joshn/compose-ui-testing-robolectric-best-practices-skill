# File operations testing

## Table of Contents

1. [Selection and export](#selection-and-export)
2. [Content and isolation](#content-and-isolation)
3. [Export stream example](#export-stream-example)
4. [Related References](#related-references)
5. [Sources](#sources)

## Selection and export

Sources: [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Inject a fake document selector and deliver one URI, multiple URIs, cancellation, or an error. Check names, previews, removal, replacement, and saving. Record the requested MIME type and whether the app allows multiple files.

Use instrumented tests on representative Android versions and providers for actual picker behavior, URI grants, permissions, provider-specific metadata, missing or moved documents and persistence across recreation or restart. `ACTION_CREATE_DOCUMENT` lets the user choose a location; filename conflicts may be renamed by the system. Do not treat a content URI as a filesystem path.

## Content and isolation

Sources: [Storage Access Framework](https://developer.android.com/training/data-storage/shared/documents-files), [App-specific storage](https://developer.android.com/training/data-storage/app-specific)

Test export writers with in-memory streams or per-test files. Check CSV headers and rows or JSON structure. Parse PDF and spreadsheet fixtures with the project's parser. Check stream ownership on success and failure. Use a separate directory per test and remove only files it owns.

For batch exports assert each requested item and content, not only a count. Test an import's actual parser with valid and malformed files; bytes labeled PDF are not necessarily a valid PDF. A fake drop or selection tests the app handler only; actual Android drag-and-drop and cross-app grants need device coverage.

## Export stream example

Sources: [App-specific storage](https://developer.android.com/training/data-storage/app-specific), [JUnit 4.13.2](https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html)

This JUnit 4.13.2 JVM test calls the app's `writeReport(OutputStream, List<ReportRow>)` and checks UTF-8 CSV. Use a CSV parser for quoted commas and other complex fields.

```kotlin
import java.io.ByteArrayOutputStream
import java.nio.charset.StandardCharsets.UTF_8
import org.junit.Assert.assertEquals
import org.junit.Test

class ReportExportTest {
    @Test fun exportContainsHeaderAndRows() {
        val output = ByteArrayOutputStream()
        writeReport(output, listOf(ReportRow("Widget", 2), ReportRow("Gadget", 3)))
        assertEquals(
            listOf("name,count", "Widget,2", "Gadget,3"),
            output.toString(UTF_8.name()).trim().lines()
        )
    }
}
```

Test failure and stream ownership against the writer's documented contract. Device tests must still exercise actual `content://` destinations, grants and provider-specific names.

## Related References

- [File upload and download testing](file-upload-download.md)
- [API testing](api-testing.md)

## Sources

- https://developer.android.com/training/data-storage/shared/documents-files
- https://developer.android.com/training/data-storage/app-specific
- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://junit.org/junit4/javadoc/4.13.2/org/junit/Test.html
