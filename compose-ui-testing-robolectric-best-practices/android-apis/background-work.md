# Android background work and offline data

## Table of Contents

1. [Offline state and synchronization](#offline-state-and-synchronization)
2. [WorkManager testing](#workmanager-testing)
3. [Push and browser service workers](#push-and-browser-service-workers)
4. [Related References](#related-references)
5. [Sources](#sources)

## Offline state and synchronization

Sources: [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first), [Testing Kotlin flows](https://developer.android.com/kotlin/flow/test)

Seed the local store and make the network unavailable. Check cached content, the offline indicator, the empty or error state when no cache exists, and Retry. For a queued write, check the pending item before reconnecting. After reconnecting, check synchronized content and an empty queue. Test duplicate delivery, failures, and conflict resolution. An online-only transaction should fail or disable submission when offline.

Test cache refresh, schema/data migration and persistence with the actual local storage implementation; a fake repository alone cannot prove persistence across process death. Distinguish offline-first functionality from unexpected transport errors. Reinitialize per-test storage and workers; wait for explicit persisted state, not a fixed cache-population delay.

## WorkManager testing

Sources: [WorkManager integration testing](https://developer.android.com/develop/background-work/background-tasks/testing/persistent/integration-testing), [Testing worker implementations](https://developer.android.com/develop/background-work/background-tasks/testing/persistent/worker-impl)

Use `work-testing` matching the app's WorkManager version. Test individual worker results and input/output with the appropriate test worker builder; for `CoroutineWorker`, the official guide recommends `TestListenableWorkerBuilder`. For enqueueing and unique-work policies, use `WorkManagerTestInitHelper` and a test configuration, isolate its initialization and storage, enqueue, and inspect `WorkInfo`.

Use `TestDriver.setAllConstraintsMet`, `setInitialDelayMet`, or `setPeriodDelayMet` to simulate constraints and timing. Assert the resulting state or effect. Cover success, failure, retry, cancellation, and deduplication. Use an emulator or device for system scheduling, process restart, network detection, battery policy, and execution deadlines.

## Push and browser service workers

Sources: [Offline-first architecture](https://developer.android.com/topic/architecture/data-layer/offline-first), [Receive FCM messages](https://firebase.google.com/docs/cloud-messaging/android/receive-messages), [WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview)

Inject a message into the app's own handler to check parsing, notification intent, and enqueueing sync. A fake push token or callback does not prove provider registration, delivery, or system display; use the provider's approved test environment and device for those. Test notification navigation separately, and do not infer delivery from an enqueued worker.

Use a supported browser or WebView to test service-worker installation, activation, updates, scope, cached resources, and push. Use an isolated test origin and clear its data afterward. WorkManager tests cover Android jobs.

## Related References

- [Real-time data and connections](realtime.md)
- [Android platform services](platform-services.md)
- [WebView and embedded web content](webview.md)

## Sources

- https://developer.android.com/topic/architecture/data-layer/offline-first
- https://developer.android.com/kotlin/flow/test
- https://developer.android.com/develop/background-work/background-tasks/testing/persistent/integration-testing
- https://developer.android.com/develop/background-work/background-tasks/testing/persistent/worker-impl
- https://firebase.google.com/docs/cloud-messaging/android/receive-messages
- https://developer.android.com/develop/ui/views/layout/webapps/webview
