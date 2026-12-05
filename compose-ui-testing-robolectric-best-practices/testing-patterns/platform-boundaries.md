# Platform Boundaries

## Table of Contents

1. [Browser extensions](#browser-extensions)
2. [Electron applications](#electron-applications)
3. [Related References](#related-references)
4. [Sources](#sources)

## Browser extensions

Sources: [Chrome extension tutorial](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Robolectric does not load a browser extension. For a Compose client that communicates with one, test its own messaging adapter and UI using a fake transport, including message correlation, error and disconnect states. That establishes only the client's behavior.

Test the extension in its actual supported browser: install/load and lifecycle, popup state, service worker, content script injection and page changes, messaging, storage, tabs, menus, permissions and cross-browser behavior. Exercise actual permission prompts and worker lifecycle separately; a simulated response is not a browser grant. Manifest versions and browser support are browser-specific; verify against the browser's current documentation rather than assuming legacy background pages exist.

## Electron applications

Sources: [Electron automated testing](https://www.electronjs.org/docs/latest/tutorial/automated-testing), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

An Android Compose test cannot launch Electron or verify its main/renderer isolation, preload bridge, IPC, windows, menu, clipboard, native notifications or dialogs. Test any shared protocol and Android-side UI with a fake bridge, then run Electron's supported desktop test approach against the real app for IPC, window behavior and native integrations. A stubbed dialog or notification tests the caller, not the OS surface.

Cover both development and freshly built packaged binaries on supported operating systems; isolate app data and close the process in cleanup. Test multiple-window readiness and messaging without assuming events cannot arrive before a listener is registered. Validate packaging, distribution and platform security in the desktop environment, not in Robolectric.

## Related References

- [API Testing](api-testing.md)
- [File Operations Testing](file-operations.md)

## Sources

- https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world
- https://www.electronjs.org/docs/latest/tutorial/automated-testing
- https://developer.android.com/training/testing/fundamentals/test-doubles
