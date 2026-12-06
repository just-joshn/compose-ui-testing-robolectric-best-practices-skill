# Specialized mechanisms and communication

Use the mechanism triggered by the current work item. Replace the example module, variant, test, and SDK with the project's actual values. Record the revision, command, configuration, observed result, and artifact paths.

## 27. Structural design

Before changing interfaces, module ownership, shared state, or nontrivial representations, trace callers and state flow and compare at least two plausible designs. Prefer one owner per mutable state, one operation mechanism, explicit contracts, minimal consumer knowledge, fewer exceptions, and clear dependency direction. For large or disputed designs obtain independently generated alternatives. For example, compare a screen-owned state holder with repository-owned state, then record the selected owner, consumers, and evidence. See [test architecture](../architecture/test-architecture.md).

## 28. Independent alternative generation

Define one common assignment and 3–6 concrete private evaluation criteria before generating candidates. Normally start three independent workers, retaining at least two when available; give each the same assignment and an isolated writable environment, not the private criteria. Collect completed candidates; an independent evaluator using an independently selected reasoning system, preferably another provider, compares them while the coordinator reads every candidate. Choose one primary structure, incorporate only coherent improvements, and freshly verify the synthesis; if it fails, reconsider selection or framing and repeat. Convergence supports a choice; extreme disagreement calls the assignment framing into question.

For a Compose test design, compare candidates against observable semantics, isolation, and variant coverage. Run the selected synthesized test using the actual module and variant, inspect its XML and semantics evidence, and deliver one coherent result.

## 29. Parallel work distribution

Choose partitioned coverage, competition, or a hybrid. For competition establish the selection rule first: first valid, rank all, or strongest completed result. Give each worker a standalone objective, boundaries, expected output, verification and reporting instructions; measurement and verification assignments also specify exact revisions and method. Use isolated writable outputs, preferring remote execution unless local resources are required. Allow one replacement attempt for an incomplete or incorrectly documented result; report any remaining gap as uncovered, not successful. Synthesize findings rather than concatenating reports.

Example partitions: SDK configurations and semantic journeys, with distinct worktrees and report directories; identify `:app:testDebugUnitTest`, `@Config(sdk = [...])`, and the revision in each assignment. See [parallel execution](../infrastructure-ci-cd/parallel-sharding.md).

## 30. Adversarial examination

Give each examiner the same intended behavior and boundaries. Require a precise finding, executable reproduction, actual result, expected result, and violated requirement. Reproduce every report, combine findings with the same root cause, and retain the union of independently confirmed failures—not one winning report. Exclude unsupported style complaints, hypothetical future issues, and unrelated failures. No demonstrated defect is a valid result; examination does not itself authorize correction.

For example, execute the reported filtered Gradle test and inspect its failed semantics assertion and XML rather than accepting a claim that a node is absent.

## 31. Custom procedure construction

When no existing procedure fits, design one before substantial implementation: quantify scope, original completion condition, constraints and verification rigor; order atomic units and dependencies; execute controlled changes and verify each; persist decisions, hypotheses, outcomes and evidence; assess the whole result against the original criterion. Foundational structures and verification precede dependent functionality; investigate uncertain high-risk requirements early. Use stronger evidence for high-impact or irreversible decisions and proportionate controls for reversible ones. Independently evaluate delegated work; fix a defective validation mechanism separately, never bypass it. Deliver the inspectable procedure as well as the result.

For a new host-side test harness, first establish the actual Gradle variant, SDK and runner, then verify a minimal semantic interaction before adding journeys.

## 32. Regression-first correction

When requested or an obvious inexpensive reproduction exists: identify intended and actual behavior; write the narrowest practical behavioral check; run it on the original implementation and confirm failure for the intended reason; implement the correction; rerun the same check and confirm success. Preserve both outputs and revisions. A post-fix check alone does not prove detection; run it on the original too. Do not weaken existing checks to accommodate incorrect behavior. If a permanent automated check needs disproportionate infrastructure, unreliable simulation, or unrelated changes, use the closest practical executable reproduction instead.

Example: use `./gradlew :app:testDebugUnitTest --tests 'com.example.LoginTest.showsError'` with the real class and method; capture the before/after XML and assert the user-visible error via Compose semantics. See [finders](../core/semantics-finders.md) and [test execution](../infrastructure-ci-cd/test-execution.md).

## 33. Secondary impact assessment

State the factual condition on which safety depends, then seek the strongest practical evidence: assertion, relevant implementation reference, traced execution, executed check on actual implementation, or running-product observation, in increasing strength. Inspect indirect and non-obvious consumers, external contracts, timing, serialization and configuration—not only symbol references. Report confirmed risks, eliminated risks, and unproven conditions separately.

For example, removing a semantics tag depends on all consumers migrating: inspect tests and external automation, run affected variants, and where practical exercise the installed app. A host test alone does not establish device behavior.

## 34. Quantitative measurement integrity

Identify the limiting factor; validate realistic equivalent configurations, physical plausibility, correctness, repeatability, user-visible relevance, and that the operation actually ran within the interval. For consequential comparisons collect at least five interleaved measurements per alternative and report median and observed range. A specifically requested approximation may use one run only if execution and success are confirmed and sample count disclosed. Investigate results exceeding the bound `1 / ((1 - p) + p / s)` for affected fraction `p` and speedup `s`. Improvement, deterioration, no measurable difference, and inconclusive are all valid verdicts.

For a test-suite timing comparison, fix revision, task, variant, SDK, workload and measurement method; confirm executed test counts and success in XML rather than timing an up-to-date task. Record raw timings and artifacts. For user-visible app performance use an appropriate device workload rather than treating Robolectric host timing as device performance; see [performance testing](../testing-patterns/performance-testing.md).

## 35. Independent implementation cleanup

A specialized reviewer examines redundant comments, concealed structural deficiencies, temporary workarounds, and unsupported constraints. Remove obvious explanations; simplify complexity they conceal; investigate and correct workaround causes within scope; propose enforcement for unenforced constraints; retain constraints imposed by unchangeable external dependencies when evidence supports them. The coordinator checks proposed modifications and rejects unsupported classifications or scope violations. A rejected review gets one retry; a second unacceptable review remains unresolved and fails cleanup. Do not use cleanup to authorize unrelated restructuring.

For example, investigate a fixed sleep in a Compose test using [synchronization](../core/synchronization.md), rather than merely adding a comment defending it.

## 36. Operational understanding

For current behavior, trace structure, execution, boundaries, data and non-obvious behavior read-only; explain enough for a competent reader to begin independently. Separately investigate historical rationale through decisions, revisions and review discussions. Distinguish original decision-maker statements, historically supported conclusions, incomplete-evidence inferences, and unanswered questions. Current code alone cannot prove author intent.

For Android, trace an event from Compose semantics to state holder and repository, then cite source locations and relevant history separately. This mode also applies to non-Android subjects and does not authorize changes.

## 37. Progressive instruction

When understanding is the objective, combine present behavior with historical rationale. Start with the smallest complete explanation, then introduce complexity as needed; in multi-part diagrams add one relationship per representation. Preserve historical uncertainty and do not modify the subject.

Example progression: user action → composable; then composable → state holder; then state holder → repository and UI response. Generalize the same progressive explanation to any selected subject.

## 38. Historical context reconstruction

Reconstruct context from prior interactions, current state and shared records. Default to the last seven days unless another interval is requested; limit historical interactions to the active workspace unless broader search is authorized. For a named subsystem, defect or feature, inspect its shared record as well as personal history. Check historical claims against current state, since work may be reversed, superseded or unintegrated. Return a short current-state summary, individually classified work items, recurring problems and the most useful next action. If asked to resume a specific prior execution, transfer to the continuation procedure.

For a Compose regression, compare the recorded failing variant and revision with the current branch and reports before describing it as fixed.

## 39. Operator synchronization

This is read-only: reconstruct what changed since the operator's last message, what was verified, what is in progress or failed, and which decisions genuinely require the operator. For each decision provide a recommendation, evidence, risks and prerequisites sufficient to decide without reconstructing history. Keep routine execution out of the decision queue. Keep the narrative under approximately 100 words; individual decision entries may extend the full report.

Example evidence: revision and `testDebugUnitTest` XML for verified work; a device-only behavior still awaiting a device is unverified, not passed.

## 40. Assignment refinement

Improve the assignment without executing it: identify missing professional practices, most direct evidence, suitable methods, and an independently observable success condition. Increase rigor without unnecessary scope. Assign empirically resolvable choices to experiments; leave product and preference decisions to the operator.

Example: refine “test login” into a specified variant, SDK, observable error and success semantics, test data and XML evidence, without implementing the test. The same mechanism applies to non-Android assignments.

## 41. Conceptual reframing

Investigate the underlying problem, not synonyms. If ambiguous, identify two or three plausible problem categories and observations that distinguish them. Then give eight to twelve relevant concepts ordered by likely design impact, each with meaning, applicability, a verified real-world example and enabled decisions. Examine two or three related disciplines for transferable mechanisms and their limits. Deliver a more precise statement of the original objective.

For example, distinguish a missing Compose semantics node from an asynchronous state update through tree and timing evidence; verify cited real-world examples rather than presenting hypothetical examples as historical facts. This remains a general problem-framing mechanism.

## 42. Additional communication mechanisms

- **Intent confirmation:** independently restate the objective before execution to expose misunderstanding.
- **Simplification:** express the preceding explanation in fewer, more accessible words without changing its meaning.
- **Operational guidance:** identify the relevant procedure, explain how to apply it, and provide an actionable request without starting execution.
- **Video synchronization:** present completed work as a short visual account; provide outstanding operator decisions separately as text. Use at most ten slides, one point per slide; keep subtitles visible for the entire corresponding slide and allow at least one second per three newly introduced words. Inspect the rendered output before delivery. Do not imply that Robolectric automatically records video; use an explicitly configured capture or rendered presentation and disclose its source.

These modes work independently of Android. For a Compose example, show the tested state and cite the actual task and report; distinguish host rendering from device evidence.
