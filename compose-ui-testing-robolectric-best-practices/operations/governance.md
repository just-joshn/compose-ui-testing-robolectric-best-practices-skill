# Governing Compose and Robolectric work

Load this index at the start of substantial work. Read the complete row for every triggered rule before making its decision. Record what the rule changed and point to the evidence. The rules apply only when their conditions are met.

| Rule | Trigger | Required action in Compose and Robolectric work |
| --- | --- | --- |
| G01 | A change adds complexity. | Prefer deletion and the minimum sufficient change. Remove needless sleeps, test layers, or assertions before adding abstractions. |
| G02 | New logic needs foundational structure. | Define fixture data, observable UI state, and test boundaries first. Establish the runner and state ownership before dependent cases. |
| G03 | An existing design gains a requirement. | Reconsider the design as if the requirement had always existed. For example, make recreation a normal state transition instead of appending a special reset. |
| G04 | At least two corrections based on the same assumption fail. | Test that assumption directly. Trace actual invocation frequency before trying another idleness change. |
| G05 | Existing redundancy interferes with a change. | Remove obsolete selectors, duplicate clocks, and unused setup before adding replacements. |
| G06 | Understanding the code requires too much context. | Reduce indirection and hidden mutable state. Trace the test from setup to action to observable result. |
| G07 | A migration has a defined target. | Converge on the target runner, API, or source set without unnecessary intermediate compatibility paths. |
| G08 | Implementation convenience conflicts with the user experience. | Preserve the user experience. Choose the appropriate host, device, or service check rather than redesigning focus or interaction for testing convenience. |
| G09 | A novel design lacks precedent. | Compare two or three executable alternatives on the same scenario before choosing. |
| G10 | Work requires substantial repetition or verification. | Build a reusable execution or verification mechanism, such as a repeatable variant-and-method regression check. |
| G11 | Repeated conditions encode domain relationships. | Represent states or capabilities directly in data rather than inferring the same combinations in several places. |
| G12 | External data crosses a boundary. | Parse and validate intents, repository responses, fixtures, artifacts, or events at entry. Use validated internal values afterward. |
| G13 | Types represent behavioral constraints. | Prevent invalid combinations with mutually exclusive Kotlin variants or distinct semantic types. Handle allowed states exhaustively. |
| G14 | An operation repeats or resumes. | Make fixture setup, cleanup, and retry converge. For example, establish one named fixture rather than insert another on every retry. |
| G15 | An internal interface is replaced. | Migrate every caller of the old rule, fake, or helper and remove it in the same sequence. |
| G16 | Concurrent writers can modify the same resources. | Give workers separate checkouts, Gradle outputs, accounts, ports, or devices before considering synchronization. |
| G17 | Work is approaching completion. | Verify the actual deliverable. Run the selected cases in the correct environment and inspect their outcomes. Cached XML cannot prove a fresh run. |
| G18 | A defect is observed. | Reproduce it and correct its earliest confirmed cause. Change a wait only when the observed condition belongs in the synchronization contract. |
| G19 | Work has multiple stages. | Verify each bounded unit before beginning the next. Preserve the failing baseline and verify the affected combinations after integration. |
| G20 | An automated check is created or modified. | Assert observable semantics, focus, navigation, or persisted values. Internal implementation choices do not establish user-visible results. |
| G21 | A quantitative claim influences a decision. | Identify the limiting factor and validate the measurement before using it. Follow [measurement integrity](mechanisms.md#34-quantitative-measurement-integrity). |
| G22 | Investigation produces substantial raw information. | Delegate bounded processing of separate profiles, XML batches, or traces. Retain the material findings and evidence. |
| G23 | A reversible decision could stop progress. | Decide and proceed. Report the choice and evidence. Preserve the operator's irreversible and preference decisions. |
| G24 | The same instruction or correction repeatedly becomes necessary. | Prefer a better state model, types, validation, or behavioral regression over more prose. Show it catches the historical violation. |
