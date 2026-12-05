# Multi-user and collaboration testing

## Table of Contents

1. [Isolated identities and shared data](#isolated-identities-and-shared-data)
2. [Collaboration and conflicts](#collaboration-and-conflicts)
3. [Permissions](#permissions)
4. [Version conflict recipe](#version-conflict-recipe)
5. [Related References](#related-references)
6. [Sources](#sources)

## Isolated identities and shared data

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Compose synchronization](https://developer.android.com/develop/ui/compose/testing/synchronization)

Give Alice, Bob, and any administrator their own session store and ViewModel. Connect them to one in-memory repository per test and cancel collectors in teardown. Test state holders directly or drive one screen at a time. Separate Compose roots still share the process. Check that the administrator sees a support request and the user sees the reply. Use a service test to verify backend delivery.

## Collaboration and conflicts

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles), [Robolectric guidance](https://developer.android.com/training/testing/local-tests/robolectric)

Send controlled updates to separate collectors. Check edits, presence, cursor labels, and sent and received messages. Cover loading and reconnection. To test optimistic locking, start both editors at version 1 and save Alice's version 2. Return a conflict for Bob's save and check the message and Reload action. For simultaneous saves, coordinate repository calls with barriers and assert one success and one conflict.

Use two isolated clients with the test backend to check delivery, ordering, concurrent writes, and cross-device behavior. Wait for an observable result with a deadline. Clean up sessions and data in teardown.

## Permissions

Sources: [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

Use the app's permission rules to build a role matrix. For example, an admin can view, edit, and delete, an editor can view and edit, and a viewer can only view. Check which actions appear, which are disabled, and what the app shows when it denies access. Test authorization at the backend. Give parallel shards separate accounts when they change state.

## Version conflict recipe

Sources: [Compose testing APIs](https://developer.android.com/develop/ui/compose/testing/apis), [Android test doubles](https://developer.android.com/training/testing/fundamentals/test-doubles)

In this state-holder test, import `org.junit.Test` and `org.junit.Assert.*`. The app fixture supplies `SharedDocument`, which returns `Saved` or `Conflict` from `save(expectedVersion, text)`. Each `Editor` holds its own snapshot and draft. `openEditor` loads version 1, and a failed save keeps the draft.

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

Use the app's draft and reload rules for the expected results. In a Compose test, render the conflict, click "Reload", and check the displayed content. Use concurrent clients to test whether the server checks versions atomically.

## Related References

- [Authentication testing](authentication.md)
- [Multiple windows and external activities](multi-context.md)
- [Advanced network testing](network-advanced.md)

## Sources

- https://developer.android.com/training/testing/fundamentals/test-doubles
- https://developer.android.com/develop/ui/compose/testing/synchronization
- https://developer.android.com/training/testing/local-tests/robolectric
- https://developer.android.com/develop/ui/compose/testing/apis
