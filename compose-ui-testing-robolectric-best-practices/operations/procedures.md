# Compose/Robolectric operating procedures

Select by the requested result, then turn the procedure's sequence into ordered work items. Choose a device or integration test when the behavior cannot be established on the host. See [test architecture](../architecture/test-architecture.md) and [platform boundaries](../testing-patterns/platform-boundaries.md).

## 01. Explain a Compose test or behavior

1. Locate the relevant test, composable, configuration, and entry points.
2. Trace the behavior through semantics, state, scheduling, and dependencies. Identify non-obvious interactions.
3. Consult history if the question concerns a previous decision. Compare alternatives if the operator asks for a recommendation.
4. Report the explanation with source locations. Separate direct findings, interpretations, and unknowns.

A discovered defect does not authorize a fix, integration, or unnecessary implementation design. See [semantics finders](../core/semantics-finders.md) and [synchronization](../core/synchronization.md).

## 02. Fix a reproduced UI, test, or build failure

1. Reproduce the defect with the same module, variant, method, SDK, and execution conditions. If it fails only in CI, compare the runner, graphics mode, and test isolation before changing code. Refine the conditions or instrument the failing path if reproduction fails.
2. Form competing causal hypotheses. Choose observations that eliminate the most hypotheses. Use the actual semantics tree, scheduling observations, failure output, and relevant history to confirm the cause.
3. Define a bounded correction. When a low-cost executable reproduction is available, [record the failing regression first](mechanisms.md#32-regression-first-correction). Fix the smallest confirmed cause. Remove modifications based solely on disproven hypotheses and discard speculative defenses.
4. Run the original reproduction again in the matching environment. Confirm the intended method executed and the failure ceased. Organize the reproduction and correction for review and prepare integration.

Report the defect, cause, correction, and original failing and passing outputs. Compilation and unrelated tests do not establish a fix. See [debugging](../debugging/debugging.md) and [flaky tests](../debugging/flaky-tests.md).

## 03. Fix a measured test or UI slowdown

1. Capture the original workload and validate a representative baseline.
2. Form causal hypotheses and profile the operations responsible.
3. Try eliminating unnecessary work, reusing results, reducing frequency, deferring work, moving it off the visible critical path, running independent operations concurrently, then reducing individual operation cost. Stop when an earlier option meets the target.
4. Remeasure the same workload. Compare the artifacts and report the baseline, result, difference, and evidence locations.

An unrepresentative or unsupported performance claim fails. See [suite performance](../infrastructure-ci-cd/performance.md) and [performance testing](../testing-patterns/performance-testing.md).

For a slow `testDebugUnitTest` suite, separate JVM launch, Robolectric setup, and case execution. For scroll jank, use a device frame trace instead of host task timings.

## 04. Converge on a suite or rendering target

1. Define a reproducing workload, one metric and direction, numerical stop, minimum attempts, and a regression check. Validate that the measurement distinguishes workloads expected to differ, then keep it fixed.
2. Read the prior record and choose one hypothesis. Measure before, make one modification, measure after, and run the regression check. Isolate mutable environments for concurrent experiments.
3. Retain improvements beyond noise only when checks pass. Give each accepted change its own revision and reverse ineffective attempts.
4. Record attempt ID, hypothesis, modification, before, after, difference, regression result, disposition, and observation. Retain both accepted and rejected attempts.
5. Repeat until the starting predicate is met. At a plateau, reconsider assumptions and experiment categories. Keep correctness, simplicity, and the original target.

## 05. Diagnose a running test JVM or Android app

1. On the live process, collect a CPU profile, memory snapshot and retention paths, rendering or interaction trace, or scheduling and invocation evidence, as appropriate.
2. Narrow the evidence to a relevant execution path, allocation relationship, or repeated operation. Confirm the explanation with temporary instrumentation and map it to source.
3. Report the observation, mechanism, confirmation, implementation location, and artifact. A diagnosis alone does not authorize a permanent fix.

See [logging](../debugging/logging.md).

## 06. Diagnose a saved profile, dump, or test trace

1. Identify the capture format and use a compatible parser. Make large records queryable when useful; preserve the original.
2. Examine expensive execution paths, retention chains, or thread execution and blocking conditions. Use available symbols to map findings to source.
3. If available, use a corresponding capture to test the interpretation. Report missing attribution and limit conclusions to the evidence.

No permanent code change is required. See [reporting](../infrastructure-ci-cd/reporting.md).

For a saved Robolectric thread dump, identify the test worker and scheduler or looper threads. Cite their recorded stack frames and the matching Kotlin call sites. Do not treat a single capture as a newly reproduced hang.

## 07. Add a Compose test or verification capability

1. Trace the affected subsystem. Define test data, interfaces, dependencies, boundaries, and observable requirements.
2. Before delegating, assess prerequisites, independent assignments, shared mutable resources, and the minimum safe number of workers. State which dimensions do not apply.
3. When several designs fit, compare independently generated alternatives before choosing one. Give coupled work one owner and allocate genuinely independent assignments directly.
4. Delegate implementation. Exercise the actual resulting functionality and review the implementation, then order independently verified units for review.
5. Report the capability, design choice, concurrency assessment, and outstanding decisions.

Choose host or device evidence using [test architecture](../architecture/test-architecture.md) and appropriate [test doubles](../architecture/test-doubles.md).

## 08. Reorganize test code without changing behavior

1. Capture observable behavior before edits. Diagnose the structural deficiency.
2. Define the target types, interfaces, and organization. Remove redundancy and unused behavior.
3. Move every consumer to the replacement and remove the obsolete interface in the same sequence.
4. Compare behavior before and after. Reject the change if it does not simplify understanding or maintenance.

Keep existing defects and missing functionality separate. See [helpers versus fixtures](../architecture/helpers-vs-fixtures.md).

For a test-rule migration, compare discovered tests, user-visible assertions, and results under the same module, variant, SDK, and fixtures. Explain what setup or indirection the new suite removes.

## 09. Prototype a Compose testing or UI choice

1. Define the precise decision the prototype must resolve.
2. Create minimal, isolated, disposable alternatives. For visual alternatives, provide a common switch for inspection.
3. Compare direct observations and report the evidence. Treat production implementation as a separate assignment after selection.

For two focus behaviors, use a disposable Compose screen with a switch between variants and the same keys and seed data. Record focus order and visibility before selecting a design.

## 10. Match existing Compose screenshots pixel for pixel

1. Capture the existing reference states before changes. Pin the renderer, SDK, fonts, density, size, locale, data, and clock. Preserve the references and comparator.
2. Migrate shared visual dependencies before their dependent components. Capture each changed component with the same configuration.
3. Compare each actual capture with its existing reference. Every nonzero pixel difference fails. When no project comparator exists, select the bundled [pixel comparison](../scripts/ComparePixels.java) before implementing. It compares decoded 8-bit sRGB ARGB pixels without thresholds or masks.
4. Retain reference, capture, comparator output, and environment for each component. If the reference appears wrong, ask the operator. Do not change the comparator, replace the reference, or restructure a component to hide a difference.

Set `SKILL_DIR` to the directory containing the loaded `SKILL.md`. With JDK 11 or newer, run `java "$SKILL_DIR/scripts/ComparePixels.java" reference.png actual.png`. Exit `0` with `Differing pixels: 0` establishes equality. Exit `3` with a pixel count or dimension difference establishes failure. Any other result means the comparison was blocked. See [visual regression](../testing-patterns/visual-regression.md).

## 11. Author reusable Compose testing instructions

1. Identify the decisions the instructions must change. Author only instructions needed for those decisions and reference authoritative structures and existing capabilities.
2. Validate metadata, dependency links, and required structure. Automate mechanical checks when appropriate.
3. Identify recurring workflows with no reusable procedure as candidates for one.

## 12. Evaluate changes to Compose testing instructions

1. Preserve the baseline, apply only the treatment, and use equivalent assignments. Isolate participants and conceal identities and desired results.
2. Define criteria before execution. Run independent repeats when variability matters, a negative control, and component-removal trials.
3. Prefer deterministic checks. If subjective judgment is required, use an independent evaluator and anonymized outputs. Reverse pairwise presentation order and check for length bias.
4. Inspect execution records for adherence. Report every assigned trial before reporting the adherent subset.
5. Read the actual outputs, resolve disagreements with the evaluator, then retain, reduce, or reject the change.

For guidance about Gradle reruns, give each condition the same cached-test fixture and target method. Grade fresh method execution from task outcomes and JUnit XML. Use a plain Kotlin test request to check for unwanted Compose activation.

## 13. Resolve review and Android CI requirements

1. Declare continuous resolution, review-only resolution, or one-time status inspection before opening status.
2. Check integration conflicts first. On conflict, stop and report the responsible branch and reconciliation needed.
3. Independently assess review findings. Correct valid ones, rebut invalid ones with evidence, and escalate authorization, security, data, or billing concerns.
4. Address automated validation failures in scope. Retry a seemingly transient failure once.
5. Identify outstanding approvals. Preserve test and review evidence and report readiness without integrating.

## 14. Integrate independently verified Android changes

1. Obtain integration authority. Assign the behavioral check of the preceding and proposed implementation to an independent verifier.
2. Record accepted, accepted with nonblocking observations, or rejected. Automated checks do not replace the independent verdict.
3. Determine the highest contiguous verified change. A rejected prerequisite blocks its dependents. Reverify relocated work in its new context and behavior-affecting changes against the actual patch.
4. Integrate one eligible change at a time and confirm its actual integration. Stop at the verified boundary; obtain new verification before extending it.

For a rule migration followed by login and checkout tests, attach the verifier's before/after task output and evidence revision to each change. A failed rule migration blocks tests that rely on it, even if their own CI jobs were green.

## 15. Continue an Android testing assignment unattended

1. Before continuing unattended, define a falsifiable stopping condition and the authorized scope.
2. Monitor the known external transition with an event and a periodic fallback. Use periodic inspection alone when progress requires recurring checks.
3. Each iteration, make the smallest justified change, verify it, retain useful progress, discard ineffective changes, and record state.
4. Resolve related reversible problems. Keep unrelated corrections separately reviewable. Test alternatives before declaring a dead end and report against the original stopping condition.

For an SDK-specific flake, persist the failing test identifier, exact runner and stopping condition. Resume on the configured CI result event or fallback check. A missing run or skipped case does not satisfy the condition.

## 16. Deliver independent Android changes in parallel

1. Assign each independent change one owner through delivery. The coordinator retains authorization, independent verdicts, audits, and conflict resolution. Escalate decisions outside delegated authority.
2. Have each owner implement, self-verify, validate, resolve review, and integrate within authorization. Independent workers verify. Publish recoverable progress early, persist completed units, and record each worker's identity, state, and inactivity threshold.
3. Inspect observable progress of workers and nested workers hourly. Replace stalled workers and propagate operator holds as prohibitions on further writes.
4. Repeat comprehensive independent verification for redesigns or new behavior. Use targeted fresh checks for minor corrections or conflicts. Equivalent wording does not invalidate behavioral checks. Verify any integration combination that changes behavior.
5. Run applicable automated checks for every revision. Require independent evidence and separate coordinator authorization before weakening a gate. Preserve external approval requirements.

See [parallel execution](../infrastructure-ci-cd/parallel-sharding.md).

## 17. Prepare independent Android changes for handoff

1. Set the owner, isolation, and independent verification requirements using [parallel delivery](#16-deliver-independent-android-changes-in-parallel).
2. Allow dependencies only where one assignment needs another's output. Reassess downstream verification if a prerequisite changes.
3. Stop at independently verified readiness and hand off to the operator for integration. Make no further edits until authorized.

## 18. Resume a previous Android testing run

1. Reconstruct state from the previous decision record, modifications, verified items, and remaining items.
2. Identify the continuation point and route the remaining work through its procedure. Keep previous conclusions as evidence rather than starting over.
3. Verify inherited success claims against the original objective. Report inherited and repeated work, the continuation point, and the resulting state.

Reconcile the saved Git revision, selected variant and latest test XML. If a screenshot or report came from the wrong revision or rendering mode, verify the affected claim again before building on it.

## 19. Checkpoint and suspend an Android testing run

1. Suspend only on explicit instruction. Complete or reverse the current indivisible operation, start no new work, and terminate delegated activity.
2. Persist a recoverable revision and identify incomplete or broken state. Do not introduce unauthorized irreversible actions.
3. Record the original outcome, active procedure, verified work, implementation state, outstanding work, artifacts, complications, and first resumption operation.
4. Deliver the checkpoint without claiming completion.

Keep reproduction XML, logs and captures outside disposable Gradle or emulator outputs. Record the exact Gradle command and missing fixture or device state for the first resumption step.

## 20. Plan a staged Compose testing change

1. Define the intended change, ordered delivery units, genuine dependencies, boundaries, and observable results.
2. Resolve empirically testable questions by experiment before finalizing.
3. Specify automated, live, and performance checks. Include the metric, method, baseline, and failure threshold. Identify operator review requirements, including review of interaction changes before integration.
4. Deliver the plan and stop until implementation is separately authorized.

Omit unnecessary planning for small assignments with obvious approaches.

## 21. Reclaim unused Android test workspaces

1. Inventory storage, age, integration state, unpersisted changes, active deliveries, and actual use. Real use overrides automated classification.
2. Select only persisted, integrated, inactive environments for removal. Seek a decision for unpersisted work or active use. Confirm authorization before removal.
3. Remove eligible environments, measure available storage again, and report what was retained.

## 22. Prepare a verified Compose change for review

1. Isolate unrelated work, arrange ordered reviewable revisions, and remove unnecessary complexity.
2. In about 40 lines or fewer, cover rationale, modification, boundaries, rejected alternatives, wider impact, and verification, in order. Omit empty sections and link extensive evidence.
3. Present verified changes as ready for review without integrating or beginning continuous readiness monitoring. The separate [automated incident workflow](host.md#66-automated-incident-processing) produces a draft.
