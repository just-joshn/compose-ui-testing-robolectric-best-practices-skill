# Host execution and durability

## 45. Execution ownership

Own the procedure and acceptance decision. Assign bounded work, such as one variant or an independent baseline check, with one accountable owner and a named evidence location. Keep the coordinator responsible for route selection, verification, and reporting.

## 46. Worker initialization

Pass each worker the absolute installed path to `SKILL.md` and its `operations/` directory. Before substantive work, have it load the complete operating instructions and [rule index](governance.md). Read long files in bounded ranges. If a path is absent on the worker host, locate the newest installed version by recorded version metadata or report the blocker. Verify the worker is at the required application revision before execution.

## 47. Worker assignment contract

Give each worker:

- The outcome, included and excluded files or responsibilities, required instruction paths, and source references.
- The checkout and exact revision, module and Gradle variant or device, target test identifiers, and separately owned output path.
- Observable acceptance criteria, the real verification command or interaction sequence, and the evidence and limits to report.

For a flaky lock-screen test, name the original command, device conditions, logs to retain, and which checkout can be written. Workers decide reversible choices and obtain authorization for irreversible actions. Block delivery on failures attributable to the assignment. Report unrelated baseline failures separately, and keep missing coverage open. Do not add approval gates beyond the assignment.

## 48. Worker lifecycle management

Use a fresh worker for a new slice or correction round. Pass the original brief, later instructions, prior evidence, and revision. Resume only to preserve state such as an unpersisted emulator capture or an existing reproduction process. Track worker IDs, revision and evidence paths. Use different providers when cross-provider independence is required. Report missing verification as a gap if only one provider is available.

## 49. Execution resource configuration

Before writing any settings, detect what the host advertises and check every selected model and supported reasoning level. Keep provider choice separate from the reasoning budget.

| Work | Starting level | Large | Medium | Small |
| --- | --- | --- | --- | --- |
| New functionality, structural reorganization, defect and performance correction, iterative optimization, writing and judgment | Very high | Very high | High | Medium |
| Mechanical work and independent verification | High | High | Medium | Low |
| Comparative examination | Role-specific across model families | Use configured panel or pool | Use configured panel or pool | Use configured panel or pool |

Adjust writing and judgment by task difficulty. Cap reasoning at very high. Run each panel entry once. Select one eligible evaluator from a pool. Support coordinator inheritance where available.

When a host has a validated role-config writer, use it. Otherwise use its supported configuration format and write the complete validated document atomically. Preserve explicit choices, replace recognized obsolete defaults, remove retired roles, and let omitted roles resolve to defaults. Read back the resolved roles before delegating. Report unsupported settings rather than saving unsupported identifiers or treating same-provider roles as independent.

## 56. Decision recording

For substantial, unattended, or multi-stage work, maintain one append-only TSV in the persisted evidence directory. Record each important decision, abandoned approach, correction, verification result, and iteration when it occurs. Omit routine operations. The coordinator is the sole writer. Workers retain their own evidence and return stable references for the coordinator to record.

The bundled [record writer](../scripts/record_decision.py) accepts the record path, stage, decision, rationale, evidence reference, and result. Set `SKILL_DIR` to the directory containing the loaded `SKILL.md` and `EVIDENCE_DIR` to the existing evidence directory. For example, after verifying a reproduced failure:

```bash
python3 "$SKILL_DIR/scripts/record_decision.py" "$EVIDENCE_DIR/decisions.tsv" \
  reproduce "Ran the failing expiration test" "Need the original failure before editing" \
  "$EVIDENCE_DIR/before/TEST-example.ExpiryTest.xml" Failed
```

On takeover, append a start row identifying the writer and preceding interval. Before delivery, audit the rows against actual execution. Add missing decisions and append corrections for unsupported rows. Resolve every evidence reference and ensure it supports the claim. Get a separate audit from another provider and report its findings or the missing independent coverage.

## 64. Host integration

Resolve required capabilities at the point of use. Check access and permissions before relying on a tool. Record explicit omissions and block any acceptance condition that depends on a missing capability.

| Capability | Binding |
| --- | --- |
| Instruction loading and local files | Use the host's skill and file-reading tools. Resolve relative paths from the installed skill. Read bounded sections. |
| Task tracking | Use the native todo or task tracker, such as OpenCode `todowrite` or Claude Code task tools when exposed. Persist an ordered checklist if tracking is unavailable and file writes are authorized. For a read-only target, keep the list in host state or the conversation. |
| Isolated local or remote workers | Use the host worker tool, such as OpenCode subagents or Claude Code `Agent`. Isolate writable workers in distinct Git worktrees. A remote assignment requires an available remote runner or worker host, exact revision and access to required SDKs, test devices, fixtures, and artifacts. Do not substitute a local run for required remote evidence. |
| Revision and external services | Use Git for revisions and worktree state. Use an authorized forge connector or CLI to check merge, review, and CI state. Link issue, job, build and artifact identifiers. Preserve separation between readiness and integration. |
| Persistent monitoring | Prefer a configured event subscription for a known trigger with a periodic fallback. Use the host scheduler for time-based progress checks. Persist the criterion, scope, checkpoint, cadence, and stop state. If no durable scheduler is available, report that unattended continuation is blocked. |
| Android interaction and diagnostics | Use the project wrapper and real module and variant. Use the project's device test, authorized emulator or physical device, or the real service exercise required by the claim. Confirm the runtime and package before collecting semantics, pixels, logcat, test XML or traces. See [platform boundaries](../testing-patterns/platform-boundaries.md) and [Gradle execution](../infrastructure-ci-cd/test-execution.md). |

## 65. Event-triggered execution interface

Use this optional interface when the operator requests it. The UI requests a scoped action, such as rerunning a known Compose check on a nominated revision. A local service validates the action and owns the authentication secret. It sends a single authenticated request with an eight-second timeout. A failure can be recorded locally for follow-up.

On the receiving end, allow only defined actions. Validate the repository, revision, controlled variant, and test selector from event data. Resolve them to a predefined operation; do not execute arbitrary text from the UI, payload, or issue body. Keep tokens out of UI responses and logs. Send a harmless connectivity event with no write or integration effect. Verify event receipt, routine dispatch, and traceable evidence before marking the interface operational.

## 66. Automated incident processing

When the operator requests this optional automation, configure separate intake and correction routines for trusted issue and CI integrations.

1. Intake reads the original issue, variant and JUnit output or screenshot artifacts when available. Find related issues and ownership. Classify the report and register a confirmed issue when appropriate. Respond in the original discussion. Emit a trusted classification with issue and evidence identifiers.
2. Correction consumes the trusted result. Stop if another owner is correcting it. Verify a relevant existing change instead of opening a competitor. Confirm the failure repeatedly on the real affected application path. If confirmed, make one bounded causal correction in an isolated checkout and rerun the original reproduction. A verified correction produces a **draft** review artifact with before-and-after evidence.

Missing configuration, uncertain prerequisites, or a failure to reproduce ends the automation without a speculative fix. The automation does not integrate or deploy. For sensitive review findings follow the integration-readiness procedure rather than treating incident automation as approval.
