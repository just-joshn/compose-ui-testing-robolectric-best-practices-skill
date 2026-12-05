# Multi-User and Collaboration Testing

## Table of Contents

1. [Isolated identities and shared data](#isolated-identities-and-shared-data)
2. [Collaboration and conflicts](#collaboration-and-conflicts)
3. [Permissions](#permissions)
4. [Version conflict recipe](#version-conflict-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Isolated identities and shared data

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Build separate session stores and ViewModels for Alice, Bob, and optionally an administrator, connected to a deliberately shared in-memory repository. Reset it per test and cancel collectors during teardown. Drive one screen at a time or test state holders directly; avoid assuming multiple Compose roots are independent Android processes. Assert that a user's support request is visible to the administrator and the reply reaches the user. A fake that shares data by design does not prove backend propagation.

## Collaboration and conflicts

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Feed controlled updates into separate collectors to check document edits, presence indicators, cursor labels and chat send/receive rendering. Test loading, disconnection and reconnection states. For optimistic locking, arrange both editors at version 1, save Alice's version 2, then return a conflict for Bob's stale save; assert conflict text and reload action. For simultaneous saves, coordinate with explicit barriers in repository-level tests and assert one success and one conflict, rather than relying on timing.

These deterministic tests establish client handling only. Verify transport delivery, ordering, server concurrency and cross-device behavior with two isolated real test clients and the test backend, using observable completion with bounded waits and finally cleaning up both sessions and data.

## Permissions

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Run a role matrix: admin can view, edit and delete; editor can view and edit; viewer can view only, according to the app's actual contract. Assert the expected visible, disabled or absent actions and a denied state for an unauthorized destination. These UI assertions do not establish access control: test authorization independently at the backend. Do not share mutable accounts across parallel shards.

## Version conflict recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

This state-holder test uses JUnit 4 (`org.junit.Test`, `org.junit.Assert.*`) without a Compose rule. **App-owned fixture contract:** `SharedDocument` stores a version and returns `Saved` or `Conflict` for `save(expectedVersion, text)`; each `Editor` has its own snapshot, `edit`, `save`, `reload`, `text` and `message`. `openEditor` loads version 1, and a failed save leaves the editor's draft intact. These are illustrative app APIs, not libraries.

```kotlin
@Test fun staleEditorMustReload() {
    val document = SharedDocument(text = "Original", version = 1)
    val alice = document.openEditor("Alice")
    val bob = document.openEditor("Bob")

    alice.edit("Alice edit")
    assertEquals(SaveResult.Saved, alice.save())
    assertEquals(2, document.version)
    bob.edit("Bob edit")
    assertEquals(SaveResult.Conflict, bob.save())
    assertEquals("Someone else modified this", bob.message)
    assertEquals("Bob edit", bob.text)
    bob.reload()
    assertEquals("Alice edit", bob.text)
    assertEquals(2, bob.version)
}
```

Adapt the draft and reload expectations to the product contract. A separate Compose test should render the conflict and click “Reload”. The sequential stale-write setup is deterministic; it is not a simultaneous network race. Test the server's atomic version check with concurrent clients and explicit coordination.

## Related References

- [Authentication Testing](authentication.md)
- [Multiple Windows and External Activities](multi-context.md)
- [Advanced Network Testing](network-advanced.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/apis
