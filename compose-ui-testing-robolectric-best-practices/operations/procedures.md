# Compose/Robolectric operating procedures

Select by the requested result, then turn the procedure's sequence into ordered work items. Choose a device or integration test when the behavior cannot be established on the host. See [test architecture](../architecture/test-architecture.md) and [platform boundaries](../testing-patterns/platform-boundaries.md).

## 01. Explain a Compose test or behavior

When asked to explain a test, failure, or layer choice without changing it, identify the test, composable, configuration and entry points; trace semantics, state, scheduling and dependencies. Consult history for decision rationale and compare alternatives only when requested. Report locations and evidence separately from interpretation and unknowns. A discovered defect or capability gap is not permission to fix it, integrate, or design an unnecessary implementation. The deliverable is supported knowledge, not modified code. See [semantics finders](../core/semantics-finders.md) and [synchronization](../core/synchronization.md).

## 02. Fix a reproduced UI, test, or build failure

1. Reproduce the defect with the same module, variant, method, SDK, and execution conditions. If it fails only in CI, compare the runner, graphics mode, and test isolation before changing code. Refine the conditions or instrument the failing path if reproduction fails.
2. Form competing causal hypotheses. Choose observations that eliminate the most hypotheses. Use the actual semantics tree, scheduling observations, failure output, and relevant history to confirm the cause.
3. Define a bounded correction. When a low-cost executable reproduction is available, [record the failing regression first](mechanisms.md#32-regression-first-correction). Fix the smallest confirmed cause. Remove modifications based solely on disproven hypotheses and discard speculative defenses.
4. Run the original reproduction again in the matching environment. Confirm the intended method executed and the failure ceased. Organize the reproduction and correction for review and prepare integration.

Report the defect, cause, correction, and original failing and passing outputs. Compilation and unrelated tests do not establish a fix. See [debugging](../debugging/debugging.md) and [flaky tests](../debugging/flaky-tests.md).

## 03. Fix a measured test or UI slowdown

For a demonstrated slow Compose test or UI workload, capture a representative baseline and validate measurement reliability; profile and identify the operations responsible. Consider, in order: eliminate unnecessary computation, reuse results, reduce frequency, defer work, move it off the visible critical path, run independent operations concurrently, then reduce per-operation cost. Stop when an earlier option meets the target. Remeasure the same workload and compare diagnostic artifacts; report baseline, result, difference and artifact locations. An unrepresentative or unsupported performance claim fails. See [suite performance](../infrastructure-ci-cd/performance.md) and [performance testing](../testing-patterns/performance-testing.md).

For a slow `testDebugUnitTest` suite, separate JVM launch, Robolectric setup, and case execution. For scroll jank, use a device frame trace instead of host task timings.

## 04. Converge on a suite or rendering target

For repeated optimization of one test or UI metric, define a representative reproducing workload, metric and direction, numerical stop, minimum attempts, regression check and repeatable measurement. Validate that the measurement distinguishes workloads expected to differ, then keep it fixed. For each attempt read the prior record, select one hypothesis, measure before, make one modification, measure after and run regression checks. Retain only improvements beyond noise with passing checks; reverse ineffective attempts, record both outcomes, and give each accepted modification its own revision. Isolate mutable environments for concurrent experiments. Record attempt ID, hypothesis, modification, before, after, difference, regression result, disposition and observation. A plateau warrants reconsidering assumptions and experiment categories, not weakening the target; correctness and simplicity take priority. Report the final result only against the original stopping condition.

## 05. Diagnose a running test JVM or Android app

For an actively running test or application, collect the evidence appropriate to the symptom: CPU profile, memory snapshot and retention relationships, rendering or interaction trace, or scheduling and invocation observations. Reduce it to the relevant path, allocation relationship or repeated operation; use temporary instrumentation to test the explanation in the live process and map it to implementation. Report observation, mechanism, confirmation, location and artifact. Unsupported causation is not a diagnosis, and diagnosis alone does not authorize a permanent fix. See [logging](../debugging/logging.md).

## 06. Diagnose a saved profile, dump, or test trace

When given an existing profile, heap capture, thread dump, or test trace, identify its format and parse it compatibly, making large records queryable where useful. Examine expensive paths, retention chains, or execution and blocking conditions as appropriate; map findings through available symbols to source and disclose missing attribution. A comparison capture may strengthen confirmation, but without it limit conclusions to the supplied evidence. Preserve the original artifact; no permanent code change is required. See [reporting](../infrastructure-ci-cd/reporting.md).

For a saved Robolectric thread dump, identify the test worker and scheduler or looper threads. Cite their recorded stack frames and the matching Kotlin call sites. Do not treat a single capture as a newly reproduced hang.

## 07. Add a Compose test or verification capability

For new or changed Compose test capability, understand the subsystem, define data and interfaces, dependencies, boundaries and measurable requirements. Before delegation explicitly assess prerequisites, independent assignments, shared mutable resources and minimum safe decomposition, including nonapplicable dimensions. Give closely coupled work one accountable owner; distribute genuinely independent results appropriately. Where several valid designs exist, compare independently developed alternatives before selection. Delegate implementation, exercise actual behavior, review it, and organize independently verified units in order for review. Report capability, design choice, concurrency assessment and unresolved decisions. Choose host versus device boundaries using [test architecture](../architecture/test-architecture.md) and appropriate [test doubles](../architecture/test-doubles.md).

## 08. Reorganize test code without changing behavior

When simplifying test structure without changing behavior, capture observable contracts first, identify the structural deficiency and define target types, interfaces and organization. Eliminate redundancy and unused behavior; migrate every consumer and remove the obsolete interface in the same sequence. Compare before and after behavior, not compilation alone, and reject a result that does not reduce cognitive or maintenance complexity. Existing defects and missing functionality remain separate assignments. See [helpers versus fixtures](../architecture/helpers-vs-fixtures.md).

For a test-rule migration, compare discovered tests, user-visible assertions, and results under the same module, variant, SDK, and fixtures. Explain what setup or indirection the new suite removes.

## 09. Prototype a Compose testing or UI choice

For an uncertain test design or UI approach, state the precise decision and create minimal, isolated, disposable alternatives; compare direct observations and present evidence. For visual alternatives provide a common switching mechanism for operator inspection. Experimental code is not automatically production code: once a direction is chosen, production implementation is a separate assignment. Do not present a quick prototype as an integration-ready result.

For two focus behaviors, use a disposable Compose screen with a switch between variants and the same keys and seed data. Record focus order and visibility before selecting a design.

## 10. Match existing Compose screenshots pixel for pixel

1. Capture the existing reference states before changes. Pin the renderer, SDK, fonts, density, size, locale, data, and clock. Preserve the references and comparator.
2. Migrate shared visual dependencies before their dependent components. Capture each changed component with the same configuration.
3. Compare each actual capture with its existing reference. Every nonzero pixel difference fails. When no project comparator exists, select the bundled [pixel comparison](../scripts/ComparePixels.java) before implementing. It compares decoded 8-bit sRGB ARGB pixels without thresholds or masks.
4. Retain reference, capture, comparator output, and environment for each component. If the reference appears wrong, ask the operator. Do not change the comparator, replace the reference, or restructure a component to hide a difference.

Run `java "$SKILL_DIR/scripts/ComparePixels.java" reference.png actual.png` with the project JDK. Exit `0` means equality, `1` means a difference, and `2` means the comparison could not run on the supplied inputs. A blocked comparison does not pass. See [visual regression](../testing-patterns/visual-regression.md).

## 11. Author reusable Compose testing instructions

For reusable Compose/Robolectric instructions, write only what is needed to produce the intended decisions; reference authoritative structures and existing capabilities instead of duplicating them. Validate identifying metadata, dependencies and structural requirements, automating mechanical checks where appropriate. Identify recurring workflows without a reusable procedure as candidates for one. Broken references or invalid metadata fail validation.

## 12. Evaluate changes to Compose testing instructions

To measure an instruction change, preserve an unchanged baseline, apply only the treatment, use equivalent assignments, isolate participants and blind identity and desired results. Define criteria before execution; use multiple independent trials when variability matters, a negative control and component-removal tests. Prefer deterministic checks; for subjective comparisons use an independent evaluator with anonymized outputs and predefined criteria, reverse pairwise presentation order and examine length bias. Inspect actual execution records for adherence, report all assigned trials before separate adherent-only analysis, independently read outputs and resolve evaluator disagreements. Decide to retain, reduce or reject the change; participant claims alone are insufficient evidence.

For guidance about Gradle reruns, give each condition the same cached-test fixture and target method. Grade fresh method execution from task outcomes and JUnit XML. Use a plain Kotlin test request to check for unwanted Compose activation.

## 13. Resolve review and Android CI requirements

For an existing Compose test change, declare continuous resolution, review-only resolution, or one-time status inspection before inspecting it. Check conflicts first; a conflict stops the procedure with the responsible branch and required reconciliation reported. Then independently evaluate review findings, correcting valid ones and rebutting invalid ones with evidence; escalate authorization, security, data or billing concerns. Address automated validation failures, retrying an apparently transient failure once, then identify outstanding approvals. Readiness never itself authorizes integration. Preserve actual test output and review evidence.

## 14. Integrate independently verified Android changes

For authorized integration, an independent verifier—not the author as sole judge—exercises relevant behavior against the preceding implementation and proposed replacement. Record accepted, accepted with nonblocking observations, or rejected; automated checks do not replace independent behavioral verification. Integrate only the highest contiguous accepted dependency chain, one change at a time, confirming the resulting state rather than assuming a request or command succeeded. A rejected prerequisite blocks dependents; independently relocated work needs verification in its new context. Reassess evidence when the patch changes: behavior changes require fresh verification, while a new revision identifier alone need not invalidate equivalent modifications.

For a rule migration followed by login and checkout tests, attach the verifier's before/after task output and evidence revision to each change. A failed rule migration blocks tests that rely on it, even if their own CI jobs were green.

## 15. Continue an Android testing assignment unattended

When authorized to continue without supervision, define a falsifiable completion condition before the loop. Use event-driven monitoring for a known external transition with periodic fallback, or periodic inspection at an appropriate interval. Each iteration makes the smallest justified change, verifies its effect, retains useful progress, discards ineffective changes and records state. Address related reversible problems supporting the objective; keep unrelated corrections separately reviewable. Investigate alternatives before declaring a genuine dead end, and never redefine the original stopping condition to fit an incomplete result.

For an SDK-specific flake, persist the failing test identifier, exact runner and stopping condition. Resume on the configured CI result event or fallback check. A missing run or skipped case does not satisfy the condition.

## 16. Deliver independent Android changes in parallel

For authorized independent assignments through integration, assign one accountable owner per assignment; the coordinator manages authorization, independent verdicts, audits and conflicts, while owners implement, self-verify, validate, resolve review and integrate as authorized, and independent workers verify. Operator decisions remain outside delegation. Publish recoverable progress early, persist completed units, and record each worker's identity, state and expected inactivity threshold. Inspect all workers, including nested workers, hourly using observable durable progress; replace stalled workers and propagate operator holds as no-write instructions. Redesign or new behavior requires comprehensive fresh independent evaluation; minor corrections or conflicts require targeted evaluation; equivalent nonbehavioral wording needs no new behavioral evaluation; verify a behavior-affecting integration combination. Every revision still gets applicable automated checks. A gate may be weakened only with independent evidence and separate coordinator authorization; external approvals remain binding. See [parallel execution](../infrastructure-ci-cd/parallel-sharding.md).

## 17. Prepare independent Android changes for handoff

For authorized parallel preparation, apply Procedure 16's ownership, delegation and independent verification model but stop at independently verified readiness: integration belongs to the operator. Allow a dependency chain only where an assignment genuinely requires another's output; do not impose artificial dependencies. Reassess downstream verification if a prerequisite changes. After handover, workers stop modifying prepared results until further authorization.

## 18. Resume a previous Android testing run

When taking over a Compose test effort, reconstruct state from records, persisted changes, completed and outstanding work, and decisions. Select the precise continuation point and appropriate procedure without unnecessarily repeating work; treat prior conclusions as inputs, not automatic truths. Verify inherited success claims against the original outcome. Report inherited and repeated work, continuation point and resulting state.

Reconcile the saved Git revision, selected variant and latest test XML. If a screenshot or report came from the wrong revision or rendering mode, verify the affected claim again before building on it.

## 19. Checkpoint and suspend an Android testing run

Suspend only on explicit instruction, not merely a request for unattended work. Complete or reverse the current indivisible operation, start no new work, and terminate outstanding delegated activity. Persist recoverable intermediate work, explicitly marking an incomplete or broken revision. Record original outcome, active procedure, completed and verified work, implementation state, outstanding work, artifact locations, complications and first resumption operation. Do not introduce otherwise unauthorized irreversible actions. The result is a resumable checkpoint, not a completion claim.

Keep reproduction XML, logs and captures outside disposable Gradle or emulator outputs. Record the exact Gradle command and missing fixture or device state for the first resumption step.

## 20. Plan a staged Compose testing change

For substantial multi-unit Compose work, deliver a reviewable plan—not implementation until separately authorized. Specify intended change, ordered delivery units, dependency graph, modification boundaries, observable outcomes, behavioral and performance verification, and operator review requirements. Resolve empirically testable design questions through experiments before finalizing. Include automated checks, live behavior and performance requirements with metric, measurement method, baseline and failure threshold. User interaction changes require operator review before integration. Omit unnecessary planning for small assignments with obvious approaches.

## 21. Reclaim unused Android test workspaces

When reclaiming test workspaces or execution environments, inventory storage, age, integration state, unpersisted work, outstanding delivery and actual current use. Automated classification is advisory; real active usage takes precedence. Only persisted, integrated, inactive environments are eligible for removal; unpersisted changes or active use require a decision. Apply strict pre-removal checks because lost state cannot be recovered by later review. After authorized removal measure available storage again and report deliberately retained environments.

## 22. Prepare a verified Compose change for review

For a completed Compose/Robolectric change, isolate unrelated work, arrange ordered reviewable revisions, remove unnecessary complexity, and prepare the delivery record. In about 40 lines or fewer, cover rationale, modification, boundaries, rejected alternatives, wider impact, and verification, in that order. Omit empty sections and link extensive evidence. Present completed changes as ready for review. This procedure does not start integration or continuous readiness monitoring. The separate [automated incident workflow](host.md#66-automated-incident-processing) produces a draft.
