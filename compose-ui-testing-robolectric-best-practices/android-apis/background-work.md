# Android Background Work and Offline Data

## Table of Contents

1. [Offline state and synchronization](#offline-state-and-synchronization)
2. [WorkManager testing](#workmanager-testing)
3. [Push and browser service workers](#push-and-browser-service-workers)
4. [Related References](#related-references)
5. [Sources](#sources)

## Offline state and synchronization

Sources: [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first), [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test)

Seed a local data source and make the network boundary unavailable. Verify cached content and offline indication, an uncached empty/error fallback, and a retry action. For queued writes, assert the local pending item, reconnect, then assert synchronized state and removal from the queue; cover duplicate delivery, failures, and the app's conflict policy. An online-only transaction should instead show failure or disable submission, not claim it was queued.

Test cache refresh, schema/data migration and persistence with the actual local storage implementation; a fake repository alone cannot prove persistence across process death. Distinguish offline-first functionality from unexpected transport errors. Reinitialize per-test storage and workers; wait for explicit persisted state, not a fixed cache-population delay.

## WorkManager testing

Sources: [WorkManager integration testing](https://developer.android.com/develop/background-work/background-tasks/testing/persistent/integration-testing), [Testing worker implementations](https://developer.android.com/develop/background-work/background-tasks/testing/persistent/worker-impl)

Use `work-testing` matching the app's WorkManager version. Test individual worker results and input/output with the appropriate test worker builder; for `CoroutineWorker`, the official guide recommends `TestListenableWorkerBuilder`. For enqueueing and unique-work policies, use `WorkManagerTestInitHelper` and a test configuration, isolate its initialization and storage, enqueue, and inspect `WorkInfo`.

For constraints and timing use `TestDriver.setAllConstraintsMet`, `setInitialDelayMet`, or `setPeriodDelayMet` as applicable; then assert the expected state or effect. Cover success, failure, retry, cancellation and deduplication. TestDriver simulates constraints and timing: it does not prove Android's actual scheduling, process restart, network detection, battery policy, or execution deadline. Verify those on an emulator or device.

## Push and browser service workers

Sources: [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first), [Receive FCM messages](https://firebase.google.com/docs/cloud-messaging/android/receive-messages), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Inject a message into the app's own handler to check parsing, notification intent, and enqueueing sync. A fake push token or callback does not prove provider registration, delivery, or system display; use the provider's approved test environment and device for those. Test notification navigation separately, and do not infer delivery from an enqueued worker.

WorkManager is not a browser service worker. Web service-worker installation, activation, update, scope, Cache Storage and browser push belong to an actual supported browser or WebView integration test; validate lifecycle and real cached resources there, with isolated test origins and cleanup. A test-mode WorkManager cannot demonstrate any of them.

## Related References

- [Real-Time Data and Connections](realtime.md)
- [Android Platform Services](platform-services.md)
- [WebView and Embedded Web Content](webview.md)

## Sources

- https://developer.android.com/topic/architecture/data-layer/offline-first
- https://developer.android.com/kotlin/flow/test
- https://developer.android.com/develop/background-work/background-tasks/testing/persistent/integration-testing
- https://developer.android.com/develop/background-work/background-tasks/testing/persistent/worker-impl
- https://firebase.google.com/docs/cloud-messaging/android/receive-messages
- https://developer.android.com/develop/ui/views/layout/webapps/webview
