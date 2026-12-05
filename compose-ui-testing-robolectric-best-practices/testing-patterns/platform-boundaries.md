# Platform boundaries

## Table of Contents

1. [Browser extensions](#browser-extensions)
2. [Electron applications](#electron-applications)
3. [Related References](#related-references)
4. [Sources](#sources)

## Browser extensions

Sources: [Chrome extension tutorial](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

For a Compose client that communicates with an extension, inject a fake transport. Test message correlation, errors, and disconnection in the client. Run extension code in the browser.

Install the extension in each supported browser. Test loading, popup state, worker lifecycle, content scripts and page changes, messaging, storage, tabs, and menus. Exercise permission prompts and grants in the browser. Check the browser's current manifest support before using legacy background pages.

## Electron applications

Sources: [Electron automated testing](https://www.electronjs.org/docs/latest/tutorial/automated-testing), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use a fake bridge to test the shared protocol and Android UI. Run Electron to verify main and renderer process isolation, the preload bridge, interprocess communication, windows, menus, clipboard, notifications, and dialogs. A stubbed dialog or notification checks the caller. Use the desktop OS to check the native interaction.

Test development and newly packaged builds on supported operating systems. Isolate app data and close the process in teardown. Register listeners before triggering window events and test readiness and messaging across windows. Use the desktop environment to verify packaging, distribution, and platform security.

## Related References

- [API testing](api-testing.md)
- [File operations testing](file-operations.md)

## Sources

- https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world
- https://www.electronjs.org/docs/latest/tutorial/automated-testing
- https://developer.android.com/training/testing/fundamentals/test-doubles
