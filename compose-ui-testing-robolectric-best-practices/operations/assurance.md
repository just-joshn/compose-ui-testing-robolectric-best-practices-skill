# Compose and Robolectric assurance

Record the project, revision, environment, claim, method, and evidence for each result. Host-side Robolectric tests, device tests, external-service calls, formal verification, and generated-input tests establish different claims. Use the method required by the acceptance criterion.

## 50. Verification states

For each acceptance condition, the coordinator records its evidence and one normalized state:

| State | Compose example |
| --- | --- |
| Unexamined | No meaningful test or inspection of the condition. |
| In progress | A Robolectric, device, or other check has started without a final result. |
| Verified | Evidence establishes the specified condition within its stated scope. |
| Failed | A reproducible observation demonstrates the condition is false. |
| Inconclusive | Available evidence cannot establish the condition, such as an ambiguous flaky result. |
| Blocked | A required operation cannot run, such as an unavailable device or prerequisite. |

Record procedure-specific results alongside the normalized state. A successful Gradle invocation alone is not correctness; only verified establishes acceptance. A host test using a fake service cannot verify a real service call or installed-device behavior. See [test architecture](../architecture/test-architecture.md) and [reporting](../infrastructure-ci-cd/reporting.md).

## 51. Project-specific behavioral verification

If the project lacks a dependable way to exercise its actual functionality, the coordinator builds a reusable capability:

1. Discover from the project its user interactions, startup sequence, authentication, initial data, existing automation, observable outputs, and isolation constraints. Identify which interactions require a device or external service rather than a host fake.
2. Document startup and a health inspection that confirms the expected application instance, configuration, and readiness. Provide interaction procedures that exercise operations available to users, evidence capture for actions, responses and relevant side effects, reusable helpers, and cleanup that preserves evidence.
3. Create a feature catalog with normally three to five major user-facing features and a verification path for each. Use Compose semantics and actions where applicable; identify device and external-service paths separately. See [finders](../core/semantics-finders.md), [actions](../core/assertions-actions.md), and [test doubles](../architecture/test-doubles.md).
4. Before delivery, execute startup, health inspection, one documented feature interaction, evidence capture, and cleanup. Confirm the evidence remains available after cleanup. Save the command or procedure, environment, observed results, and evidence locations.

An instruction that has never successfully executed remains a draft, not a completed capability. A host harness is useful for its demonstrated scope but does not replace a live device or service path when that path is required.

## 52. Behavioral verification maintenance

The coordinator independently examines the implementation of every cataloged feature, then conducts one coordinated live pass over those features using the appropriate host, device, and external boundaries. Inspect health before the first interaction and again after unexpected failures; remove resources created during failed attempts while retaining evidence.

Correct inaccurate descriptions, extend missing verification operations, record specific unavailable prerequisites, and correct and rerun an incorrect interaction mechanism. Report broken application behavior as a defect rather than hiding it in documentation. Change the verification capability, not the application, during maintenance. Record feature-by-feature evidence and the outcome as unchanged, corrected, or blocked; deliver successful corrections together as one focused change. See [debugging](../debugging/debugging.md) and [platform boundaries](../testing-patterns/platform-boundaries.md).

## 53. Formal verification generation

Select a user-significant property difficult to establish through ordinary examples, such as a concurrent submission invariant in a Compose state holder. Choose the method from the property: state-space exploration for concurrent ordering, model checking for transition invariants, symbolic or code-level verification for input-dependent correctness, and formal proof for universal mathematical properties. If compatible formal tooling is unavailable, use generated-input behavioral examination and label it as such, not exhaustive proof.

Bind the representation to the actual Kotlin implementation, including whether operations modeled as atomic really are atomic. Record assumptions, bounds, covered code, execution method, and the last confirmed synchronization point. Deliberately introduce a violation, run the check to show it detects the violation, then remove the mutation and rerun the clean check. Retain the control and clean results. Report a successful result only for the stated property and scope; passing Compose examples, even generated ones, is not a formal proof. See [coroutines](../testing-patterns/coroutines.md) and [test data](../core/test-data.md).

## 54. Formal verification maintenance

For each maintained property, the coordinator:

1. Identifies covered Kotlin implementation and its last synchronization point, then executes the existing verification.
2. Inspects subsequent implementation changes and determines their effect on the representation and intended property.
3. Updates the representation from the implementation, executes it again, and demonstrates detection of a deliberately introduced violation. Remove the mutation after the control.
4. Updates the synchronization record only after the checks can execute and the representation is synchronized; retain commands, results, bounds, and evidence.

Examine each counterexample against actual implementation behavior. If its sequence cannot occur, correct the verification representation; if it can, report the defect. Do not weaken the intended property to make a failing check pass. A blocked check receives no new synchronization point.

## 55. Verification visualization

When presenting a formal result, derive a state-transition view from the verified representation, not from an imagined UI flow. Identify states, actions, guards, terminal behavior, and violations; map each to the relevant Compose state-holder behavior. Distinguish always-invalid states from mixed valid/invalid underlying conditions, unproven relationships, hidden or consolidated transitions, and shortest demonstrated paths to violations. Simplification must not hide a known failure path or narrow a transition guard incorrectly.

For a proof, show proposition dependencies, unsupported assumptions, and failed proof operations. Link the diagram to its model, property, bounds, and result. A UI flow diagram or generated-input trace is not itself a formal verification result.

## 57. Recurring mistake prevention

After at least two observed occurrences of a mistake category, record the occurrences and assess prevention in order: structural design, stronger types, automated validation, behavioral tests, then an explicit judgment rule. Choose the highest effective level. For example, eliminate shared mutable test fixtures structurally before relying on prose about cleanup; see [fixtures](../core/fixtures-hooks.md).

Before accepting any new automated prevention, run it against an actual historical violation and record that it detects the violation. Maintain a rule table linking each surviving rule to its enforcement mechanism and evidence. Remove a rule once its mistake is structurally impossible.

## 58. Retrospective learning

After substantial Compose testing work, the coordinator may review execution history, failures, corrections, and test evidence for durable lessons. Accept a proposed lesson only if it applies beyond this assignment, changes a future decision, belongs in an existing applicable instruction or capability, and adds information not already present. Temporary IDs, changing versions, and isolated circumstances ordinarily do not qualify.

Record accepted lessons, rejected lessons with reasons, and ideas needing structural enforcement separately. Obtain operator approval before modifying reusable instructions through this retrospective. Do not edit distributed instruction files directly; create an authorized local replacement instead.

## 59. Operator-specific adaptation

To propose an operator profile for Compose work, use previous interactions and corrections, delegation and verification history, writing and delivery conventions, and direct operator input. Independent investigators examine separate portions of recent history; repeated observations across at least two portions merit greater confidence. Distinguish observed preferences from inference and record their supporting history.

When updating a profile, examine evidence since its preceding modification and preserve requirements not contradicted. Include only operator-specific deviations worth recording, such as a demonstrated device-test acceptance convention rather than a generic testing rule. The operator reviews the resulting profile before delivery.

## 60. Instruction minimization

Classify each candidate Compose testing instruction as redundant with structural definition, mechanically enforceable, or judgment-dependent. Remove redundancy and replace mechanically enforceable prose with verified enforcement. For remaining judgment instructions, comparative evaluation may use one or two representative assignments and three independent executions per condition: A, complete existing instructions; B, domain-specific instructions only; C, minimal foundational instructions.

Before running the comparison, establish the retention criterion. Compare behavior, outputs, verification results, and actual instruction access, not merely prose length. Remove instructions that fail the criterion; route repeated behavioral failures toward structural prevention rather than adding prose. Record assignments, conditions, independent runs, criterion, evidence, and disposition.

## 61. General writing transformation

Before delivering test reports, instructions, records, or responses, revise without changing meaning. Attribute claims to their actual source or remove them; remove empty qualifiers, inflated vocabulary, artificial rhetoric, unnecessary emphasis, and redundant qualification. Use consistent terms, direct mechanisms, clear responsibility, and specific outcomes or next actions. Split overly complex sentences and replace unnecessary passive constructions. Preserve material uncertainty, including whether a result came from a fake, host test, device, external call, or formal method.

## 62. Technical documentation

Choose one primary category for each document: tutorial for guided learning, procedure for an operational objective, reference for authoritative lookup, or explanation for understanding. Separate other material where necessary. This document is a procedure; the linked technical guides supply task-specific details.

State the actor, condition, action, and expected result. Put conditions before operations, use consistent terminology, and link actual destinations. Aim for approximately 20 words per instructional sentence and 25 per explanatory sentence, allowing exceptions for clarity. When documenting commands and evidence, distinguish a host-side result from device or service verification. See [test execution](../infrastructure-ci-cd/test-execution.md).

## 63. Typed implementation discipline

When implementing Kotlin test infrastructure or application state, use types where they address a real failure risk: tagged alternatives for exclusive results, distinct semantic types for unrelated IDs, constructive constraints for valid combinations, boundary parsing for untrusted inputs, and exhaustive handling of variants. Derive definitions from authoritative types, use named arguments when ordering is ambiguous, and produce structured diagnostics that identify the test, environment, claim, result, and evidence.

For example, represent blocked and failed verification as distinct variants rather than a single Boolean. Do not add stronger types without a corresponding need; a general collection remains appropriate when all permitted operations are valid for every represented state. Types support verification but do not establish real-device or external-service behavior by themselves.
