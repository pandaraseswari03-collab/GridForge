# Control Engineering Workbench Completion Register

**Repository:** `madhuri196mishra-cpu/GridForge`  
**Implementation branch:** `feature/control-workbench-completion`  
**Integrated workbench delivery target:** `SubhenduMishra29/GridForge` PR #1696, head branch `ui-rebuild/engineering-workbench-foundation`  
**Implementation slice:** Control Engineering Workbench components within the integrated Engineering Workbench delivered through PR #1696. SLD, Protection, Studies and shared shell integration are part of the same product workbench scope.

## 1. Branch and baseline integrity

- Branch created from Madhuri fork `main` at `9c84053affc8555beb905c84a57901846f2f0c8a`.
- At branch creation, fork main compared with authoritative main SHA `76539da18a5ad4098e88ebd2893e50825fe2e279` as **5 commits ahead and 29 commits behind**.
- The fork contains five fork-only commits. They must be preserved and reviewed; do not reset, force-push, or replace the branch.
- PR #1696 is currently based on `main` at `76539da18a5ad4098e88ebd2893e50825fe2e279` and uses head branch `ui-rebuild/engineering-workbench-foundation` in the Subhendu repository. Reconcile this feature branch with the current PR head, isolate unrelated fork-only commits, and contribute the Control slice into that PR head branch. Do not target main directly or create a separate product-delivery PR for Control.

## 2. Architecture invariants

- **Core** owns canonical Control engineering state and logic semantics; it remains independent of Qt.
- **Application** owns project lifecycle, immutable commands, transactions, execution, signal resolution, validation, events, read models and evidence.
- **UI** owns presentation and transient interaction only. No direct UI-to-Core mutation.
- Control documents/programs remain distinct from SLD documents. Cross-view links use canonical equipment, terminal, measurement-channel and signal identities; no duplicate engineering authority.
- Control execution is invoked only through the Application-owned execution boundary.
- Preserve one LogicEngine execution authority for the active LadderProgram. Do not introduce a parallel ladder evaluator.
- Preserve project identity, activation generation, revision, persistence and undo/redo boundaries.
- Shared workbench shell/navigation should be reused; do not create a parallel editor host, tool registry or action router.

## 3. Initial implementation slice — 2026-12-14

### Implemented in source; execution evidence pending

- `ControlWorkspace` now composes the existing `ControlToolbar` into its editor surface.
- The complete Control workspace widget is exposed to `ControlSurfaceHost`, so the toolbar is visible with the Ladder canvas rather than remaining an unattached widget class.
- Toolbar actions route through immutable Application commands:
  - Add Ladder Rung
  - Remove selected Ladder Rung
  - Remove selected Ladder component
  - Enable/Disable selected Ladder Rung
  - Move selected Ladder Rung Up
- Execute Cycle calls `Application.execute_control_cycle()`.
- Active-project absence disables Control toolbar actions; an attempted execution is fail-closed and reported in the Control status surface.
- Cycle feedback reports simulation time and executed, failed, invalid and blocked decision counts.
- Added Qt UI tests for editor-surface toolbar composition, fail-closed execution without an active project, dispatch of rung/component actions through immutable Application commands, and event-driven canvas/status refresh after Application commands.
- Updated `GF-MASTER-0097` to source-remediated / runtime-verification-deferred, not accepted.

### Evidence boundary

The implementation has been committed to this branch, but no test run, GUI session, interactive execution, persistence test or CI result is claimed here. The tests must be executed on the current branch before the slice can be accepted.

## 4. Full Control workbench scope

| Capability | Required outcome | Current disposition |
|---|---|---|
| Ladder Diagram (LD) | Complete graphical authoring, validation, execution, debugging and persistence | Existing foundation; full acceptance open |
| Function Block Diagram (FBD) | Native graphical function-block authoring, typed ports, wiring, validation and execution | Not established; study/implementation required |
| Continuous Function Chart (CFC) | Native continuous function-block network authoring and deterministic execution semantics | Not established; study/implementation required |
| Structured Text (ST) | Typed text editor, parser, diagnostics, semantic validation and controlled execution | Not established; study/implementation required |
| Sequential Function Chart (SFC) | Steps, transitions, actions, guards, sequencing and execution semantics | Not established; study/implementation required |
| C&I / instrumentation | Instrument tags, loops, signal schedules, source/destination identity, wiring references and cross-view navigation | Partial signal/instrumentation integration; complete discipline workflow open |
| Control execution | Engineer-facing run/step/reset/stop lifecycle, time-domain correctness, input snapshots, result inspection and failure handling | Execute Cycle first slice implemented; complete lifecycle open |
| Debugging | Live values, rung/block state, force policy if supported, breakpoints/step controls, event history and provenance | Open |
| Project lifecycle | Save/reopen, schema migration, revision binding, undo/redo and activation rollback | Open for end-to-end acceptance |
| Standards integrity | Approved editions, clause-level traceability, exact applicability, versioned rules, fail-closed verification and evidence | Open; strict requirement |
| Cross-view consistency | Canonical SLD equipment and MeasurementChannel identities, signal consumer links and Protection references | Partial foundation; full acceptance open |

The language/diagram list is a product-scope target, not a claim that every IEC 61131 language is already implemented or that each is mandatory for every project. Product support and standards applicability must be explicitly decided and versioned.

## 5. Strict standards and compliance requirement

- Maintain an approved Standards Register with issuing authority, identifier, title, edition, amendments/corrigenda, publication status, jurisdiction and applicability.
- Use authoritative or licensed standards sources. Preserve technical meaning and do not paraphrase normative requirements into weaker rules.
- Map each implemented rule to exact clause/subclause and record normative/informative status, applicability conditions, exceptions and interpretation approval.
- Keep standards content, rule definitions, validation engine version and project compliance results separately versioned.
- Do not claim compliance based on symbol presence, UI display, partial rule coverage or generic engineering heuristics.
- Missing source, unknown applicability, unsupported clause, missing input or unverified calculation must fail closed as **Not Verified / Blocked**, never Pass.
- Keep **Pass, Fail, Warning, Not Applicable, Not Verified/Blocked, and Approved Deviation** distinct.
- A deviation is not compliance. It requires justification, impact assessment, authority, approval and revision provenance.
- Every finding must identify project/model revision, standard edition, clause, rule version, affected engineering identity, actual/expected values, calculation inputs and evidence.
- No compliance certificate or overall-compliant project state while mandatory applicable requirements remain failed, blocked or unverified.

Candidate families to assess include IEC 61131, ISA-5.1, IEC 62424, IEC/ISO/BIS-adopted requirements, applicable CEA regulations and project/client specifications. This is not yet an approved standards baseline; editions, clauses, Indian adoption and legal applicability require authoritative verification.

## 6. Mandatory verification gates

1. **Source and ownership audit:** inspect all callers and preserve Core/Application/UI ownership.
2. **Command-path tests:** add/remove/move/toggle rung and all component/connection edits use Application commands and preserve undo/redo.
3. **Execution tests:** active-project gating, simulation clock, measurement input resolution, interlock behavior, action dispatch, blocked/failed/invalid outcomes and atomicity boundaries.
4. **Diagram-language tests:** parser/type checker/graph validation and deterministic execution for each supported language.
5. **Persistence tests:** save/reopen, migration, identity preservation, revision and activation rollback.
6. **Qt runtime acceptance:** visible toolbar, palette, canvas, inspector, status/diagnostics, resizing, selection, navigation and keyboard interaction.
7. **Standards verification:** clause-to-rule traceability, independent reference cases, boundary/negative tests and approved deviation behavior.
8. **Cross-view acceptance:** navigate between SLD equipment, measurement channels, Control consumers and Protection references without duplicated identities.
9. **CI and regression:** run targeted tests first, then relevant broader suites; record exact commit SHA and run URLs.
10. **Contribution review:** re-fetch PR #1696 head, inspect the exact Control-only diff, preserve fork-only work and contribute the reviewed changes into the existing #1696 head branch.

## 7. Release/acceptance policy

Source presence is not acceptance. An authored test is not a passed test. Static inspection is not runtime verification. A partial implementation is not a complete workbench. No standards-compliance claim is permitted without complete applicable clause coverage and reproducible evidence.

**Current status:** Control implementation started. Initial Ladder toolbar/execution vertical slice is source-implemented; runtime verification pending. Full Control workbench remains open.


## 2026-12-14 — delivery target corrected to PR #1696

- Product-scope decision: the Engineering Workbench is one integrated workbench. SLD, Control, Protection and Studies, plus shared navigation, tool shelves/toolbars, Explorer, Inspector, diagnostics/status, project/revision lifecycle, persistence, command routing and cross-view integration belong in PR #1696.
- The earlier PR #1696 body statement treating Control/Protection as separate follow-on contributions is superseded. Control implementation on this branch is an implementation slice to be contributed into the PR #1696 head branch, not a separate product-delivery PR.
- The Control feature branch remains a working branch in the Madhuri fork. Before contribution, reconcile its fork-specific history against the current PR #1696 head without dropping fork-only work; isolate and verify the Control diff; then contribute to the PR head branch through a reviewable cross-repository contribution. Do not directly edit Subhendu main or force-push/reset either branch.
- Existing source changes and tests remain unexecuted; CI and GUI acceptance are still pending. Integration into PR #1696 does not imply acceptance.


## 2026-12-14 — cross-view selection lifecycle correction

- Control shares the canonical UI SelectionManager with other discipline workspaces. Previously, a selection event containing only an SLD/Protection/Study identity returned without clearing the Control-local selection, leaving a stale component/rung/connection target visible in the Control Inspector.
- Updated the Control selection projection to clear its local component, rung and connection selection when the shared selection does not identify a current Control component. Canonical shared selection remains owned by SelectionManager; this does not mutate Core/Application state.
- Added a Qt regression for external-workbench selection invalidating the stale Control Inspector target. Test authored; execution/CI/GUI verification pending.


## 2026-12-14 — inactive-project cross-view selection fail-closed correction

- Updated `ui/control/control_workspace.py` so a shared selection event received while `Application.read_control()` cannot resolve an active project clears the Control canvas highlight, component/rung/connection selection and Inspector target instead of retaining the previous project's selection.
- The correction is presentation-only and remains inside the Control workspace; canonical selection ownership remains with the shared `SelectionManager`, and no Core or SLD state is mutated.
- Source commit: `e372f4e2524981f0e845af092c7dd98b9551a2ff`.
- Tests, CI, workflows, imports and GUI/runtime checks were not run, per the current code-only instruction. Verification remains pending.


### Control cycle execution — explicit simulation time (2026-12-17)

- **Source present:** ControlWorkspace now exposes a numeric simulation-time input and passes the finite, non-negative value to the Application-owned `execute_control_cycle(simulation_time=...)` operation.
- **Validation boundary:** the UI rejects empty, non-finite and negative values; the Application still validates active project, signal mapping and configured MeasurementChannel clock domain.
- **Report correctness:** removed acknowledged/mismatched-feedback categories from the cycle report because this operation does not evaluate physical readback. The explicit not-evaluated statement remains.
- **Preserved integration:** the existing foundation coordinator already handles project/program/cycle runtime invalidation and cross-workspace history/state refresh; no duplicate or stale coordinator hunk was applied.
- **Still open:** Application-owned clock advancement/scheduling, authenticated feedback binding/evaluation, targeted regressions, Qt runtime and interactive Control-workbench acceptance.
- **Verification:** static source/fetch-back only; no tests, imports, CI, runtime or GUI checks were run.


### Control cycle UI boundary cleanup — 2026-12-18

- Removed duplicate cycle execution/report/reset method definitions from `ControlWorkspace`; one canonical handler now owns each operation.
- Narrowed operator-facing exception handling to `ApplicationError`, `RuntimeError` and `ValueError`. Unexpected exceptions propagate for diagnosis instead of being misreported as expected Control cycle rejection.
- Preserved the Application-owned cycle API, finite non-negative simulation-time input, read-only detached report and explicit non-acknowledgement of physical readback.
- **Verification:** source inspection and fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime or GUI checks were run. Interactive cycle acceptance remains pending.


### Application-owned Control clock — 2026-12-18

- **Implemented:** project/runtime/configuration-scoped ephemeral clock in `Application`; read-only current-time property; finite positive `advance_control_cycle(time_step=...)` API; serialized stepping under the existing Application execution lock; backward-time fence for direct explicit-time calls; reset to t=0 on runtime reset and new scope.
- **UI integration:** ControlWorkspace's time field is now a positive cycle step (default 0.01 s), and each operator cycle advances through the Application API. The UI no longer supplies an absolute simulation timestamp.
- **Failure semantics:** a raised cycle call does not advance the Application clock. A completed evaluation whose individual command dispatches fail still advances time, because the logic evaluation occurred. Project files do not persist a live runtime clock.
- **Not yet implemented:** autonomous periodic scheduler, pause/resume, deterministic batch stepping, wall-clock/real-time synchronization, and an operator-visible clock/step history.
- **Verification:** source inspection and fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control periodic scheduler and operator controls — 2026-12-18

- **Implemented:** Application-owned scheduler state and monotonic deadlines; `start_control_scheduler`, `pause_control_scheduler`, `resume_control_scheduler`, `stop_control_scheduler`, `control_scheduler_snapshot` and `poll_control_scheduler` APIs.
- **Scheduling policy:** Separate positive simulation `time_step` and wall-clock `period_seconds`; at most one due cycle per poll; skip missed wall periods rather than replaying catch-up bursts; reject manual stepping while periodic scheduling is active; serialize with project transitions and command dispatch under the Application execution lock.
- **Invalidation/failure:** stop on Control program semantic changes, runtime reset, project/runtime scope mismatch and Control workspace disposal. Cycle exceptions set failed state and suppress future cycles. Project/runtime mismatch is detected on the next poll.
- **UI:** Start/Pause/Resume/Stop controls; 20 ms Qt timer serves only as a wake-up poll, while Application owns due-time decisions and simulation clock. Execution is synchronous on the UI thread to preserve Qt/event-bus thread affinity; long cycles delay subsequent polls and missed periods are skipped. UI period minimum is 20 ms.
- **Not yet implemented/verified:** interactive acceptance; immediate stop/pause interruption during a long synchronous cycle; high-resolution real-time guarantees; hardware I/O scheduling; deterministic multi-cycle batch mode. This is an operator-driven periodic simulation scheduler, not a hard real-time PLC runtime.
- **Verification:** source inspection and fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Authenticated post-dispatch Control feedback — 2026-12-18

- **Implemented:** trusted clock snapshot from MeasurementChannelService; optional post-dispatch timestamp/domain fence on immutable ControlCycleResult; fail-closed behavior when the trusted clock is unavailable.
- **Acknowledgement rule:** ControlFeedbackEvaluator requires matching project generation and trusted timestamp domain, plus a sample timestamp strictly later than the Application's post-dispatch completion fence. A retained sample from before the command cannot acknowledge it.
- **Operator workflow:** ControlWorkspace exposes Evaluate Readback for the most recent cycle. Only successfully executed decisions with configured feedback bindings are evaluated. No automatic evaluation occurs at dispatch completion, preventing a prior sample from being misrepresented as readback acknowledgement.
- **Trust boundary preserved:** MeasurementChannel sample ingress still requires signed attestation verified by the configured deployment source verifier; provenance labels alone do not authenticate a source. Missing verifier/clock authority fails closed.
- **Verification:** source inspection and fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run. End-to-end hardware adapter authentication and interactive acceptance remain open.


### Canonical component capability coverage — Issue #1032 (2026-12-18)

- **Implemented:** headless capability registry in `core/control/component_capabilities.py`; exact Core input/output port introspection; configuration schema and factory; persistence/execution flags; palette metadata; presentation keys; Inspector editor metadata; commissioning marker; immutable capability matrix API.
- **Integrated:** Core configuration serialization/reconstruction/validation; Application Control service supported types and construction; `Application.supports_control_component`; Control palette component descriptors; canvas capability/presentation resolution; Inspector editor affordances; `core.control` public exports.
- **Comparator lifecycle:** existing UndervoltageComparator remains available only with explicit pickup and unit configuration. The existing Application signal mapping enforces VOLTAGE type, explicit phase/basis and exact unit agreement; TRIP is a Boolean output available for action binding. It is marked commissioning-required in the canonical contract.
- **Additional preservation:** contact type identity and generic latch SR/RS priority are persisted/restored; explicit TON/TOF/TP aliases resolve to their matching implementations.
- **Acceptance artifact:** `audit/CONTROL_COMPONENT_CAPABILITY_MATRIX.md`; dynamic exact port/schema matrix via `control_component_capability_matrix()`.
- **Verification:** source inspection and fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run. Full create/configure/connect/evaluate/save/reload acceptance remains open.


### Control diagnostic navigation — identity and project-scope correction (2026-12-18)

- Re-audited the existing CTL-17/CTL-18 implementation on PR #1696. The initial source was present but had material gaps: action-binding fallback used a non-canonical component field; interlock IDs were not matched to the action binding; configured interlock input names could be mistaken for component IDs; and the resolver did not validate the read-model project identity.
- Corrected the Application resolver to validate active lifecycle state and read-model project identity under the Application execution lock. The pure resolver now validates action/control/interlock relationships, exact component IDs, configured/observed input names and exact four-part source identities, and distinguishes resolved, missing, partial, ambiguous and unavailable results.
- Corrected the UI to enable navigation for any structured target identity, pass component IDs when present, revalidate project ID/read-model identity/activation generation before canonical SelectionManager selection, and expose matched inputs/sources in operator status.
- CTL-17/18 remain IMPLEMENTED—UNACCEPTED. CTL-19 remains PARTIAL; no engineer-journey or GUI acceptance is claimed.
- Verification: source inspection and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-19 — read-only execution report and operator navigation (2026-12-18)

- Source implementation is present for read-only executed/failed/invalid/blocked outcome reporting, decision reason/diagnostic display, explicit non-acknowledgement of physical readback, and structured interlock/input/quality/source provenance.
- Operator navigation uses the corrected project-scoped resolver and canonical Control selection path; matched input names and source identities are presented after a unique target is selected.
- CTL-19 status: IMPLEMENTED—UNACCEPTED. Runtime/GUI engineer-journey acceptance remains deferred. CTL-20 persistence, CTL-21 undo/redo, CTL-22 reset/restart and CTL-23 full journey remain open.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-20 — Control persistence source reconciliation (2026-12-18)

- The active PR #1696 branch already persists and restores the project-owned ControlConfiguration and ControlSignalMapping through ProjectPersistenceService and Application bootstrap. No duplicate persistence implementation was introduced.
- ControlConfiguration includes program/rungs/components/configuration/connections/dependencies, action bindings, interlocks, dynamic associations and feedback bindings; signal mapping preserves source/destination and typed contracts.
- Project activation/save paths retain project ownership and mapping snapshots. CTL-20 status: IMPLEMENTED—UNACCEPTED; save/reopen identity acceptance remains deferred. CTL-21..23 remain open.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-11 — cooperative cancellation and operator execution (IMPLEMENTED—UNACCEPTED, 2026-12-18)

- Periodic scheduler cycles and manual Execute Cycle now execute on an Application-owned single-worker executor. Manual stepping uses advance_control_cycle_async; scheduled polling uses poll_control_scheduler_async. The ControlWorkspace timer submits/collects Futures instead of running the cycle synchronously. Future coordination uses a short-held lock separate from the worker-held Application execution lock; scheduler state/error reads on the UI thread are non-blocking.
- LogicEngine checks a thread-safe cancellation Event between component evaluations, propagation passes and immediately before evaluation commit. Its existing evaluation snapshot rollback restores component state, signal snapshots and evaluation time when cancellation occurs.
- ControlEngine propagates cancellation through action evaluation. ControlCycleService translates cancellation into ControlCycleCancelled and retains the final pre-dispatch fence; cancellation before evaluation commit rolls back partial logic state and prevents dispatch; a Stop request after commit allows the current dispatch to finish atomically.
- Application Pause and Stop set thread-safe requests and return without waiting on the worker-held execution lock. Pause takes effect after the active cycle completes atomically; Stop cancels before evaluation commit or lets a post-commit dispatch finish atomically. Application shutdown fences scheduled and manual cycles and releases the worker executor.
- main.py configures UIUpdateBoundary(queued=True). The direct StatusPlugin and ProtectionWorkspace Application-event subscribers also queue worker-originated widget refreshes through Qt signals; same-thread delivery remains synchronous.
- Remaining: cancellation is cooperative at component boundaries and cannot pre-empt a component already executing; live runtime/GUI acceptance remains deferred. CTL-11 is IMPLEMENTED—UNACCEPTED.
- Source commits: 63caf5d36ef75b445288dd8564dd64c48b01371c; e615576c80684a03708ec6d43dd5e44788faa143; b2b7b49fbfe6ade9e8b035387e7520dd5d38e9b8; 30370e3f9989bad57d6e7ae10afd13c549b2f575; c7d5565155fd64fb66d94a91c108ee0df0ef97cd; 9ec4f841dcc90b38db89e8885148f7c7f7682f93 and 8dd761bc35e2d39461cb6cb8742f439fa9b96992; b2b48ce3b483a65265d6ba7db91edd58cf95a41b; 86c9d977f1182571699c5388dbb0711b31196f66; a7e501a6410489f4bd678a8e3eef980273ad6ebf; f74e10a047c0819dd9e8ee49b04ffc473424ef4a; b0a48ce061606dfe02bc78ad580acf27cc438747; c6891cd925a133d35bab10b6fe5b1e70662f1ff0; 711ba4b65b1b514ca7aa68f75d3b91b26ecfd768.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

- Additional source commits: 2bc07eddeacb284212582130ca3da09ec1b17311; c0589ffbe1a17d8c1ad418ccb46e439e9f890b96; c132c735b257f47361d827586a06aa15ab59aedc; f2440ebc09e81473f1c4ab184f7bffab9843af4a; 4e5272153a2870992401eb3ac3427e1caa4cf9ff; ad97e8744d5bc3ac4beac80d3b1c8baf8886f6e1; bcae2422f20ca20edea8d4c695317c71cf810aa7; dba329fe3e97550e9026ed189fd3fd50f2897e55; a906af86c67b73509162fba20952942a35cb214b; 14804509d5c4ce7ade3c5b507c16bbbbdd43b092; 8441191d75709eb43e373e388ac2245ca7a73577.


### 2026-12-18 — CTL-12 Application-owned scheduler lifecycle fencing

- Added `Application._fence_control_execution_for_lifecycle()` and serialized the complete lifecycle transition under the Application execution RLock. Project discard/new/open/close transitions fence scheduled/manual cancellation, wait for any already-running atomic cycle, and keep new manual submissions excluded until activation and revision reconciliation finish; queued stale Futures retain handles for UI result collection but cannot evaluate against the replacement project.
- Control program/configuration mutations, including history replay and action-binding changes routed through Control semantic events, now set both scheduled and manual cancellation Events and clear pending Pause before invalidating scheduler state. Queued manual work therefore cannot begin evaluation against a changed Control program.
- Runtime reset requests cancellation before acquiring the execution lock, then resets the engine, simulation clock and scheduler scope within the existing serialized Application boundary.
- Scheduler scope mismatch also fences both cancellation Events before reporting the stale project/runtime failure. Existing failed-state handling prevents automatic resubmission; explicit Start establishes a fresh scope and clears cancellation.
- Workspace disposal already stops the Qt timer, requests Application Stop (which fences scheduled and manual work), disconnects its canonical selection callback and disposes the projection coordinator. Existing queued event bridge and disposed poll guard prevent a late Future from being presented through the disposed workspace.
- CTL-12 source status: IMPLEMENTED—UNACCEPTED. Source/fetch-back review only; no runtime or GUI acceptance.


### 2026-12-18 — CTL-13 manual/scheduled arbitration and deterministic cycle outcomes

- Application now retains explicit ownership of one outstanding manual Future and exposes `collect_manual_control_cycle_future()`. A second manual submission is rejected until the prior result is collected; scheduled Start and Resume reject while a manual result remains outstanding. Scheduler restart rejects an uncollected scheduled Future, and manual stepping while the scheduler is paused rejects until its scheduled result has been collected.
- The existing single-worker executor and Application execution RLock serialize all accepted cycles. Manual submission is rejected while the periodic scheduler is running; Pause retains the scheduler's policy and clock while allowing a manual step only after the in-flight scheduled result has been collected. Resume cannot race an outstanding manual cycle.
- Application simulation time remains project/activation/configuration scoped and non-decreasing. Manual steps require a finite positive `time_step`; scheduler cadence uses Application-owned monotonic deadlines, skips missed wall-clock periods instead of replaying bursts, and advances simulation time only when a cycle evaluation completes. Failed/cancelled evaluation does not advance the clock; per-action dispatch failures are represented in the completed result.
- Scheduled and manual Future result handling now catches ordinary execution exceptions and renders stable `ExceptionType: message` diagnostics rather than allowing unexpected worker exceptions to escape a Qt slot. Application scheduler failures retain the same structured type/message in scheduler error state and require explicit restart.
- CTL-13 source status: IMPLEMENTED—UNACCEPTED. Static source/fetch-back only; runtime timing, race and failure-path acceptance remains pending.


### 2026-12-18 — CTL-14 authenticated post-dispatch physical readback

- Re-audited the existing Application and MeasurementChannel path. After a successful Control cycle evaluation/dispatch, Application captures `MeasurementChannelService.trusted_time()` and its configured clock domain into the immutable `ControlCycleResult.feedback_not_before` / `feedback_timestamp_domain` fence. If trusted time is unavailable, execution remains valid but acknowledgement is disabled.
- `Application.evaluate_control_feedback()` requires an active matching project/activation generation, the exact successfully executed decision and its configured feedback binding, and a non-null trusted post-dispatch fence. It obtains a detached authenticated `MeasurementFeedbackSnapshot`; the service requires configured producer verification, trusted clock/domain, source identity, sample sequence and freshness policy, and withholds values for invalid/stale/unavailable samples.
- `ControlFeedbackEvaluator` rejects wrong channel/project/generation/source/domain, missing fence, future/invalid/stale samples and samples whose timestamp is not strictly later than the post-dispatch fence. Only the explicitly invoked ControlWorkspace Evaluate Readback action calls this path; command dispatch is not represented as physical acknowledgement.
- CTL-14 status: IMPLEMENTED—UNACCEPTED. Static source review/fetchback only; authenticated producer, clock and post-dispatch sample acceptance remains pending.


### 2026-12-18 — CTL-15 fail-closed action interlock authoring and evaluation

- Core runtime and persisted `InterlockConfiguration` now reject empty or duplicate required input names; an empty interlock can no longer evaluate permissively by vacuous truth.
- Control Inspector now presents the action-interlock selector, supports multi-select of exact input ports, creates an interlock with the selected port names (not the component ID), and allows an action binding to reference the selected interlock. Action binding creation verifies that all required ports belong to the selected logic component.
- The signal-mapping list identifies interlocks with missing mapped inputs. Application mapping validation rejects ambiguous same-name interlock inputs mapped from different Control components for one action. Incomplete mappings remain authorable incrementally but the runtime fails closed until every required input is supplied.
- Existing Core evaluation requires every required input, explicit VALID quality, finite timestamp, and either exact same-cycle timestamp or a matching trusted timestamp domain plus finite bounded `stale_after`. Missing/malformed/invalid/stale/future/mismatched inputs block the action and retain input/source attribution. Only permissive candidates enter `ControlExecutionService.execute`; blocked decisions are excluded from dispatch.
- CTL-15 status: IMPLEMENTED—UNACCEPTED. Static source inspection/fetch-back only; commissioning and runtime no-dispatch acceptance remains pending.

- Inspector also exposes guarded removal of a selected interlock. Removal remains subject to the Application configuration invariant: an interlock still referenced by an action binding cannot be deleted until that binding is reconfigured/removed.


### 2026-12-18 — CTL-16 engineering source-to-diagnostic provenance

- `ControlSignalMapping.resolve()` carries the source identity tuple (domain, element type, object/channel ID, signal) into each measurement-backed interlock envelope alongside source quality, quality marker, timestamp, timestamp domain and bounded freshness metadata. Plain Core values do not acquire synthetic quality/timestamp provenance and therefore cannot satisfy a required interlock input.
- `ControlInterlock.evaluate()` retains the identities for the inputs responsible for a blocked/missing/stale/invalid outcome. `InterlockResult` carries input names, quality and source identities; `ControlEngine` copies them into immutable `ControlDecision` blocked-decision metadata.
- `ControlCycleResult.diagnostic_records` materializes structured blocked diagnostics with Control ID, interlock ID, blocking input names, quality and source identities. ControlWorkspace renders this provenance in the execution report and structured diagnostic list; missing source identity is explicitly shown as unavailable rather than inferred.
- Existing project-scoped diagnostic navigation resolves source identity through the active Control read model/mapping and activation generation, with unique/partial/ambiguous/unavailable outcomes; no global or cross-project lookup is used.
- CTL-16 status: IMPLEMENTED—UNACCEPTED. Static source/fetch-back only; full engineer journey and live source-to-diagnostic acceptance remains pending.


### 2026-12-18 — CTL-21 Control project undo/redo reconciliation

- Static re-audit covered every registered Control mutation: component create/remove/configure, signal connect/disconnect, dependency add/remove, rung add/remove/move/enable, element move, action binding add/remove, interlock add/remove, dynamic association add/remove and project signal-mapping replacement. Each Application handler records a transaction inverse; mapping replacement records the previous immutable mapping. ControlCommandHandlers wraps each mutation with aggregate configuration and current signal-mapping validation so failed mutations roll back.
- Component removal inverse restores component identity/order/position/runtime state and affected connections/dependencies. Component configuration inverse restores the prior component, state, connections and dependencies. Other configuration/list mutations restore their prior immutable tuple; wiring and ordering operations record their exact inverse.
- Application project undo/redo uses project-scoped CommandManager history, performs protection reconciliation and validation invalidation, and republishes semantic Control events so Control projection, scheduler invalidation and diagnostics refresh consistently.
- ControlWorkspace history now requests non-blocking Application Stop before invoking undo/redo; it no longer reads the lock-taking scheduler snapshot before issuing cancellation. This fences active and queued manual/scheduled cycles before history waits for the serialized Application boundary.
- CTL-21 source status: IMPLEMENTED—UNACCEPTED. Static inverse coverage review/fetch-back only; engineer journey, undo/redo state equivalence and runtime acceptance remain pending.


### 2026-12-18 — CTL-22 runtime reset/restart generation fencing

- Added an Application-owned monotonic `control_runtime_generation`. It advances under the execution lock before project lifecycle transitions, after persistent Control program/mapping mutations, and before an explicit runtime reset. A failed reset/transition still invalidates prior results, which is fail-safe.
- Every Application-executed `ControlCycleResult` carries the generation at which its evaluation and dispatch completed. The immutable result validates the generation field. UI presentation discards a result whose generation no longer matches the active Application runtime; stale worker Futures therefore cannot restore pre-reset reports or re-enable readback.
- `Application.evaluate_control_feedback()` now requires both project/activation identity and exact runtime-generation identity, in addition to the trusted post-dispatch feedback fence and exact executed decision. A pre-reset/pre-mutation result cannot acknowledge a post-reset runtime.
- Explicit reset continues to cancel queued/in-flight manual and scheduled work, reassert cancellation under the execution lock, reset the LogicEngine, stop scheduling, clear scheduler scope/deadline/error, reset the project-scoped simulation clock to zero, and publish `ControlStateChanged`. The existing queued ControlUpdateCoordinator runtime-reset path clears workspace presentation; explicit Start establishes fresh scheduler scope and cancellation state.
- CTL-22 source status: IMPLEMENTED—UNACCEPTED. Static source/fetch-back only; reset/restart, stale Future and feedback rejection acceptance remains pending.


### 2026-12-18 — CTL-23 end-to-end Control engineer journey source reconciliation

- **Create:** searchable/registered Control component tools are generated from the canonical Core capability registry; the Control interaction path commits through Application Control commands.
- **Configure:** Inspector edits supported timer and undervoltage component settings through Application commands; canonical capability metadata supplies supported editor/configuration contracts.
- **Connect:** Ladder canvas/interaction uses Application-owned Control connection commands and read-model projection; signal/dependency wiring remains headless in Core.
- **Map:** Inspector creates typed Core/MeasurementChannel source-to-Control-input mappings through `SetControlSignalMapping`; Application validates active project source, destination port, type/phase/unit and action identity contracts.
- **Interlock:** Inspector supports selecting exact required input ports, creating/removing fail-closed interlocks, attaching an interlock to an action binding and displaying missing mapped inputs. Invalid/stale/unavailable inputs block dispatch.
- **Evaluate/dispatch:** manual and scheduled cycles run on the Application-owned worker and shared execution boundary; ControlEngine evaluates logic/interlocks and ControlExecutionService dispatches only permitted decisions.
- **Readback:** explicit Evaluate Readback uses authenticated MeasurementChannel samples, trusted post-dispatch time/domain and project/runtime generation fences; dispatch is never treated as physical acknowledgement.
- **Save/reopen:** `ProjectPersistenceService` serializes `ControlConfiguration` and `ControlSignalMapping` into project.json; loader reconstructs/validates them and bootstrap activates them transactionally with project/measurement scope.
- CTL-23 source status: IMPLEMENTED—UNACCEPTED. Static source trace/fetch-back only; the complete engineer journey and save/reopen runtime acceptance remain pending.


### 2026-12-18 — PRO-01 Protection workspace activation and shared-shell integration

- `PROTECTION_WORKSPACE_ID` is registered in the canonical `default_workspaces()` set with the Protection Editor definition and shared engineering regions; WorkspaceManager/WorkspaceController/WorkspaceRealizer therefore activate it through the same shell navigation and persisted workspace layout as SLD and Control.
- Main composition root constructs one `ProtectionWorkspace` with the canonical Application and SelectionManager, exposes its Canvas as the Protection surface, and routes its Explorer, Inspector, Diagnostics and Status widgets into the shared `ControlSurfaceHost` regions. The Protection tool definitions join the shared contextual tool catalogue and activate through `ProtectionWorkspace.activate_tool_id`.
- ProtectionWorkspace owns the read-model Explorer, diagram Canvas, Relay Details/Measurement Bindings/TCC/Analysis Coverage/Coordination Study Inspector tabs, Diagnostics and Status projections. Project events refresh/reset presentation; worker-published events are queued to the Qt owner thread; selection is shared through the canonical SelectionManager.
- Disposal disconnects Application event subscriptions and queued signals, disposes Explorer/Canvas/Inspector/Status/TCC/interaction subscriptions and cancels the workspace state machine.
- PRO-01 source status: IMPLEMENTED—UNACCEPTED. Static composition/source trace only; visual layout, navigation, selection and lifecycle GUI acceptance remains pending.


### 2026-12-18 — PRO-02 CT/PT/CVT association and commissioning tranche (PARTIAL)

- Protection measurement binding authoring now includes CT current channels as well as PT/CVT voltage channels. CT ratio is read from the authoritative physical instrument `ratio`; PT/CVT ratio remains `voltage_ratio`. Channel source identity, signal type and phase are checked against the selected physical instrument. Source endpoints are offered for every equipment family with declared terminal roles, plus explicit Bus attachment endpoints.
- Corrected the binding inventory to consume detached Application read models whose `source_endpoint_reference` is a mapping, not a live EndpointReference object. It now validates source equipment/endpoint kind/role/electrical side and channel/instrument agreement, and displays commissioning state.
- Added an Inspector commissioning workflow for persisted CT/PT/CVT bindings: explicit primary/secondary ratings, exact binding ratio, phase from the configured channel, explicit P1/P2 or H1/H2 polarity, approved commissioning revision and source terminal/Bus attachment identity. Application commissioning command validates the record against the authoritative binding and MeasurementChannel. Bus attachment commissioning is represented explicitly as `BUS_ATTACHMENT:<attachment_id>`; no terminal/polarity/ratio inference is performed.
- Existing Protection Function Catalog and typed settings editors remain available for existing configurations. **Remaining PRO-02 gap:** the catalog-driven Inspector dialog now creates supported implemented functions against a selected relay, requires compatible MeasurementChannels for every declared input, and initializes/edit settings only from canonical settings contracts/defaults. ANSI 50N/51N/64 remain excluded until their dedicated residual-current source configuration and multi-CT commissioning workflow are completed. PRO-02 remains PARTIAL pending that residual-current authoring path and runtime commissioning acceptance.


### 2026-12-18 — PRO-03 source instrument, terminal, polarity, phase and unit contract audit

- Protection function input contracts declare accepted signal type, phase/sequence, numeric representation and compatible engineering units. `validate_protection_input_contracts()` is called by `ProtectionConfigurationService.validate_configuration()` for every configured function input; invalid channel IDs, signal family, phase, unit, availability or quality fail configuration validation.
- Physical measurement binding validation requires an authoritative CT for current or PT/CVT for voltage, verifies exact source equipment and endpoint family, electrical side/terminal role, configured ratio against physical instrument ratio, and the instrument's actual secondary terminal. CT primary-side association is resolved through topology and persisted as P1/P2 component identity/fingerprint; unsupported or ambiguous topology fails closed.
- Commissioning evidence additionally binds the exact instrument, measurement binding, channel, ratio, phase/sequence, terminal/Bus attachment and explicit P1/P2 or H1/H2 polarity to the authoritative channel's source, signal type and polarity sign. ANSI 87 and other instrument-dependent paths require commissioned evidence before acceptance/evaluation.
- CT/PT/CVT binding Inspector now applies matching UI filters for signal family and phase and displays physical ratio/commissioning state; Application remains the final validation authority.
- PRO-03 source status: IMPLEMENTED—UNACCEPTED. Static contract/service review only; per-function physical wiring/phase/polarity commissioning acceptance remains pending.


### CTL-19 — Inspector mapping/source focus refinement (2026-12-19)

- **Implemented — unaccepted:** after the Application resolver returns one unique active-project component, ControlWorkspace selects it through the canonical SelectionManager and focuses exactly one matching project signal mapping in ControlInspector.
- The Inspector selects the exact source row when present. Duplicate mapping candidates remain unselected; missing mapping/source projections are reported explicitly and never inferred.
- The read-only report, project/read-model/activation-generation fencing and Core → Application → UI ownership boundary are preserved.
- **Acceptance pending:** engineer-journey and interactive navigation across component, mapping and source, including missing/ambiguous targets and project-switch cases. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Stale contribution reconciliation — 2026-12-19

- Reconciled Madhuri PRs #1766, #1768, #1769, #1770 and #1700 against current canonical #1696.
- Cycle execution/reporting and lifecycle clearing (#1766), ladder move preview/retry (#1768), Control feedback evidence/freshness/persistence/project fencing (#1769), and transactional runtime reset (#1770) are already present in newer canonical source.
- The production portions of broad workspace integration PR #1700 are superseded by newer canonical workspace, Application, selection-domain and Protection-selection code.
- All five stale PRs were closed with reconciliation comments as superseded; none was merged wholesale. The two standalone regression modules from #1700 and its legacy Qt toolbar suite remain unadopted pending API review/re-authoring.
- Status remains implemented-source / unaccepted. No tests, imports, CI, startup, runtime or GUI checks were run.


### CTL-06 — canvas connection selection incarnation fence (2026-12-19)
- _ControlConnectionItem now carries both endpoint component incarnation UUIDs in addition to its semantic connection tuple. ControlCanvas.connection_incarnation_identity() resolves the pair from the current immutable Control read model; hit existence is now backed by the same identity-bearing lookup.
- LadderInteraction stores selected_connection_instance_ids alongside the semantic tuple. The shared SelectionManager receives the semantic connection identity plus both UUIDs, so removing/re-adding a component under the same semantic ID produces a distinct selection identity. The Inspector callback retains its existing semantic tuple contract but is invoked only for an accepted selection.
- The disconnect gesture compares the selected UUID pair captured from the canvas projection with the current Application read model before constructing the command. A stale selection is rejected rather than disconnecting a newly recreated connection that happens to reuse endpoint names.
- Added tests/ui/test_control_connection_incarnation_selection.py for graphics-item identity, selection-manager identity, and stale-selection rejection. Tests are authored only; not run.
- Atomic independent-project-fork UUID remapping remains open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-06 — Control clone/fork identity mapping (2026-12-19)
- Added ControlConfiguration.clone_for_project(project_id): produces a detached Control aggregate for a new project identity while preserving every component incarnation UUID (clone policy).
- Added ControlConfiguration.fork_for_project(project_id): creates one old-to-new UUID mapping and applies it to component records, Ladder element references, logical connection endpoints, explicit dependency endpoints, and action-binding source references. Semantic component IDs, rung IDs, action IDs, equipment IDs and measurement-channel IDs remain unchanged.
- Both operations build a detached serialized payload and rehydrate/validate a new ControlConfiguration before returning it; the source aggregate is not mutated. A failed validation therefore cannot publish a partially remapped aggregate.
- Added authored regressions for clone preservation, independent-fork remapping across all Control-owned component references, source immutability, and distinct project identity requirements. Tests were not run.
- Boundary update: the Control aggregate clone/fork contract is now wired into ProjectPersistenceService, ProjectLifecycleService and Application.duplicate_project(). The copy is detached and does not activate or mutate the current project. Remaining acceptance is the UI duplicate/fork journey, complete project-domain provenance audit, save/reopen, stale-safe Inspector callers, undo/redo and authorized verification. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).


### CTL-10 — contribution reconciliation from PR #1914 (2026-12-19)
- Selectively ported the production rollback correction from Madhuri PR #1914 into canonical PR #1696: the project activation compensation now snapshots the exact prior ControlCycleService and restores it with the previous Control configuration, generation and signal-mapping provenance if a later activation stage fails.
- Ported Application lifecycle regression source covering exact prior-cycle/mapping restoration after a forced post-Control activation failure, successful project replacement, scheduler fencing, MeasurementChannel generation rebinding and close-time deactivation.
- PR #1914 was based on the previous canonical head and overlapped the three engineering registers. Production/test source was reconciled selectively; no wholesale stale-branch merge was performed. The three canonical registers were updated on the current PR #1696 branch.
- CTL-10 remains IMPLEMENTED — UNACCEPTED. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.



### CTL-06 — component selection/removal/move incarnation fence (2026-12-19)
- ControlCanvas now resolves the component incarnation UUID from its current immutable read-model projection.
- LadderInteraction stores the selected component UUID separately from the semantic component ID. The shared SelectionManager identity is the pair (component_id, component_instance_id); replacing a component under the same semantic ID deselects the old incarnation and selects the new one.
- Component removal captures the UUID from the canvas projection and includes it in RemoveControlComponent; the Application service rejects a stale expected incarnation.
- Component move captures the UUID when the gesture begins, rechecks it during preview and commit, and includes it in MoveLadderElement. The Application handler rejects a stale incarnation before changing rung/position.
- Added tests/ui/test_control_component_incarnation_selection.py for selection identity, replacement/deselection, stale projection rejection and expected UUID command payloads. Regression source only; not run.
- Remaining: whole-project package clone/fork workflow integration, stale-safe Inspector/other UI mutation callers, complete undo/redo and save/reopen acceptance. CTL-06 remains IN PROGRESS / UNACCEPTED. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-09 — MeasurementChannel-to-Control mapping regression reconciliation (2026-12-19)
- Integrated the reviewed regression source from Madhuri PR #1915 into canonical PR #1696: exact channel identity/provenance, no Core element fallback, signal family/phase/unit, quality/availability, freshness, timestamp-domain, publication sequence and finite analog value rejection.
- The canonical Application resolver was already enforcing these contracts; no production change was justified in this test-focused contribution.
- Tests are authored only and were not run. CTL-09 remains IMPLEMENTED—UNACCEPTED pending authorized verification and end-to-end signal-mapping acceptance.


### CTL-06 — whole-project clone/fork package lifecycle integration (2026-12-19)
- Added the persistence-owned package duplication API with clone/fork mode selection, a new project identity, recursive rebinding of explicit project_id provenance, canonical source validation and fail-closed destination collision handling.
- Connected the API through ProjectLifecycleService and Application bootstrap; Application.duplicate_project() creates a detached package and does not activate it or change the current project.
- Clone preserves Control component incarnation UUIDs; fork remaps component, Ladder element, connection, dependency and action-binding incarnation references atomically through ControlConfiguration.
- Added regression source for clone/fork persistence, provenance rebinding, source immutability, collision handling and lifecycle composition. Not executed. CTL-06 remains IMPLEMENTED — UNACCEPTED pending full UI and save/reopen acceptance and authorized verification.



### CTL-06 — Control Inspector stale-incarnation mutation fence (2026-12-19)
- ControlInspector now retains the selected component incarnation UUID alongside the semantic component ID and refuses to silently retain an Inspector selection when the same semantic ID is observed with a different incarnation.
- Added a single authoritative selected-component resolver. Configuration edits, action-binding creation/removal, interlock creation/removal and signal-mapping authoring now re-resolve the current Application read model and require the selected incarnation to match.
- UpdateControlComponent carries an optional expected component UUID; ControlApplicationService rejects stale updates before replacing the active component.
- Newly authored Inspector interlocks persist both source_component_id and source_component_instance_id in metadata. Application add/remove handlers validate that source identity against the current LogicEngine incarnation. Interlock removal command carries both expected source fields.
- Added tests/application/test_control_inspector_incarnation_guard.py for update command identity, stale configuration update rejection, and stale interlock create/remove rejection. Regression source only; not run.
- Remaining CTL-06 acceptance: full UI duplicate/fork journey, broader project-domain provenance audit, complete save/reopen and undo/redo journeys, remaining delayed UI/Inspector paths and authorized verification. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE). No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.



### CTL-06 — Control Inspector stale-incarnation mutation fence (2026-12-19)
- ControlInspector retains the selected component incarnation UUID beside its semantic component ID and clears the Inspector selection if the same semantic ID is observed with a different incarnation.
- Configuration edits, action-binding creation/removal, interlock creation/removal, and signal-mapping add/update/removal now resolve the current Application read model and require the selected incarnation to match.
- UpdateControlComponent carries the expected UUID; ControlApplicationService rejects stale updates before replacing the component.
- Inspector-authored interlocks persist source component ID and incarnation UUID in metadata. Application add/remove handlers validate the source identity; removal commands carry both expected fields.
- Added tests/application/test_control_inspector_incarnation_guard.py for command identity and stale configuration/interlock rejection. Regression source only; not run.
- CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE). Remaining acceptance: full component-family matrix, UI duplicate/fork workflow, broader project provenance audit, save/reopen, undo/redo, remaining delayed UI paths and authorized verification. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-06 — engineer-facing whole-project clone/fork workflow (2026-12-19)
- Added canonical File-surface actions for Clone Project and Fork Project. The UI routes through ProjectWorkspaceApplicationAdapter, which delegates to Application.duplicate_project() and requires a saved, clean active project.
- Destination selection and success/error feedback are UI-owned. The duplicated package remains detached; no project activation, workspace publication, active document switch or current-project mutation is requested.
- Added source regressions for saved-package delegation, unsaved-state rejection and the absence of a saved active project. Not executed.
- Acceptance remains open for GUI interaction, source/target package reopen and identity/provenance review. No runtime or GUI acceptance is claimed.
### CTL-06 provenance correction — Protection runtime snapshots (2026-12-19)
- Whole-project duplication now resets source-bound Protection runtime timer snapshots instead of copying them under a rewritten project_id. Their configuration digest and acquisition incarnation are source-project provenance, not reusable engineering configuration.
- Persisted Protection configuration is retained and rebound to the new project. The source package and its timer snapshots remain unchanged.
- Added a source regression covering valid ANSI 32 snapshot persistence, clone/reload, runtime-state reset and source preservation. Not executed.
- Broader identity/provenance inventory, save/reopen acceptance and authorized verification remain open.

 
### CTL-06 provenance correction — dynamic-model activation generation (2026-12-19)
- Project duplication resets DynamicMachineModelAssociation.activation_generation to 1 for the new project while preserving the authored model configuration and rebinding project_id.
- The activation generation is a project-lifecycle fencing token; copying the source generation would carry stale runtime scope into the duplicate package.
- Extended the persistence regression source for both clone and fork, including source preservation and Protection runtime reset. Not executed.
- Acquisition profiles, temperature instrument records, instrumentation wiring, CT transient model definitions and Protection presentation were reviewed as authored configuration/presentation payloads, not live runtime snapshots. The broader project-owned identity/provenance audit remains open.

### Cross-domain persistence correction — Study Case revision provenance (2026-12-19)
- Clone/fork rebinds persisted Study Cases to the duplicate project's initial ProjectRevision, preserving the authored typed configuration, Study Case identity and fingerprint. This prevents source-project revision counters from being reused as freshness provenance in the new project.
- Study Case persistence now round-trips all seven ProjectRevision dimensions, including instrumentation and Protection revisions previously omitted by the codec.
- Added clone/fork persistence regression source and source-package preservation assertions. Not executed; Studies freshness and lifecycle acceptance remain open.

### Study Case authored revision persistence and SLD identity (2026-12-19)
- Study Case codec now round-trips case_revision (legacy records default to 1), preserving authored edit revision separately from source_revision.
- Clone/fork regression now checks authored case revision/fingerprint retention, new-project source revision baseline, SLD document project rebinding with stable document and active-document identity, and source package preservation. Not executed.
- Madhuri PR #1920 was reviewed; stale base diverges from latest canonical head. Its SLD identity assertions were reconciled into canonical regression. Its source_revision preservation expectation was not adopted because the duplicate's project revision namespace starts at its initial baseline. No wholesale merge.


### CTL-06 — DraftNetwork duplicate provenance (2026-12-19)
- Integrated the final DraftNetwork clone/fork provenance correction from Madhuri PR #1922: collection and child activation generations reset to the new project's initial epoch; source Core Network-derived validation cache is cleared; authored pending draft content and identities are retained.
- Added clone/fork raw package assertions and source-byte immutability regression coverage. Not executed.
- PR #1922 was stale against the current canonical head; only the isolated source/test delta was ported. It is superseded, not merged wholesale.


### CTL-06 — require incarnation identity for every component configuration update (2026-12-23)
- Tightened the immutable `UpdateControlComponent` command contract: `component_instance_id` is now required and UUID-normalized into every command payload.
- `ControlApplicationService.update_component()` now rejects a missing expected incarnation before constructing/replacing the component, and continues to reject a mismatched incarnation. A semantic `component_id` alone can no longer authorize a delayed update against a replacement incarnation.
- The Control Inspector already resolves the current read model and supplies the selected component UUID; this change closes the remaining optional-command/service bypass without changing the UI flow.
- Updated compatible/incompatible replacement regressions to provide the current UUID; added source regressions for command-construction omission and direct Application-service omission.
- Static source contribution only. No tests, imports, compilation, CI/workflows, startup, Qt runtime, GUI or numerical checks were run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE); acceptance and the broader duplicate/fork, persistence, undo/redo and component-family journeys remain outstanding.


### CTL-06 — require incarnation identity for component removal (2026-12-23)
- Tightened `RemoveControlComponent`: the expected component incarnation UUID is mandatory and UUID-normalized into the immutable command payload.
- `ControlApplicationService.remove_component()` now rejects a missing expected incarnation before removing the component and continues to reject stale mismatches. The existing LadderInteraction already resolves the UUID from the current canvas projection and supplies it.
- Added command-construction and Application-service regressions for omitted and stale identities; updated the Ladder removal journey source to assert that the projected UUID is forwarded.
- This closes the optional-identity bypass on deletion alongside the update-command fence in this contribution. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE); broader lifecycle, undo/redo and save/reopen acceptance remains outstanding. No tests/imports/compilation/CI/workflows/startup/Qt runtime/GUI/numerical checks were run.


### CTL-06 — require incarnation identity for Ladder moves and signal endpoint mutations (2026-12-23)
- Tightened immutable `MoveLadderElement`, `ConnectControlSignals` and `DisconnectControlSignals` command contracts. A move now requires the component incarnation UUID; connect/disconnect each require both source and target incarnation UUIDs. Every UUID is normalized into the command payload.
- `ControlApplicationService.move_element()` now rejects a missing or stale expected component incarnation before moving the Ladder element.
- `connect_signals()` and `disconnect_signals()` now reject missing endpoint identities and compare both requested endpoint UUIDs with the current LogicEngine component incarnations before creating or removing a connection. Duplicate connect remains idempotent only for the exact current endpoint identities.
- The LadderInteraction already captures the move source UUID, resolves current source/target UUIDs for a new connection, and resolves both endpoint UUIDs for disconnection. Updated signal-journey regressions to assert those payloads.
- Reconciled the legacy `ui/tools/control_tools.py` adapters so their move, connect, disconnect and delete methods explicitly require and forward the UUIDs now required by their command contracts. No in-repository construction/call sites for these legacy adapter classes were found beyond their definitions.
- Updated direct Application service contract/lifecycle regressions for explicit identities, missing IDs and stale endpoint/move identities.
- Source fetch-back only. No tests, imports, compilation, CI/workflows, startup, Qt runtime, GUI or numerical checks were run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE); full duplicate/fork, persistence, undo/redo and project-lifecycle acceptance remains outstanding.


### CTL-06 — require incarnation identity for explicit execution-dependency mutations (2026-12-23)
- `AddLogicDependency` and `RemoveLogicDependency` now require UUIDs for both source and target component incarnations and normalize them into immutable command payloads.
- `ControlApplicationService.add_dependency()` and `remove_dependency()` reject missing endpoint identities and compare both UUIDs with the current LogicEngine component incarnations before mutating the explicit dependency graph.
- Undo payloads preserve the exact dependency endpoint incarnations. The legacy `ControlDependencyTool` adapter now requires and forwards both IDs.
- The repository contains no additional construction/call sites for this legacy adapter beyond its class definition. Configuration restoration remains a distinct reconstruction path; it intentionally resolves identities for the newly reconstructed component instances rather than replaying a stale UI command.
- Added command-construction and direct Application service regressions for missing and stale endpoint identities and successful add/remove lifecycle.
- Static source fetch-back only. No tests, imports, compilation, CI/workflows, startup, Qt runtime, GUI or numerical checks were run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).


### CTL-06 — action-binding and source-owned interlock removal fences (2026-12-23)
- `RemoveControlActionBinding` now requires the source component incarnation UUID. The Application service rejects a missing UUID, compares it with the binding's recorded source incarnation, and verifies it still matches the current LogicEngine component before removal.
- Source-owned interlock removal now requires both source component ID and incarnation UUID whenever the interlock metadata identifies an owning component. The service compares both against the selected interlock and current LogicEngine identity. Interlocks without source-component ownership remain removable without an unrelated component identity.
- Existing Control Inspector callers already supply the selected binding/interlock source identity; no production UI call-site change was needed.
- Added regressions for command construction, missing/stale/current action-binding removal and missing source identity on source-owned interlock removal.
- Static source fetch-back only. No tests, imports, compilation, CI/workflows, startup, Qt runtime, GUI or numerical checks were run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).


### CTL-06 — independent fork remaps source-owned interlock provenance (2026-12-23)
- Static re-audit of the canonical Control clone/fork boundary found that `ControlConfiguration.fork_for_project()` remapped component, Ladder, connection, dependency and action-binding incarnation UUIDs, but left `InterlockConfiguration.metadata.source_component_instance_id` bound to the source project's incarnation.
- The fork now validates each source-owned interlock's component ID and source incarnation against the original component map, then remaps that UUID through the same atomic incarnation map used by the rest of the Control aggregate. Interlock ID and semantic source component ID remain stable.
- `ControlConfiguration.validate()` now rejects partial source ownership metadata, missing source components and stale source incarnation UUIDs. Unowned interlocks remain valid.
- Extended the Control component-incarnation clone/fork regression fixture to include a source-owned interlock and an action binding that references it. Clone preserves the source metadata; fork asserts the interlock source UUID is remapped to the forked component while preserving the interlock/action relationship and source aggregate immutability. Added stale interlock metadata rejection coverage.
- Static source fetch-back only. No tests, imports, compilation, CI/workflows, startup, Qt runtime, GUI or numerical checks were run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE); full package duplicate/fork, save/reopen, undo/redo and engineer-journey acceptance remain outstanding.


### CTL-06 — interlock-mode Inspector selection incarnation capture (2026-12-23)
- `ControlInspector.enter_control_interlock_mode()` now captures both the semantic component ID and `component_instance_id` from the same current Control read-model snapshot. Missing selections clear both identities rather than retaining the previous component's incarnation.
- This closes a mode-transition gap where interlock creation/removal called the authoritative selected-component resolver without the interlock-mode entry path refreshing its incarnation identity. Switching from one component to another could therefore block valid operations or carry stale selection state.
- Added source regressions for first-entry identity capture, switching between component families, and clearing identity for a missing component. Static source only; tests/imports/compilation/CI/workflows/startup/Qt runtime/GUI/numerical checks were not run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).


### CTL-06 — fail-closed interlock-mode selection provenance (2026-12-23)
- Refined the interlock-mode correction: the Inspector no longer adopts the current incarnation from a semantic component ID alone. The mode now requires the exact incarnation captured by the canvas interaction and clears selection if the component is missing or the identity is absent/stale.
- `ControlWorkspace` forwards `LadderInteraction.selected_component_instance_id` alongside the semantic ID. This prevents a delayed mode-entry action from silently rebinding a stale canvas selection to a replacement component that reused the same semantic ID.
- Added source regression for stale canvas incarnation rejection. Static source only; no tests/imports/compilation/CI/workflows/startup/Qt runtime/GUI/numerical checks run. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).

### CTL-04 — fail-closed semantic preview capability gate (2026-12-23)
- `ControlCanvas.create_semantic_preview()` now requires a canonical Control capability that is palette-available, executable and persistable, then resolves only its declared `presentation_key`. Unknown types, non-palette generic timer capabilities and missing canvas presentations fail closed.
- Ladder placement and move preview report an explicit status and do not create a generic fallback symbol when preview creation is rejected.
- Added regression source for unknown/non-palette capabilities and concrete TON/TOF/TP/SR/RS variant identity. Source only; not executed.
- CTL-04 remains IMPLEMENTED — UNACCEPTED pending authorized verification and end-to-end placement/move acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-03 — atomic stale-projection component selection rejection (2026-12-23)
- `LadderInteraction._select_component()` now resolves the projected incarnation and verifies it against the active Application read model before changing local selection, shared `SelectionManager` state, connection selection or Inspector callbacks. Missing project, missing component and stale/replaced incarnation reject without partially changing selection.
- `select_at()` no longer clears an existing connection selection before component identity validation; valid component selection retires the connection only after the component passes validation.
- Added regression source for stale projected incarnation and absent active project, asserting previous selection and callbacks remain unchanged.
- Static source only; CTL-03 remains IMPLEMENTED — UNACCEPTED pending authorized verification and interactive stale-projection acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-10 — drain Application-owned execution Futures during workspace disposal (2026-12-23)
- Application now exposes lock-protected `control_manual_cycle_future_pending` alongside the scheduled Future pending state.
- Control workspace disposal requests Stop, remains retryable while either manual or scheduled execution is still in flight, and collects both completed Future handles before releasing the workspace. Completed cancellation/error outcomes are consumed without updating disposed UI.
- Added regression source for in-flight retryability and collection of completed manual/scheduled outcomes.
- Existing Application execution lock, single-worker executor and outstanding-Future guards continue to serialize manual/scheduled cycles; no additional arbitration change was justified.
- Static source only. CTL-10 remains IMPLEMENTED — UNACCEPTED pending authorized verification and lifecycle acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-06 — canonical SelectionManager incarnation projection (2026-12-23)
- `ControlWorkspace._on_canonical_selection()` now understands the actual SelectionManager identity shapes: component identities carry `(component_id, component_instance_id)` and connection identities carry semantic endpoints plus both endpoint incarnation UUIDs.
- Component selections are checked against the current Control read model before projection; a stale incarnation is cleared rather than rebound to a replacement with the same semantic ID. Connection selections are similarly revalidated against the exact current connection and both endpoint incarnations.
- Both identity forms are validated against one current Control read-model snapshot before projection. Stale, missing, malformed and legacy semantic-only identities fail closed; no selection is rebound by semantic ID alone.
- Component, connection and empty-selection paths consistently clear the opposite selection domain and its incarnation state. Connection projection also validates both endpoint incarnation UUIDs against the current connection.
- The Panda PR's string-only component and four-field connection fixtures did not model the authoritative composite payloads emitted by LadderInteraction; the canonical source correction now enforces the exact six-field connection identity.
- Source fetch-back only. Regression test source is deferred to the later test tranche. CTL-06 remains IMPLEMENTED — UNACCEPTED; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-06 — ignore stale queued Control selection notifications across project replacement (2026-12-23)
- `SelectionManager.selection_state_changed` carries a transient domain-selection snapshot, not a project identity or activation generation. A queued Qt delivery can therefore arrive after the active project and shared selection have changed.
- `ControlWorkspace._on_canonical_selection()` now ignores notifications after disposal and compares each delivered snapshot with the SelectionManager's current snapshot before reading the active Control model or mutating canvas/Inspector projection. A delayed old-project event cannot clear or overwrite the new project's current selection.
- Added regression source for a delayed old-project selection arriving while the new project's selection is current, plus a late notification after workspace disposal.
- No second selection authority or project token was introduced. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE). Static source only; no tests/imports/compilation/CI/workflows/startup/Qt runtime/GUI/numerical checks were run.
