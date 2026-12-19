# GridForge V2 — Workbench Balance and Remaining-Work Register

**Baseline date:** 2026-12-18  
**Authoritative implementation branch:** ui-rebuild/engineering-workbench-foundation  
**Pull request:** https://github.com/SubhenduMishra29/GridForge/pull/1696  
**Target:** main

Purpose: master backlog for tranche-based completion of the agreed commercial engineering workbench. This register is the control list. Tasks may be marked complete only with source evidence and required acceptance evidence. Do not silently drop, merge away, or infer completion of an item.

## Status rules
- IMPLEMENTED — UNACCEPTED: source exists, required engineer journey not accepted.
- PARTIAL: some behavior exists; explicit sub-tasks remain.
- NOT IMPLEMENTED: required implementation is absent or explicitly guarded/rejected.
- UNVERIFIED: source may exist, but sufficient evidence has not been collected.
- BLOCKED: prerequisite or architecture/safety decision prevents implementation.
- COMPLETE: implementation, applicable persistence/history behavior and agreed acceptance evidence are recorded.
- Tests, imports, compilation, CI/workflows, startup, runtime, GUI and numerical checks are deferred under the current instruction. Runtime-dependent acceptance cannot be COMPLETE until later verification is authorized.

## Current balance
The branch contains a substantial SLD four-region foundation, canonical Tool Shelf/action routing, Explorer/Inspector composition and Application-backed projections; substantial Control Core/Application/UI capabilities including scheduler, feedback fencing, component capability metadata, typed signal contracts and structured interlock provenance; and selected Protection/Studies/Core/persistence work. It also contains source-only regression additions and historical CI evidence for older code heads.

**The agreed workbench is not complete, not accepted as a whole, and not merged to main.

**2026-12-19 shell tranche update:**

**2026-12-19 contextual-toolbar tranche update:** canonical action definitions now drive a second persistent contextual toolbar. Toolbar actions dispatch through UIActionRouter, use router-provided enabled/checked state, and are filtered by active workspace. The current mapping includes core SLD editing/navigation/history actions and editor-scoped Control/Protection/Studies tools. SH-04 remains PARTIAL; no GUI acceptance is claimed. Latest PR head after this tranche: `6900782fd59038cf9f9309b1f77967fa33acc629`. persistent top-level navigation and project/revision/save-state chrome have been added to `MainWindow` and wired to the composition-owned `WorkspaceController` / `ProjectWorkspaceApplicationAdapter`. SLD, Control, Protection and Studies navigation have activation routes. Project, Libraries and Reports remain visible but disabled because independent canonical workspace definitions/activation routes are not yet implemented. This is source implementation only; no execution or GUI acceptance is claimed.** PR #1696 was re-fetched at the start of the 2026-12-19 Subhendu shell tranche as Open, Draft, mergeable, base main at 46c5917915b0abf9a179cbfcffca4ee8cb922022 and head 6aa848dd058cba3f0779512cb3c13949e9e8ee21. The shell implementation below has since advanced the PR head; the latest head is recorded in the tranche entry. The source/register commits remain on the Draft branch; no merge or issue closure is authorized.

## Tranche 0 — Baseline, inventory and integration control
- [ ] T0-01 Re-fetch authoritative PR #1696, current branch head, base/main head, open PRs and issue links before each integration tranche.
- [ ] T0-02 Maintain contribution disposition: already present / selectively integrated / rejected as duplicate or stale / still needed / blocked. Never describe already-present work as newly merged.
- [ ] T0-03 Reconcile relevant contributor branches and PRs selectively; avoid wholesale merges of divergent branches.
- [ ] T0-04 Keep this register, Modification_Register.txt and Engineer_Journey_Functional_Traceability_Register.md synchronized for every material tranche.
- [ ] T0-05 Preserve Core → Application → UI boundaries; no Qt/scene objects in Core and no direct UI mutation of Core state.
- [ ] T0-06 Keep current instruction: source correction only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks until authorized.
- [ ] T0-07 Keep PR #1696 Draft and main unchanged until merge gate is reviewed and authorized.



**2026-12-19 global command/equipment search tranche update:** extended the existing command palette to include searchable active-project equipment results sourced from `Application.read_network()`. Selecting a result validates the current project object, activates SLD, selects its exact equipment identity and reveals Explorer. SH-05 remains PARTIAL; no GUI acceptance is claimed.

## Tranche 1 — Shared commercial application shell
- [ ] SH-01 Complete persistent application chrome showing project identity, revision, dirty/save state and active workspace. **PARTIAL —** project identity, save/dirty state and active workspace are projected in the persistent top chrome; revision displays only when exposed by ProjectContext. Revision source and complete project/revision lifecycle acceptance remain open.
- [ ] SH-02 Complete persistent top navigation: Project, SLD, Control, Protection, Studies, Libraries, Reports. **PARTIAL —** all seven entries are represented; SLD, Control, Protection and Studies are enabled; Project, Libraries and Reports are deliberately disabled until their canonical workspace routes exist.
- [ ] SH-03 Ensure navigation switches workspaces within one application shell, not disconnected mini-apps or duplicate shells. **PARTIAL —** the four enabled engineering entries activate canonical workspaces in the same shell; the three disabled entries remain outstanding.
- [ ] SH-04 Complete contextual toolbar/action routing for each workspace using canonical action definitions. **PARTIAL —** added a persistent contextual toolbar projected from canonical ActionDefinitions and routed through UIActionRouter. SLD editing/navigation/history actions and editor-scoped Control/Protection/Studies tools are included. Remaining: complete workspace-specific non-tool actions, context/selection refresh coverage, and later GUI acceptance.
- [ ] SH-05 Implement global command/equipment search with actionable results and correct workspace routing. **PARTIAL —** the existing Ctrl+K command palette now searches the active project's Application network read model as well as canonical actions/tools. Equipment results route to SLD, validate the current identity, select the exact equipment ID and reveal Explorer. Remaining: broader cross-workspace object search, result freshness/ambiguity handling and GUI acceptance.
- [ ] SH-06 Complete shared project/document switching and active-project scoping for all workspace services and diagnostics. **PARTIAL — 2026-12-19:** shared Messages/Events now tracks the active Application project ID, clears event history and targeted diagnostic navigation on ProjectLoaded/ProjectClosed, and ignores events that lack or mismatch the active project identity. Main composition supplies active ProjectContext ID and ProjectLifecycle.activation_generation. Event projection now rejects messages without matching project ID and activation generation, ignores queued ProjectLoaded notifications that do not match the live lifecycle, and ignores delayed ProjectClosed notifications while a newer project is active. Existing ProjectWorkspaceApplicationAdapter remains the canonical transactional project/document switch authority. Remaining: audit and scope every Control/Protection/Studies/SLD service and diagnostic stream; confirm non-Study event producers consistently publish project_id + activation_generation; verify document switching and stale async result rejection. Source-only; no tests/runtime/GUI checks. **2026-12-19 producer correction:** ElementUpdated now retains project_id, activation_generation and command provenance at the top-level event payload while preserving its existing changes mapping; the Application model-event publisher supplies the scope metadata explicitly. Remaining producer/consumer audit is still open. **2026-12-19 event-message fail-closed correction:** `ApplicationEventMessagesProjection` now accepts activation generations only as positive non-boolean integers, rejects malformed event generations without coercion, and requires `ProjectLoaded` to carry explicit project ID + generation exactly matching the live lifecycle before clearing/reinitializing history. Missing live generation also rejects the notification. Source fetch-back verified; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. **2026-12-19 Control projection scope correction:** `ControlUpdateCoordinator` now requires every non-`ProjectClosed` event to carry an exact nonblank `project_id` and a positive non-boolean integer `activation_generation` matching the live activation. Missing, malformed, coercible or foreign-project metadata is rejected before history/state/runtime/canvas refresh; no string/float/bool generation coercion remains. SH-06 remains PARTIAL pending producer coverage, remaining workspace/diagnostic consumers, document-switch and stale async-result acceptance. **2026-12-19 Studies/Protection consumer correction:** `ui/projection/study_projection.py` now rejects Study lifecycle events unless project ID and activation generation are explicit, well-typed and exactly match the live activation; result-scope checks reject boolean/coercible generations; model/network/topology/protection/SLD mutation events are also activation-fenced before invalidating Study results. `ui/protection/protection_workspace.py` now applies the same strict identity/generation contract at the final UI mutation boundary for direct and queued event delivery; its captured activation generation is no longer coercively converted. Only `ProjectClosed` is allowed through the projectless boundary. Source fetch-back required; no tests/runtime/GUI checks. Remaining SH-06 work: producer coverage outside audited paths, SLD and diagnostics consumer audit, async completion fencing, and document-switch acceptance.
- [ ] SH-07 Complete shared selection/navigation contracts; reject ambiguous or foreign-project identities.
- [ ] SH-08 Complete persistent Diagnostics/Messages access, severity, source attribution and navigation.
- [ ] SH-09 Complete explicit SAVE / DISCARD / CANCEL behavior for dirty project/workspace transitions, failed saves and cancelled transitions.
- [ ] SH-10 Complete keyboard navigation, focus order, accessible names, shortcuts and non-mouse operation.
- [ ] SH-11 Complete visual hierarchy, spacing, typography, status indicators and consistent panel/tool behavior against accepted reference pack without copying third-party branding.
- [ ] SH-12 Ensure workspace activation/deactivation, project replacement and disposal do not leak timers, subscriptions, stale selection or project-scoped services.

## Tranche 2 — Four-region workbench and panel ergonomics
- [ ] WB-01 Complete four persistent regions: Tool Shelf, Project/Equipment Explorer, dominant engineering Canvas, Engineering Inspector.
- [ ] WB-02 Ensure every region hosts its actual functional widget, not a placeholder/decorative frame.
- [ ] WB-03 Complete independent horizontal resizing of Tool Shelf, Explorer, Canvas and Inspector.
- [ ] WB-04 Complete Inspector/Overlay vertical splitter behavior and contextual placement.
- [ ] WB-05 Complete contextual Tool Settings placement and adjustable height.
- [ ] WB-06 Persist user-adjusted panel dimensions and collapsed/expanded states across workspace activation and project reopen.
- [ ] WB-07 Restore remembered dimensions safely when screen size, child minimums or panel composition changes; explicit workspace sizes take precedence without disturbing unrelated splitters.
- [ ] WB-08 Complete maximize/restore behavior and preserve prior splitter dimensions.
- [ ] WB-09 Ensure selection changes do not reset manually adjusted panel dimensions.
- [ ] WB-10 Complete empty, loading, error, no-selection and narrow-window states for every region.
- [ ] WB-11 Ensure diagnostics and overlays do not obscure or unexpectedly resize the engineering canvas.
- [ ] WB-12 Complete shared panel state/disposal lifecycle without stale subscriptions or duplicate selection authorities.

## Tranche 3 — SLD engineer journeys

### Equipment placement, topology and routing
- [ ] SLD-01 Complete palette search, category browsing, symbol preview, placement preview, cancellation and committed placement.
- [ ] SLD-02 Ensure placement creates Core equipment and a separate SLD symbol with stable distinct identities.
- [ ] SLD-03 Complete automatic Bus numbering (BUS-001 etc.), editable identity and collision handling.
- [ ] SLD-04 Complete terminal-aware snapping independent of zoom/display scale.
- [ ] SLD-05 Complete orthogonal/manual routing, route bends, endpoint anchors, route ownership and line/cable/wire/draft-wire distinctions.
- [ ] SLD-06 Complete Bus-Bus and Bus-Breaker-Bus creation, open/closed breaker topology, endpoint incidence and rendered route.
- [ ] SLD-07 Complete Line/Cable conversion/replacement, branch lead geometry, deletion dependencies and undo/reopen behavior.
- [ ] SLD-08 Complete reconnect from either endpoint: select wire, choose source/target end, snap replacement endpoint, preview, commit/cancel and preserve unaffected route geometry.
- [ ] SLD-09 Complete reconnect across supported endpoint permutations; fail closed on ambiguous/stale/foreign endpoints.
- [ ] SLD-10 Complete atomic deletion of connected equipment with explicit dependency handling; preserve engineer-owned route geometry and handle orphans clearly.
- [ ] SLD-11 Complete undo/redo for placement, connection, reconnect, insertion, deletion, route edits and grouped operations.
- [ ] SLD-12 Complete save → close → reopen for equipment, topology, SLD symbols, terminal identities, transforms, route geometry, ownership and dirty state.

### Instrumentation and conductor topology
- [ ] SLD-13 Complete CT primary series insertion at first, middle and last feeder segments, including preview, commit, topology and route continuity.
- [ ] SLD-14 Implement explicit intermediate conductor/series-node identity and terminal incidence required for stacked CT/PT/CVT insertion; current guard remains until implemented.
- [ ] SLD-15 Complete multiple instruments on one feeder, including deterministic lineage, adjacency and insertion order.
- [ ] SLD-16 Complete PT/CVT phase-neutral-earth attachment and explicit primary/secondary conductor arrangements; do not infer grounding, neutral or impedance.
- [ ] SLD-17 Complete PT/CVT shunt primary electrical projection and secondary instrumentation circuits.
- [ ] SLD-18 Complete explicit grounding/bonding variants and earth/neutral return topology with declared terminals and impedances.
- [ ] SLD-19 Complete phase-domain conductor graph projection for Simple Wire/Junction/terminal components; current Bus-level snapshot is insufficient to claim conductor-level continuity.
- [ ] SLD-20 Complete CT/PT/CVT solver/sequence equivalents only from explicit commissioned parameters; retain fail-closed guards until supported.
- [ ] SLD-21 Complete deletion dependencies, history/undo/redo and save/reopen for all instrument arrangements.
- [ ] SLD-22 Complete multiple phases, reverse endpoint permutations and multi-device feeder combinations.
- [ ] SLD-23 Complete instrument property/commissioning Inspector authoring and diagnostics navigation.

### SLD interaction and acceptance
- [ ] SLD-24 Complete synchronized Explorer ↔ Canvas ↔ Inspector selection, terminal identity and connectivity inspection.
- [ ] SLD-25 Complete contextual Tool Settings, overlay, properties editing through Application commands and validation messages.
- [ ] SLD-26 Complete diagnostic-to-equipment/terminal/route navigation with project-scoped identity resolution.
- [ ] SLD-27 Complete zoom, pan, fit, rotation, keyboard shortcuts and selection behavior without duplicate/conflicting commands.
- [ ] SLD-28 Complete all SLD engineer journeys in live UI when verification is later authorized; source tests alone do not close the task.

## Tranche 4 — Control workspace

### Workspace and component authoring
- [ ] CTL-01 Complete Control activation through shared shell and canonical Tool Shelf/action routing. **IMPLEMENTED — UNACCEPTED (source-reviewed):** canonical Control workspace, editor-scoped ToolShelf activation and active-tool projection route through the shared WorkspaceController. Runtime/GUI acceptance pending.
- [ ] CTL-02 Complete Control Explorer hierarchy and project-scoped program/routine/component navigation. **IMPLEMENTED — UNACCEPTED (SOURCE):** read-only Project → Ladder Program → Rungs → Components projection and selection bridge are mounted by direct `ControlSurfaceHost` → `ControlEditor(explorer=...)` construction; composition fails closed if Explorer/Inspector/Status are missing. Current read model has no routine collection. Project-switch identity, interactive selection synchronization and GUI visibility acceptance remain open.
- [ ] CTL-03 Ladder authoring/insertion/reorder/navigation from Madhuri PR #1898 is integrated; middle-button pan now forwards to NavigationController. **IN PROGRESS — SOURCE-REVIEWED, UNACCEPTED:** insertion, reorder preview/commit, zoom/fit and pan wiring are present. Full ladder layout, removal/selection, lifecycle and GUI engineer-journey acceptance remain open.
- [ ] CTL-04 Complete palette-to-canvas journeys for NO/NC contacts, coils, set/reset, TON/TOF/TP timers, latches, logic gates, interlocks and undervoltage comparator. **IN PROGRESS —** canonical capability-driven palette and Application placement path cover the requested component families; timer/latch variant identity is preserved in committed canvas projection and transient previews. Source regression coverage is authored but unexecuted; engineer-journey acceptance remains open.
- [ ] CTL-05 Complete configuration Inspector editors and validation for every capability descriptor. **IN PROGRESS —** capability-contract-driven editors now cover timer mode/preset, latch priority, LogicInterlock condition count and undervoltage pickup/unit; contact identity is read-only and components without configurable fields are explicitly identified. Source regressions cover every capability descriptor and rejected invalid edits; tests and engineer acceptance remain pending.
- [ ] CTL-06 Complete component connection/disconnection with typed port validation and clear diagnostics. **IMPLEMENTED — UNACCEPTED (SOURCE):** logical connections/dependencies and action bindings persist component incarnation UUIDs; Core rejects stale endpoints; Application read models/commands carry expected identities; canvas selection, removal and move gestures are incarnation-fenced; whole-project clone/fork is wired through persistence, lifecycle and Application; Control Inspector configuration, action-binding, interlock and signal-mapping add/update/removal validate the selected incarnation. Full component-family matrix, UI duplicate/fork workflow, project-domain provenance audit, save/reopen, undo/redo and interactive acceptance remain open.
- [ ] CTL-07 Complete action binding create/edit/remove with correct distinction between Control ID, component ID and input/output identity.
- [ ] CTL-08 Complete SnapIntent normalization, Control tool activation ownership, zoom-step caller contract, UI-boundary ExecutionError handling and icon registration. **IMPLEMENTED — UNACCEPTED (SOURCE):** structured ApplicationError feedback, enum/value/member-name SnapIntent normalization and fail-closed invalid-intent handling, canonical ToolShelf → UIActionRouter → ControlWorkspace activation ownership, NavigationController step contract with Control's one-step default, and generic icon resolution by explicit icon ID (including SR/RS latch glyphs). Parameterized icon regression source added; no execution or GUI acceptance is claimed.
- [ ] CTL-09 Complete signal mapping authoring from engineering source to exact Control destination, including signal type, phase/basis, unit, quality and timestamp-domain validation. **IMPLEMENTED — UNACCEPTED (SOURCE):** Application-owned ControlSignalMapping resolves canonical MeasurementChannel identity and enforces type/phase/unit, quality/availability, freshness, timestamp-domain, sequence and engineering-value contracts. Added focused resolver regressions; no execution or end-to-end engineer-journey acceptance is claimed.

### Control execution, feedback and interlocks
- [ ] CTL-10 Complete project activation/bootstrap/deactivation lifecycle for Control programs, mappings, scheduler and feedback services.
- [ ] CTL-11 Complete Start/Pause/Resume/Stop/Execute Cycle operator behavior, including responsive stop/cancellation semantics for long synchronous cycles. **Status: IMPLEMENTED—UNACCEPTED — both periodic and manual cycles execute on the Application-owned worker; Pause/Stop requests return without waiting for the active cycle; LogicEngine cancellation checkpoints roll back partial evaluation and prevent dispatch before commit; queued UI event delivery is enforced for projection, status and Protection subscribers. Runtime/GUI acceptance remains pending; an individual component call is cooperatively cancellable only at its boundary.**
- [ ] CTL-12 Complete scheduler lifecycle on project switch, program mutation, reset, workspace disposal and failures; retain Application ownership of cadence/time. **Status: IMPLEMENTED—UNACCEPTED — project transitions fence scheduled/manual work before activation; Control mutations and runtime reset request cancellation; stale scope fails closed; disposal stops polling and cancels work; failure state prevents resubmission. Runtime/GUI lifecycle acceptance remains pending.**
- [ ] CTL-13 Complete manual/scheduled cycle arbitration, monotonic simulation time and deterministic failure reporting. **Status: IMPLEMENTED—UNACCEPTED — one outstanding manual/scheduled Future is explicitly collected before transitions; Start/Resume/manual submission reject conflicting outstanding work; Application execution lock and single worker serialize cycles; project-scoped non-decreasing simulation time and monotonic scheduler deadlines are retained; unexpected worker exceptions are rendered deterministically. Runtime race/timing/failure acceptance remains pending.**
- [ ] CTL-14 Complete authenticated post-dispatch physical readback using trusted time/domain and explicit Evaluate Readback; never accept retained pre-dispatch samples. **Status: IMPLEMENTED—UNACCEPTED — immutable cycle result carries trusted post-dispatch clock/domain; feedback requires exact executed decision and matching active project generation; authenticated snapshot enforces source/producer/domain/freshness; stale or pre-fence samples are rejected; explicit Evaluate Readback remains separate from dispatch. Hardware/producer/clock acceptance remains pending.**
- [ ] CTL-15 Complete interlock configuration, fail-closed evaluation, multi-input attribution, quality/freshness handling and no-dispatch guarantee. **Status: IMPLEMENTED—UNACCEPTED — non-empty unique inputs required; Inspector supports exact multi-port selection and action-binding attachment; mapping gaps are visible and ambiguous destinations rejected; invalid/missing/stale/future inputs block and are excluded from command dispatch. Runtime/commissioning no-dispatch acceptance remains pending.**
- [ ] CTL-16 Complete provenance from engineering source/channel through mapping/interlock/blocked decision/diagnostic. **Status: IMPLEMENTED—UNACCEPTED — source identity, quality, timestamp/domain/freshness are carried through mapping, interlock, blocked decision, immutable diagnostic and ControlWorkspace report/navigation; runtime engineer-journey acceptance remains pending.**
- [ ] CTL-17 Implement project-scoped diagnostic navigation resolver for Control ID, component ID, interlock ID, input name and source identity; handle unique, missing, partial and ambiguous targets explicitly. **Status: IMPLEMENTED—UNACCEPTED; static re-audit correction recorded 2026-12-18.** Source: `core/application/control_diagnostic_navigation.py`, `Application.resolve_control_diagnostic_navigation()`.
- [ ] CTL-18 Wire diagnostic navigation to validated Control Inspector/Canvas selection paths without global caches or cross-project lookup. **Status: IMPLEMENTED—UNACCEPTED; project/read-model/generation fences corrected 2026-12-18.** Source: `ui/control/control_workspace.py`; exact unique active-project targets only.
- [ ] CTL-19 Complete read-only execution report and operator navigation to responsible component, mapping and source. **Status: IMPLEMENTED—UNACCEPTED—read-only execution report and structured diagnostic list expose execution outcome, mapping/input/source provenance and exact responsible-component navigation; diagnostic navigation now focuses exactly one matching mapping row and source row in the Inspector, failing closed on missing/ambiguous matches; engineer-journey/runtime acceptance remains pending.**
- [ ] CTL-20 Complete Control persistence/save-reopen of program, component configuration, connections, mappings, interlocks and action bindings. **Status: IMPLEMENTED—UNACCEPTED; existing branch serialization/activation path reconciled 2026-12-18.** Save/reopen identity acceptance remains pending.
- [ ] CTL-21 Complete Control undo/redo for component create/configure/move/remove, wiring, mappings, interlocks and action bindings. **Status: IMPLEMENTED—UNACCEPTED — static re-audit confirms transaction inverses for all registered Control mutation handlers and project-scoped CommandManager undo/redo; history now requests non-blocking cycle cancellation before replay. Runtime state-equivalence/engineer acceptance remains pending.**
- [ ] CTL-22 Complete reset/restart semantics; ensure no stale runtime, scheduler, feedback or project context survives. **Status: IMPLEMENTED—UNACCEPTED — runtime generation advances on reset, mutation and project transition; cycle results carry generation; UI discards stale Futures; feedback rejects stale generations; reset fences execution, resets LogicEngine/clock/scheduler scope and publishes runtime reset state. Runtime reset/restart acceptance remains pending.**
- [ ] CTL-23 Complete Control journey: create → configure → connect → map → evaluate → interlock → dispatch → readback → save/reopen. **Status: IMPLEMENTED—UNACCEPTED — source paths reconciled across capability-generated palette, Application configuration/connection/mapping commands, interlock authoring/dispatch fence, worker execution, authenticated readback and project.json persistence/activation. End-to-end engineer journey/save-reopen acceptance remains pending.**

## Tranche 5 — Protection workspace
- [ ] PRO-01 Complete Protection activation, navigation, Explorer, Canvas/diagram and Inspector in shared shell. **Status: IMPLEMENTED—UNACCEPTED — registered in default workspace navigation; shared shell surfaces and contextual tools wired; Explorer/Canvas/Inspector/Diagnostics/Status use canonical Application and SelectionManager; queued events and disposal reconciled. GUI acceptance remains pending.**
- [ ] PRO-02 Complete protection device catalog, settings editors, commissioning and explicit CT/PT/CVT association. **Status: PARTIAL — CT current and PT/CVT voltage binding authoring, physical endpoint validation, project-scoped CT commissioning evidence record/command/persistence foundation, and catalog-driven creation/settings for supported functions are implemented. ANSI 50N/51N/64 residual-current source and multi-CT commissioning authoring remain; commissioning capture, calibration/approval policy and runtime acceptance remain pending.**
- [ ] PRO-03 Complete source instrument, terminal, polarity, phase and unit validation for each supported relay function. **Status: IMPLEMENTED—UNACCEPTED — function input contracts and Application validation enforce signal/phase/unit/quality; physical binding validates CT/PT/CVT identity, ratio, source endpoint and secondary terminal; CT topology and P1/P2 identity are persisted; commissioning validates explicit polarity and phase. Per-function field commissioning acceptance remains pending.**
- [ ] PRO-04 Complete protection zone/connectivity authoring with project-scoped references.
- [ ] PRO-05 Complete fault scenario authoring, fault type/phase/ground configuration and validation.
- [ ] PRO-06 Complete evaluation lifecycle, queue/cancellation/failure handling and stale dependency detection.
- [ ] PRO-07 Complete relay settings, trip logic, interlocks and Control command integration within ownership boundaries.
- [ ] PRO-08 Complete coordination/TCC grading, comparison, reports and evidence/provenance presentation.
- [ ] PRO-09 Complete currently PARTIAL ANSI functions (including ANSI 40 and ANSI 78) before presenting as activation-ready; keep unsupported functions disabled.
- [ ] PRO-10 Complete ANSI 64/64REF and ANSI 87 end-to-end settings, source, evaluation and archive/report integration where supported. **Source hardening added: ANSI 64 rejects mixed physical input_channel_ids when its explicit derived residual-current source is configured; authored regression remains unexecuted.**
- [ ] PRO-11 Complete Protection dependency freshness/completeness and archived evaluation status.
- [ ] PRO-12 Complete Protection persistence, undo/redo, project switching and save/reopen.
- [ ] PRO-13 Complete Protection GUI engineer journeys; do not infer unsupported electrical equivalents.

## Tranche 6 — Studies workspace and evidence lifecycle
- [ ] STD-01 Complete Studies activation, navigation, Explorer, case editor, results and Inspector in shared shell.
- [ ] STD-02 Complete Study Case authoring and canonical configuration fingerprint.
- [ ] STD-03 Complete resolved provider/backend/version/options provenance and reproducible execution manifest.
- [ ] STD-04 Complete input manifest validation and source/revision binding, including transient-input reproducibility.
- [ ] STD-05 Complete lifecycle event ordering, scheduler submission failure, queue/cancellation and stale-result handling.
- [ ] STD-06 Complete Power Flow case authoring, execution, validation and results presentation.
- [ ] STD-07 Complete Short-Circuit fault authoring for supported phase/fault-leg combinations and explicit refusal for unsupported instrument equivalents.
- [ ] STD-08 Complete Transient Stability case authoring, initialization, execution and result presentation.
- [ ] STD-09 Complete result currentness, dependency freshness and revision binding.
- [ ] STD-10 Complete archive save/open, integrity validation, provenance and repeatable result reconstruction.
- [ ] STD-11 Complete archive comparison with physical identity reconciliation; suppress deltas for missing, ambiguous or mismatched evidence.
- [ ] STD-12 Complete CSV/JSON/report exports with provenance and evidence disposition.
- [ ] STD-13 Complete winding, grounding-electrode and return-segment evidence comparison only when physical bases match.
- [ ] STD-14 Complete inventory of unsupported/partial pairwise electrical combinations; never infer numerical equivalence.
- [ ] STD-15 Complete Studies GUI workflow, project switching, persistence and results navigation.

## Tranche 7 — Libraries, Reports and commercial integration
- [ ] LIB-01 Complete equipment/model libraries and searchable catalog navigation.
- [ ] LIB-02 Complete library editors, validation, versioning and project-scoped model references.
- [ ] LIB-03 Complete line/cable electrical data editors and manufacturer/nameplate data lifecycle. **PARTIAL — SOURCE:** project-scoped Line/Cable engineering editor now routes updates through canonical Application commands and schema validation; manufacturer/nameplate/test provenance, versioning, optional-field clearing and lifecycle acceptance remain open.
- [ ] LIB-04 Complete transformer, generator, motor, instrument and protection model editors with explicit units and commissioning state. **PARTIAL — SOURCE:** approved CT A/A and PT/CVT V/V commissioning schema-v2, schema-v1 legacy preservation, Application channel qualification, Control fail-closed mapping and Protection Study evidence gating are integrated; remaining model-family breadth, persistence/migration round-trip, Reports presentation and interactive acceptance remain open.
- [ ] REP-01 Complete unified Reports workspace and report catalog.
- [ ] REP-02 Complete report generation for SLD, Control, Protection and Studies.
- [ ] REP-03 Complete comparison, diagnostics, provenance and revision/evidence traceability in reports.
- [ ] REP-04 Complete report export, archive linkage and reproducibility.
- [ ] INT-01 Complete cross-workspace links: SLD equipment ↔ instrument ↔ Control signal ↔ protection relay ↔ Study case/result.
- [ ] INT-02 Complete cross-workspace diagnostics navigation and shared selection where identities are valid.
- [ ] INT-03 Complete common dirty-state, save/reopen, revision, undo/redo and project lifecycle policies.
- [ ] INT-04 Complete consistent visual/interaction behavior across Project, SLD, Control, Protection, Studies, Libraries and Reports.

## Tranche 8 — Final acceptance and main integration (deferred until authorized)
- [ ] ACC-01 Review every task and trace it to engineer journey, issue or explicit non-goal.
- [ ] ACC-02 Obtain user-approved verification window before tests/imports/compile/CI/workflows/startup/runtime/GUI/numerical checks.
- [ ] ACC-03 Execute authorized verification plan and record exact code head, commands, results and failures without overstating coverage.
- [ ] ACC-04 Complete live visual review against agreed reference pack and four-region layout.
- [ ] ACC-05 Complete save/close/reopen and undo/redo acceptance across supported workspaces.
- [ ] ACC-06 Review architecture, API compatibility, package exports, imports, initialization and UI lifecycle after authorization.
- [ ] ACC-07 Reconcile relevant PR contributions; ensure no valuable work is lost or duplicated.
- [ ] ACC-08 Review diff hygiene, unintended docs/Markdown changes, generated files and Modification_Register.txt.
- [ ] ACC-09 Update all traceability statuses; source presence or authored regression alone never closes a task.
- [ ] ACC-10 Confirm required corrections are in authoritative main before closing their issues.
- [ ] ACC-11 Obtain explicit merge authorization; only then merge PR #1696 or reconciled successor to main.
- [ ] ACC-12 Freeze accepted baseline and publish final open-gap list; carry no unresolved task silently forward.

## Tranche execution protocol
1. Fetch current branch/main/PR and relevant task/source/register sections before each tranche.
2. Select a bounded set of related tasks; preserve all other open items unchanged.
3. Implement within existing architecture; do not replace working subsystems wholesale.
4. Fetch back every changed source file and register; reconcile contributor overlap.
5. Update statuses and evidence here and in the two existing engineering registers.
6. State exactly what changed, what remains and what was not verified.
7. Continue to the next tranche when requested. Never treat a source-only tranche as runtime acceptance.

**Completion rule:** Workbench completion requires every applicable task closed with evidence, unsupported capabilities explicitly documented, user acceptance of engineer journeys and the authorized integration/merge gate satisfied.

### 2026-12-18 — Control diagnostic navigation identity reconciliation (CTL-17 / CTL-18; CTL-19 prerequisite)

- Re-fetched PR #1696 and the active Control implementation branch before editing; reconciled the existing diagnostic-navigation contribution rather than duplicating its resolver or UI list.
- Corrected interlock resolution to require an active configured interlock and an action binding that references that exact interlock. Configured interlock required-input names are treated as input names, never as component IDs.
- Corrected action-binding fallback to use the canonical read-model `source_component_id`; mapping targets remain resolved through exact ControlSignalMapping destination/source identities.
- Added explicit `missing` outcomes alongside `resolved`, `partial`, `ambiguous` and `unavailable`; validates the Control read model's project identity and rejects stale/foreign component identities.
- Extended the UI path to accept structured component-only diagnostics, recheck the same project/read-model/activation generation immediately before SelectionManager selection, and report matched input/source identities to the operator.
- CTL-17/18/19 are IMPLEMENTED—UNACCEPTED. CTL-20 persistence, CTL-21 undo/redo, CTL-22 reset/restart and CTL-23 full journey remain open.
- Verification boundary: source inspection and GitHub fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. No merge or issue closure was performed.

### 2026-12-18 — Control project persistence reconciliation (CTL-20)

- The active PR branch already contains ControlConfiguration and ControlSignalMapping persistence; this tranche reconciled the source path rather than adding a duplicate serializer.
- ControlConfiguration round-trips program/rungs/components/configuration/connections/dependencies, action bindings, interlocks, dynamic associations and feedback bindings. ControlSignalMapping round-trips source/destination contracts and typed signal/phase/unit expectations.
- ProjectPersistenceService loads and saves both `control` and `control_signal_mapping`; Application bootstrap activates the loaded configuration/mapping and snapshots them for save with project/generation ownership checks.
- CTL-20 is IMPLEMENTED—UNACCEPTED. Save/reopen identity acceptance remains deferred. CTL-21 undo/redo, CTL-22 reset/restart and CTL-23 full journey remain open.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### 2026-12-18 — CTL-11 responsive cancellation architecture gap

- Static source reconciliation confirms `ControlWorkspace._poll_scheduler()` invokes `Application.poll_control_scheduler()` synchronously from the UI timer; the Application holds its execution lock through the full read/evaluate/interlock/dispatch cycle.
- `Application.stop_control_scheduler()` raises while `_control_scheduler_cycle_in_flight` is true. `LogicEngine.evaluate()` and `ControlEngine.evaluate()` have no cooperative cancellation callback.
- The ApplicationEventBus publishes synchronously and `ControlUpdateCoordinator.refresh()` directly calls canvas/UI refresh methods. Moving cycle execution to a worker without queued UI event delivery would violate the current Qt thread-affinity boundary.
- CTL-11 is PARTIAL and is the next implementation priority. The next batch must add cancellation-aware cycle execution and a safe worker/queued-projection boundary while preserving project locking and atomic evaluate-to-dispatch semantics. No speculative worker-thread rewrite was made in this batch.

### 2026-12-18 — CTL-21 Control history operator-boundary correction

- Reconciled the existing Application CommandManager history implementation and project/activation-scoped history ownership. Control edits already enter the canonical project-scoped transaction journal; no parallel Control-only history stack was introduced.
- Hardened ControlWorkspace Undo/Redo: stop and retire any active/paused/failed Control scheduler before history replay; clear the prior cycle report, diagnostic navigation targets and readback eligibility; invoke the canonical controller/Application project-history operation; report empty, rejected and successful transitions distinctly; refresh the current Control read model and undo/redo availability even after a failed transition.
- Selection remains reconciled by the existing Application-backed ControlUpdateCoordinator refresh; stale component identities are not retained as authoritative selection.
- CTL-21 remains PARTIAL: individual inverse/redo behavior for component creation/configuration/removal, connections, mappings, interlocks and action bindings still requires command-handler reconciliation and later acceptance. This source correction is not evidence that every mutation is reversible.
- Source commit: 0b6039f4f1b3187a5a905a833add9aafbae3d785 (ui/control/control_workspace.py).
- Verification: source inspection and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. No merge or issue closure was performed.

### 2026-12-18 — CTL-11 cooperative stop-request dispatch fence (PARTIAL)

- Added an Application-owned threading.Event cancellation request. Stop sets the event before acquiring the Application execution lock, allowing a stop request from another thread to become visible while a scheduled cycle owns the lock.
- ControlCycleService checks the cancellation request after logic evaluation and before ControlExecutionService dispatch. A cancelled cycle raises ControlCycleCancelled and issues no equipment commands; Application.poll_control_scheduler transitions the scheduler to stopped rather than failed.
- The cancellation request is cleared only when a new scheduler run starts. Application event/project mutation boundaries remain serialized under the existing execution lock.
- This is a dispatch fence, not full responsive cancellation: LogicEngine/ControlEngine evaluation remains non-cooperative, and ControlWorkspace still invokes poll synchronously from its UI timer. The UI thread cannot process its own Stop click while evaluation blocks it. A worker execution boundary and queued UI-thread event/projection delivery remain required before CTL-11 can be complete.
- Source commits: 12284c87f6af488b17f8857c136a2c4bd23023bc (ControlCycleService), 720d5b101fd5c563d3ea6e20bc927855da2d0449 (Application scheduler cancellation).
- Verification: static source inspection and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. No merge or issue closure was performed.


### 2026-12-18 — CTL-11 cooperative cancellation and worker scheduler (PARTIAL)

- LogicEngine accepts a thread-safe cancellation Event and checks it before evaluation, between each component evaluation, between propagation passes and immediately before committing the evaluation snapshot. Cancellation raises a distinct LogicEvaluationCancelled; the existing evaluation snapshot rollback restores component state, signal snapshots and last evaluation time before the exception escapes. A Stop arriving after that commit boundary lets the current cycle's command dispatch finish atomically; Stop then takes effect before the next cycle.
- ControlEngine propagates the cancellation request into LogicEngine. ControlCycleService translates cooperative cancellation into ControlCycleCancelled. Cancellation observed before the LogicEngine commit boundary rolls back partial evaluation and prevents equipment-command dispatch; after commit, the current cycle completes dispatch atomically.
- Application owns a dedicated single-worker Control scheduler executor and exposes poll_control_scheduler_async() plus advance_control_cycle_async() for manual stepping. A separate short-held Future lock protects submission/collection; the UI poll path reads atomic scheduler state/error fields and never waits for the execution lock held by the worker. The existing synchronous poll remains the worker's canonical execution entry; the Qt timer only submits work and collects completed Futures. Pause and Stop set thread-safe requests and return without waiting on the worker-held execution lock. Pause takes effect after the current cycle finishes atomically; Stop cancels before the LogicEngine commit boundary or lets a post-commit dispatch finish atomically. Application shutdown fences both scheduled and manual cycles before executor teardown.
- main.py already constructs UIUpdateBoundary with queued=True. The direct StatusPlugin ApplicationEvent subscriber and ProtectionWorkspace model/network event subscriber now detect publisher thread identity and queue worker-originated widget refreshes through Qt signals; their existing same-thread delivery remains synchronous. Other direct subscribers are limited to project lifecycle, SLD presentation, measurement-channel or instrumentation-wiring events, which are not emitted by the Control cycle dispatch path. No second event bus or worker-thread Qt dispatch was added.
- Status: IMPLEMENTED—UNACCEPTED. Both scheduled and manual Execute Cycle run on the Application-owned worker; Pause and Stop are non-blocking operator requests; cancellation is cooperative at component boundaries (a currently executing component cannot be pre-empted); a Stop racing after the evaluation commit boundary lets the current dispatch finish atomically. Live runtime/GUI acceptance remains deferred.
- Source commits: 63caf5d36ef75b445288dd8564dd64c48b01371c and e615576c80684a03708ec6d43dd5e44788faa143 (LogicEngine); b2b7b49fbfe6ade9e8b035387e7520dd5d38e9b8 and 30370e3f9989bad57d6e7ae10afd13c549b2f575 (ControlEngine); c7d5565155fd64fb66d94a91c108ee0df0ef97cd and 9ec4f841dcc90b38db89e8885148f7c7f7682f93 and 8dd761bc35e2d39461cb6cb8742f439fa9b96992 (ControlCycleService); b2b48ce3b483a65265d6ba7db91edd58cf95a41b, 86c9d977f1182571699c5388dbb0711b31196f66 and a7e501a6410489f4bd678a8e3eef980273ad6ebf (Application worker, non-blocking Future/state polling and shutdown); f74e10a047c0819dd9e8ee49b04ffc473424ef4a and b0a48ce061606dfe02bc78ad580acf27cc438747; c6891cd925a133d35bab10b6fe5b1e70662f1ff0; 711ba4b65b1b514ca7aa68f75d3b91b26ecfd768; 2bc07eddeacb284212582130ca3da09ec1b17311; c0589ffbe1a17d8c1ad418ccb46e439e9f890b96; c132c735b257f47361d827586a06aa15ab59aedc; f2440ebc09e81473f1c4ab184f7bffab9843af4a; 4e5272153a2870992401eb3ac3427e1caa4cf9ff; ad97e8744d5bc3ac4beac80d3b1c8baf8886f6e1; bcae2422f20ca20edea8d4c695317c71cf810aa7; dba329fe3e97550e9026ed189fd3fd50f2897e55; a906af86c67b73509162fba20952942a35cb214b; 14804509d5c4ce7ade3c5b507c16bbbbdd43b092; 8441191d75709eb43e373e388ac2245ca7a73577 (manual worker, non-blocking Pause/Stop, Future collection and operator-control state).
- Static source inspection and GitHub fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. No merge or issue closure was performed.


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


### SH-06 follow-up — queued Protection event and Control result activation fences (2026-12-19)

- ProtectionWorkspace now captures the active project ID and ProjectLifecycle activation generation when a worker-published non-Study Application event enters the Qt queue. Delivery is discarded if the live activation changed; optional event project/generation metadata must agree. A no-project queued event is accepted only for ProjectClosed, preventing delayed close notifications from clearing a newly opened project's Protection presentation or selection.
- ControlWorkspace now independently checks each completed ControlCycleResult project ID and activation generation against the live ProjectLifecycle before presentation, in addition to the existing control-runtime-generation check. Missing, malformed, stale or foreign activation identity fails closed and clears stale execution presentation.
- SH-06 remains PARTIAL. Remaining: audit event producers for project/generation metadata, audit other asynchronous workspace completion paths, and complete document/project transition and GUI acceptance. Source-only review/fetch-back; no tests/imports/compilation/CI/startup/runtime/GUI/numerical checks.


### SH-06 follow-up — Application async DraftNetwork commit completion fence (2026-12-19)

- `Application.complete_async_commit()` now revalidates the captured `CommitNetworkCommand` against the live ProjectLifecycle and active SLD document while holding the Application execution lock, immediately before publishing semantic events. It requires exact project ID, activation generation and document ID; missing, malformed, stale or switched-document identity fails closed. This closes the gap where a worker could finish its Core transaction, a project/document transition could occur, and the delayed UI completion could publish the old command's events using the new project's current scope metadata.
- The single-flight async commit guard is still released in `finally`, including stale completion rejection. The worker-side snapshot and pre-execution guards are preserved.
- SH-06 remains PARTIAL. Remaining: audit other asynchronous completion paths and event producers, then complete project/document transition and GUI acceptance. Source-only review/fetch-back; no tests/imports/compilation/CI/startup/runtime/GUI/numerical checks.


## Contribution reconciliation — 2026-12-19

### Selectively integrated into canonical PR #1696
- Madhuri PR #1895: Control CTL-19 exact mapping/source Inspector focus; Control completion, master and journey registers updated.
- Madhuri PR #1894: project-scoped CT commissioning evidence record, Application command/service, undo, activation rollback and strict project-package persistence; regression source added. This remains a foundation, not a complete commissioning workflow.
- Madhuri PR #1874: ANSI 64 derived-only residual-current source guard and regression source. Equivalent duplicate refreshes #1880 and #1882 were not integrated separately.
- The above contribution PRs were closed as superseded after their changes were ported to this canonical branch. Their stale branches were not merged wholesale.

### Already represented in the canonical #1696 source; no duplicate port required
- Control reset/feedback foundations from PRs #1770/#1769.
- Protection CT phase-to-channel isolation from fork PR #232.
- DraftNetwork revision/snapshot fencing from fork PR #257.
- Nullable SLD standard-reference persistence from fork PR #262.
- Headless SLD document history scope from fork PR #263.
- Optional transient telemetry channel handling from fork PR #264.
- Protection Study measurement-sample evidence and live/archive presentation from fork PR #278.
- These were checked against the current canonical source; the relevant contracts are already present.

### Deferred — retain open or reconcile later; do not merge wholesale
- PRs #1879/#1876: Protection runtime snapshot/producer-clock epoch work remains incomplete for durable project close/open continuity and activation/producer lifecycle acceptance.
- PRs #1881/#1885: duplicate ANSI 24/32 regression-only contributions; PR #1886: CT transient persistence regression-only contribution. Test execution is deferred under the current no-test instruction.
- Fork PR #231: broad 561-commit/56-path fork synchronization; divergent and unsafe to merge wholesale.
- Fork PR #232 and #257: broad 516/537-commit branches; the relevant phase-isolation and DraftNetwork revision contracts are already present, but their unrelated branch deltas are not imported.
- Fork PRs #265–#267: test-fixture-only transient/study corrections on a stacked fork baseline; defer until the verification window.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. PR #1696 remains Draft; no merge to main or issue closure is justified by this source-only reconciliation.


### 2026-12-19 — CTL-02 / CTL-08 reconciliation onto latest canonical workbench head

- Rebased the bounded Madhuri Control contribution onto canonical PR #1696 head `03d62d2836dc245a2dd16d259b11e675903d2d20`; preserved the latest canonical ControlWorkspace, LadderInteraction, shared shell and all intervening Subhendu work.
- Ported the read-only Control Explorer projection and selection bridge into the latest ControlWorkspace without editing Subhendu-owned `ControlSurfaceHost`. The existing host still needs to pass `control_workspace.editor_explorer` into the existing `ControlEditor(explorer=...)` slot.
- Reapplied CTL-08 structured `ApplicationError` feedback to the latest LadderInteraction source; authored regression coverage remains unexecuted.
- Added Explorer and interaction regression source files. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- Reconciled source commit: `ab3dab70ba95e829fc245927b9e82b9d8bea350f`. CTL-02 remains **IN PROGRESS** pending shared-host injection and acceptance; CTL-08 remains **PARTIAL**, with the structured-error subtask **IMPLEMENTED — UNACCEPTED**.


### 2026-12-19 — Protection producer clock epoch fencing (partial source implementation)

- Added canonical optional runtime `producer_clock_epoch` state to MeasurementChannel sample provenance; project-managed sample updates now require a non-empty epoch and include it in the guarded sample-state fields.
- Extended signed `MeasurementSampleAttestation` with a required canonical producer clock epoch. MeasurementChannelService now binds the epoch into authenticated sample publication, rejects an epoch change within the active project activation, includes it in atomic acquisition-frame identity/rollback, and exposes it in detached Control feedback snapshots.
- RelayInput exposes the epoch to Protection. Application Protection cycle capture snapshots and rechecks the epoch for coherent sample capture. ANSI 24 requires voltage/frequency inputs to share an epoch and fences timing episodes against epoch changes; ANSI 32 uses the same timing fence.
- Runtime epoch is deliberately not serialized as channel configuration: producer restart/recovery and trusted epoch re-authorization across project save/reopen remain open. PRs #1876/#1879 are not merged wholesale; only this bounded canonical source implementation is ported. Authenticated producer verifier must include the new attestation field in its signed-envelope verification contract.
- Commits: 553cf61a6252e2a73ede9d3a8b93a1bcd6dee4bd, ea360601cc114d4e97ae73fc8af860315ef15da0, 12472e9b8b665418afba8c037eb9a0d71108eef5, d04c6cf90b3b4d378d8cdd1d554561391a224f9c, ef39caf37052673c954db0948b8a661a3799efb2, 74837106ba58a6398811ededbf0f4e164f2ab256.
- Status: IMPLEMENTED — UNACCEPTED for producer epoch propagation and in-episode fencing; PARTIAL for complete producer lifecycle/persistence. Source-only review/fetch-back; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

- Follow-up within the same tranche: MeasurementChannel.reset() now clears both timestamp-domain and producer-clock-epoch sample provenance; the attestation field is structurally required (no default), and Control feedback snapshot creation refuses samples lacking an authenticated epoch. Commits: 94805bd0dbab4da97bbbba9a8fc6acbae680efef, 7578ae6c50dc93c1724aeb3511919cf5079708d2.
- Final provenance projection within this tranche: RelayInput serialized provenance now includes timestamp domain and producer clock epoch, and ANSI 24/32 decision metadata exposes the accepted epoch. Commits: 90206e6b8685f5ef3a25a9a70f8b550eda763c58, b83cd7666970bf3e794d733c3756c512a556bae7.


### 2026-12-19 — ANSI 24/32 Protection runtime snapshot persistence and restore gate (partial)

- Added `core/application/protection_runtime_state.py`: typed schema-v2 snapshot and identity contracts, explicit capture of ANSI 24/32 accepted sample/timer/latch fields only, producer-clock-epoch validation, physical relay identity validation, and a non-mutating restore preflight. Generic `RelayBase.runtime` mappings are never serialized.
- Extended `LoadedProject` and canonical `.gridforge/project.json` persistence with a validated `protection_runtime_state` array. Unknown package fields remain rejected; snapshot records must belong to the project being loaded/saved.
- Extended `ProjectLifecycleService` with a runtime-snapshot provider. Save captures a detached snapshot and re-captures it after persistence; if the runtime timing state changed during I/O, the lifecycle refuses to treat that write as the current saved baseline.
- Bootstrap now captures only configured ANSI 24/32 runtime elements whose physical relay, element, function, generator and configuration revision identities match the active composed runtime. On project activation the loaded snapshots are retained as pending rather than restored against empty/unverified channels. Project close clears pending state; lifecycle rollback restores the prior pending state/status.
- Added `application.restore_pending_protection_runtime_state()`: it requires the active project/runtime/configuration to match, checks current authenticated input clock domains and producer epochs against every saved snapshot, preflights all snapshots before mutation, then restores the explicitly supported timer/latch state. A producer restart with a different epoch is rejected; restoration remains pending until acquisition re-authenticates the saved producer incarnation.
- Commits: 3c3437f2cedd0102a0fa982a7af5b1c8d3318d24, c5f02912dfd98a5243bd4a854e052feeb5b968d2, 805b180a927de3a50a9013552ab65f426d62867f, 2a57b132c5b4cd8c60bd3a20f4aeb00e7c77affb, 79cea914a66b49452af4b286d6161b806ad0d4f3, ca01d7ae3f1bcdbed38332ff3ea700a6c7795d8b, ad0b61a983ac733a9ada3cfbd11becf91c09580a, 16ef90336fd8614a09b61a59add6fc44312e81c6.
- Status: IMPLEMENTED — UNACCEPTED for typed persistence and explicit restore gate. PARTIAL for automatic post-acquisition restore triggering, lifecycle/operator UX and policy for retaining or discarding snapshots after a producer incarnation mismatch. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks executed.
- Follow-up hardening: project load/save now cross-checks every runtime snapshot's configuration revision, function code, physical relay ID and generator ID against the persisted Protection configuration. Restore preflight additionally requires the next consecutive sample from each input to be available/usable and within the configured sample-gap/skew envelope; all snapshots are preflighted before any relay runtime is mutated. Commits: bb85ff2848269505da6af9f01084dad165a6b174, ac47eee01fbadc7a856977821358abad0d1944a7, 8ffe90c15e4a5d74f8ec82552248bbbbaed832d0.


### 2026-12-19 — Authenticated acquisition-triggered Protection runtime restore gate

- Corrected the Application measurement callback signature to accept the four-argument contract already emitted by `MeasurementChannelService.publish_sample()` and `publish_samples()`, including the authenticated acquisition frame ID. This closes a pre-existing callback arity mismatch that otherwise prevented sample notifications from reaching Application.
- Connected the Application callback to `restore_pending_protection_runtime_state()`. For a saved runtime snapshot, Protection evaluation remains blocked while restore is pending; after a successful restore the normal Protection cycle may proceed. The callback is invoked after `publish_samples()` has committed the complete frame, so ANSI 24 voltage/frequency inputs can be checked together; individual sample publication remains fail-closed until all required inputs have advanced.
- Added a distinct `ProtectionRuntimeRestorePending` condition for expected acquisition wait states (missing authenticated clock/epoch, incomplete first sample set, or sample continuity not yet reached). Incompatible snapshot/configuration/producer identity errors mark the pending restore as `REJECTED_INCOMPATIBLE_SNAPSHOT`; subsequent samples cannot silently bypass the rejected restore and run Protection with an empty timer state.
- The restore gate requires every configured input's next consecutive sequence, authenticated producer epoch, common timestamp domain, usable/available quality and configured gap/skew envelope. All snapshots are preflighted before any relay runtime state is mutated. Producer-incarnation mismatch is rejected, not automatically adopted.
- Commits: 4d9e8c8eaefe8b641be7054923c966d588659eb7, e592b7eddf64941fe12041d3f10ca8311f45390c, 2124aca1dcdf9147460334f2da4c34897cd76c6e, c4f5b4ade36329a21e1f4044b2c15cbf99ad8443.
- Status: IMPLEMENTED — UNACCEPTED for callback integration and fail-closed restore gating. Remaining: explicit operator/commissioning path to authorize a new producer incarnation, diagnostics/UI for pending/rejected restore status, and later runtime acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks executed.


### 2026-12-19 — Explicit producer clock-epoch recommissioning authorization

- Added `ProducerClockEpochTransitionAuthorization` as an immutable, project/activation/producer/channel-scoped authorization. Its canonical signed payload includes the authorizing operator identity, previous and new producer epochs, previous sample sequence, explicitly authorized first sequence, and minimum accepted timestamp; `signed_payload_digest` provides deterministic SHA-256 canonicalization.
- `MeasurementChannelService` accepts a separately configured `producer_epoch_transition_verifier`. No producer epoch change is accepted merely because a new sample is correctly signed. The verifier must authenticate the authorization digest and the operator's authority. The normal source verifier must independently authenticate the new epoch in each incoming sample attestation.
- The Application exposes `authorize_measurement_producer_epoch_transition()`, validates active project/activation identity, stages one single-use authorization, and publishes a `MeasurementChannelChanged` audit event containing the authorization identity and digest.
- The first new-epoch sample must match the exact authorized first sequence and minimum timestamp, while remaining strictly newer than the prior sample timestamp. The previous sequence is bound at authorization time. The one-shot authorization is consumed only after the channel update succeeds. An old-epoch sample after staging invalidates the authorization; project activation clears all staged authorizations.
- Acquisition-frame identity is now channel-epoch aware: project, activation, timestamp, clock domain and frame ID remain frame-wide, while producer clock epochs are independently authenticated per channel. Atomic frame rollback restores staged one-shot authorizations if any channel publication fails.
- `recover_application()` now accepts and forwards the separate epoch-transition verifier. The authorization contract is exported from `core.application.services`.
- Commits: d8e126cd22623b87efe8495caeb9b440450f937f, 68e8976b9fc41e1d49d0de568a75e18aba9720ad, eaa259cdd4ae552d93c2f4e15045053f24699cd1, 471f21a6ab6de27b0b94268af5335b451ef82c41, 8f9b3c08f1b82b790c58609136dfe27424dd90ad, af84c8a3dc819f7f0c5a39bbbd752a24c9e84462, 275984a4557f4ea839f58ff9cf5503d625dae7cf, 65eebb83c38bb36a3de4133aa7c4881f846e923b, fd6b01477be32c0e9a9ca6286fe597b715f86611, 9a795c648e83a9f666aafedb81623662874d9532.
- Status: IMPLEMENTED — UNACCEPTED for explicit signed authorization and first-sample baseline. PARTIAL for production operator identity/key management, commissioning UI/workflow, durable audit export, and explicit disposition of a saved Protection timer snapshot when its producer incarnation has changed. In that mismatch case, Protection remains fail-closed; no automatic timer reset or snapshot discard is performed. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks executed.


### 2026-12-19 — Explicit operator disposition of incompatible Protection timer snapshots

- Added immutable `ProtectionRuntimeDispositionAuthorization` with canonical signed payload and SHA-256 digest. It binds authorization ID, operator identity, reason, project ID, activation generation, exact Protection configuration revision, and the digest of the complete ordered pending snapshot set. The signed action is fixed to `discard_incompatible_timer_state_and_reinitialize`.
- Added an independent composition-time `protection_runtime_disposition_verifier`; it is not the producer sample verifier or producer epoch-transition verifier. The Application rejects disposition if no trusted verifier is configured or its exact authorization is not authenticated. Recovery composition forwards the verifier.
- Added `Application.disposition_incompatible_protection_runtime_state()` and a composition-owned disposition handler. Disposition is permitted only after pending restore has been latched as `REJECTED_INCOMPATIBLE_SNAPSHOT`, only when the active project/configuration/runtime identity matches, and only when the exact pending snapshot digest and revision match the signed authorization.
- Before mutation, the handler validates every pending ANSI 24/32 snapshot against the active project, configuration, physical relay, function and live input channels. Every current input must have an authenticated producer epoch and the saved timestamp domain. At least one producer epoch must differ from the saved snapshot; this cannot be used as a generic reset path.
- The handler removes only the explicit saved sample baseline and pickup-timer keys for the affected functions. It does not clear or reset an operated relay latch; if any snapshot records an operated latch, disposition is refused and a separate relay-reset workflow is required. Timer baseline mutation is transactional with rollback if a removal fails.
- On success, pending snapshots are cleared, status becomes `DISCARDED_REINITIALIZED`, and a `ProtectionChanged` audit event records operator, reason, authorization ID/digest, snapshot-set digest, project/revision/generation, affected elements, and latch-preservation status. Subsequent fresh authenticated samples establish new timer baselines; producer recommissioning itself never discards timers.
- Exported the authorization contract and snapshot digest helper through `core.application`.
- Commits: 227ac755c5ea5df35187208c18e68563f202aee2, 0ee4e2f33619f4279573d1ba421670d33e50cb46, ca4279acf2f3f44ba3982c2a4fa02c036bce4f1e, 1878262b373e2e6a37ddf7ca784126595cb244f6, 63c13e25ee5c72c28fc8845ef6750f097d3fe4d4, f12184df766c4cb49aa5552d6e54c3bc3ac56540.
- Status: IMPLEMENTED — UNACCEPTED for explicit signed snapshot disposition, project/revision/snapshot-set binding, fail-closed gating, latch preservation and rollback. Remaining: operator identity/key-management integration, UI workflow/diagnostics and audit export integration. Runtime acceptance remains deferred. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks executed.


### 2026-12-19 — Protection timer restore operator visibility (PARTIAL)

- Added `Application.read_protection_runtime_restore_status()` as a detached, project- and activation-scoped read model. It exposes only restore state, pending count and affected Protection element identities; it does not expose signatures, authorization payloads, or mutable runtime objects.
- Extended the Protection Diagnostics panel to distinguish no saved state, authenticated-acquisition pending, restored, incompatible/rejected, and explicitly discarded/reinitialized states. The panel explains the current evaluation gate and identifies affected elements.
- This is read-only operator visibility. No recommission/disposition action is enabled because a trusted operator signer/authorization provider and commissioning identity/key integration are not yet composed into the UI. The existing Application authorization APIs remain the only mutation boundary.
- Source-only review/fetch-back; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. Runtime/GUI acceptance remains pending.


### 2026-12-19 — Trusted Protection operator authorization provider contract (PARTIAL)

- Added `ProtectionOperatorAuthorizationProvider` protocol with separate methods for producer epoch recommissioning and incompatible timer-snapshot disposition. The provider is an external identity/key-management boundary; UI text and caller-supplied signatures are explicitly not trusted.
- `create_application()` accepts an optional provider and validates that both typed authorization methods are present. `recover_application()` forwards the provider into replacement composition. No provider is fabricated or enabled by default.
- Added `Application.request_protection_operator_authorization()` to bind requests to the exact active project and activation generation, pass an immutable request view to the provider, and require the corresponding typed signed authorization with matching project/generation. Existing mutation still goes through the dedicated Application authorization APIs and independent service verifiers.
- Corrected the Protection diagnostics state-map punctuation defect introduced in the preceding source update.
- Status: provider contract and composition boundary IMPLEMENTED—UNACCEPTED; no concrete operator identity/key store, signing implementation, commissioning UI, audit export integration or configured provider exists yet. No actions are presented as usable until a trusted provider is configured.
- Source-only fetch-back; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run.


### 2026-12-19 — Trusted Protection authorization audit sink boundary (PARTIAL)

- Added `ProtectionOperatorAuthorizationAuditSink`, a deployment-owned protocol requiring an append operation for immutable authorization evidence. The contract explicitly does not claim durability or tamper resistance without a concrete backend.
- Application authorization requests now fail closed unless the audit sink is configured and valid. After the trusted provider returns a typed authorization bound to the active project and activation generation, Application appends an immutable audit projection containing action, authorization ID, operator, reason, project/generation, canonical signed-payload digest and payload. The signature itself is not copied into the audit projection.
- `create_application()` and `recover_application()` accept and compose the sink; the contract is exported from `core.application`.
- Remaining: implement and configure a production durable append-only sink with replay/conflicting-ID rejection and independently verifiable integrity; implement the external operator identity/key/signature provider; connect commissioning workflow and audit export. No local secret, signing key or trust root is introduced.
- Status: audit interface and fail-closed Application integration IMPLEMENTED—UNACCEPTED. No concrete durable sink or operator provider is configured, so authorization requests remain unavailable. Source-only review; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run.


### 2026-12-19 — SQLite Protection authorization audit store added (IMPLEMENTED—UNACCEPTED)

- Added `ProtectionOperatorAuthorizationAuditStore`, a deployment-path-configured SQLite sink implementing the audit protocol. It uses a transactionally serialized append, WAL plus FULL synchronous mode, a unique authorization ID, idempotent exact-repeat handling, conflicting-ID rejection, canonical signed-payload digest verification, and a SHA-256 previous-record hash chain.
- Database triggers reject UPDATE and DELETE. The store does not hold signing keys, authenticate operators, or replace the independently configured authorization verifiers. Hash chaining detects record alteration only when compared with a trusted checkpoint/replica; it does not protect against an attacker who can rewrite the database and recompute the chain.
- The store is not enabled by default. Deployment must configure a protected database path and independently managed backup/checkpoint policy. Authorization requests remain fail-closed when no sink and trusted provider are composed.
- Source-only review/fetch-back; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run.


### 2026-12-19 — Protection authorization audit integrity verification and checkpoint anchor

- Extended `ProtectionOperatorAuthorizationAuditStore` with a read-only full-chain integrity verifier. It checks contiguous sequence numbers, previous-hash linkage, canonical payload digests, row identity consistency and each recomputed record hash; it fails closed at the first malformed, missing, reordered or altered record.
- Added optional trusted-checkpoint verification. A checkpoint must bind an exact sequence and record hash already present in the chain; a checkpoint ahead of the database or inconsistent with the chain is rejected. The store also exposes an unsigned latest-chain checkpoint payload for a deployment-owned signer to seal and retain independently.
- Security boundary: the store does not authenticate checkpoint signatures, protect a local database against privileged rewrite, or provide an external immutable replica. Deployment must sign/checkpoint the returned anchor using separately managed keys and retain it outside the database. No signing key, trust root or false claim of tamper-proof storage was introduced.
- Status: source implementation **IMPLEMENTED — UNACCEPTED**. External checkpoint signing/verification, independent retention, audit export/restore workflow, production operator identity/key provider and deployment configuration remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


- Follow-up source correction: integrity verification and checkpoint reads now use an existing-database read-only SQLite connection with query-only mode. They no longer invoke the write-capable schema-initializing connection path. Missing/unavailable audit databases therefore fail rather than being silently created by a verification request.


### 2026-12-19 — External Protection audit checkpoint signing and retention boundary

- Added `core/application/protection_audit_checkpoint.py` with deployment-owned signer/verifier and independent checkpoint-repository protocols plus a fail-closed coordinator. The coordinator signs the exact checkpoint payload, requires immediate independent signature verification, and only then stores the signed envelope in the separate retention repository. Readback re-verifies the retained signature before returning the checkpoint.
- Added Application operations to seal and retrieve verified Protection audit checkpoints. They refuse when the trusted service is not composed.
- Extended `create_application()` and `recover_application()` to accept signer and independent repository adapters as a required pair, validate composition through `ProtectionAuditCheckpointService`, and preserve the adapters during recovery. No private key, signing algorithm, trust root, or local in-memory substitute is introduced.
- Exported the checkpoint contracts/service through `core.application`.
- Security boundary: deployment adapters remain responsible for operator/key identity, approved algorithms, key revocation/rotation, durable independent retention, access control, backup and audit-stream isolation. The generic contract does not claim these controls are supplied by GridForge.
- Status: integration boundary **IMPLEMENTED — UNACCEPTED**. No concrete signer, verifier or external repository is configured; checkpoint sealing/readback remain unavailable and authorization continues to fail closed without the existing trusted provider and audit sink. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-19 — Project-bound Protection audit checkpoint orchestration (IMPLEMENTED—UNACCEPTED)

- Bound every signed checkpoint payload to an explicit audit_stream_id; retained-checkpoint reads now reject a signed payload whose stream identity differs from the requested repository stream.
- The SQLite audit store now creates checkpoints only after confirming that every record belongs to the requested project identity. Integrity verification accepts the same project identity and rejects mixed-project rows or a checkpoint bound to another project. This intentionally requires a project-dedicated audit database; a shared multi-project SQLite file fails closed rather than being treated as isolated streams.
- Replaced caller-supplied checkpoint sealing with Application orchestration: it derives the stream identity from the active project, obtains the current chain anchor from the configured audit store, and sends it to the external signer/retention service. Added an active-project integrity operation that retrieves the independently retained signed checkpoint, verifies it through the trusted service, then checks the local SQLite chain against that exact project-bound anchor.
- Corrected the audit sink Protocol boundary so the read-only SQLite connection helper remains an implementation detail of the concrete store.
- Remaining: deployment must configure one protected audit database per project, trusted signer/verifier and independent repository; no production cryptographic adapter, external retention or operational acceptance is supplied here. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


- Source reconciliation follow-up: kept `_connect_readonly()` on the concrete SQLite store (not its Protocol), preserving the read-only verification/checkpoint path after tightening the interface boundary. Fetch-back confirms the helper is implemented by the store and absent from the Protocol. No execution or runtime checks performed.

### CTL-03 contribution checkpoint — 2026-12-19
- Madhuri PR #1898 carries the bounded Application insertion/move commands, transient reorder preview/commit, navigation zoom/fit lifecycle and projected dynamic rail extent.
- Source regressions are authored but deliberately unexecuted under the current source-only review boundary.
- PR remains Draft pending source review and engineer-journey acceptance; no tests or runtime checks are claimed.


### CTL-03 source review correction — 2026-12-19
- Integrated Madhuri PR #1898 into this canonical PR branch, then hardened the new `InsertLadderRung` command and service boundary: reject bool/float/string coercion for rung order, reject blank/non-string rung IDs and non-boolean enabled flags, and restore the original rung ordering if insertion reordering fails after the rung has been created.
- The contribution remains source-reviewed and unaccepted. Regression tests in the contribution are authored but not executed. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-04 selective contribution integration — 2026-12-19
- Reconciled Madhuri PR #1899 selectively against the latest #1696 head rather than merging its stale/diverged branch. The canonical capability registry and Application placement path were already present; the defect was loss of concrete TON/TOF/TP and SR/RS variant identity in presentation constructors.
- Updated `TimerItem` and `LatchItem` to retain the concrete `component_type`; `ControlCanvas.project()` and `create_semantic_preview()` now pass that exact variant for committed symbols and transient previews. This preserves canonical component identity without introducing a second registry or changing Core/Application semantics.
- Added the focused source regression module from #1899. Tests remain authored but unexecuted. CTL-04 remains in progress pending engineer-journey acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### CTL-05 contribution checkpoint — 2026-12-19
- Audited all 18 `CONTROL_COMPONENT_CAPABILITIES` descriptors against the Core configuration contract and existing Control Inspector. Previously only timer and undervoltage fields were exposed; generic latch and LogicInterlock configuration were not editable, and timer-specific variants risked submitting fields outside their descriptor contract.
- Control Inspector now builds its editor from each canonical capability's `configuration_contract()`: enum fields use constrained choices, numeric values must be finite, integer fields are parsed as integers, contact type identity is read-only, and components without mutable configuration are explicitly shown as fixed-function.
- Added explicit capability metadata for fixed contact identity, generic latch priority and LogicInterlock condition-count editing. Persistent changes continue through `UpdateControlComponent`; Application errors are displayed without replacing the last accepted projection.
- Added `tests/ui/test_control_inspector_configuration.py` covering all 18 creation descriptors plus timer mode/preset, latch priority, interlock condition-count and invalid-input rejection. The tests are authored but not executed.
- Reconciled the contribution against live PR #1696 head `353d40a01cba5ed53d2a9fac85b6a5f8971166e`. No CTL-05 implementation paths overlap the 34 intervening target commits; only the three shared registers were rebuilt from the latest target versions and the CTL-05 entries reapplied.
- CTL-05 remains in progress pending authorized regression execution, source review and engineer-journey acceptance. No imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- [ ] CTL-03 engineer-journey acceptance remains outstanding after PR #1898 merge; verify full ladder layout/removal/selection journeys and required source review before marking accepted.
- [ ] CTL-04 engineer-journey acceptance remains outstanding; verify all palette-to-canvas component journeys and exact variant identity before marking accepted.
- CTL-05 continuation: required-field flags from `configuration_contract()` are enforced and labeled; commissioning-required capability guidance is visible; regressions authored for missing required pickup and commissioning notice. Tests remain unexecuted.


### CTL-06 — Control component connection/disconnection and typed port validation (2026-12-19)

- Source audit confirmed Core LogicEngine owns canonical endpoint existence, typed compatibility, single-source input occupancy, cycle detection, and connection-derived dependency management. Core accepts Boolean only into Boolean and numeric int/float pairs; it performs no implicit Boolean/numeric conversion.
- Closed a UI preflight gap: unknown/unsupported port types no longer pass merely because both sides carry the same fallback label. Supported Boolean and numeric pairings remain aligned with Core; Core remains the final authority.
- Closed an Application undo defect for exact duplicate connect requests: because Core connection creation is idempotent, the Application service now treats an existing identical connection as a no-op and does not register an undo callback that could delete the pre-existing connection.
- Added source regressions for typed port matrix, unknown endpoints, exact duplicate connection undo safety, disconnect undo restoration, and preservation of independent explicit execution dependencies. Tests are authored, not run.
- Connection and disconnection continue through immutable Application commands; no direct UI/Core mutation or parallel port registry introduced.
- Added a final pre-command read of the current Application Control read model. A removed component, removed port, or changed signal-type contract rejects the stale gesture and clears its source and preview; the engineer must start a new gesture from the current projection.
- CTL-06 status: IMPLEMENTED — UNACCEPTED for this bounded source slice. Remaining acceptance includes the full component-family port matrix, component replacement identity policy, interactive connect/disconnect, undo/redo and project save/reopen journeys. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-06 follow-up — component replacement identity contract (2026-12-19)

- Source review confirms UpdateControlComponent is an in-place reconfiguration contract: the existing component_id remains the semantic identity; replacement is constructed before mutation; the previous state, rung position/order, connected signal endpoints and explicit dependencies are captured for restoration.
- A replacement is accepted only if the existing connected endpoints and signal types remain valid. A replacement that removes a connected port is rejected and the old component/topology is restored; connections are never silently retargeted or dropped.
- Added Application regression source for compatible NO-to-NC replacement preserving component identity and signal connection, undo restoring the original component object, and incompatible contact-to-undervoltage-comparator replacement rolling back without topology mutation or an undo entry. Tests are authored, not run.
- This establishes same-ID semantics for UpdateControlComponent. It does not establish a persistent incarnation token for remove-then-add reuse of an identical component ID; that cross-lifecycle stale-reference case remains open pending an explicit persisted identity/generation contract.
- CTL-06 remains IMPLEMENTED — UNACCEPTED. Full component-family port matrix, remove/re-add incarnation identity, interactive connection journeys, undo/redo and save/reopen acceptance remain open.


### Contribution reconciliation checkpoint — 2026-12-19

- Stale Control contribution PRs #1766, #1768, #1769, #1770 and #1700 were compared with the current canonical #1696 source. Their production deltas are represented by newer canonical implementations; none was merged wholesale.
- All five were closed with explicit superseded/reconciliation comments. #1700's legacy regression modules were not adopted pending review against current APIs; preserve as an outstanding regression-source review item rather than treating them as passed or accepted.
- This is source reconciliation only. Control engineer-journey acceptance, runtime/GUI verification and remaining CTL tranche work remain open. No tests, imports, compilation, CI, startup, runtime, GUI or numerical checks were run.


### CTL-07 — stale-safe Control action binding authoring (2026-12-19)
- `ControlInspector._create_action_binding()` now re-resolves the selected Control component/output and exact Core equipment target immediately before dispatch. It rejects removed components/outputs/equipment, unsupported equipment-action pairings and stale interlocks/missing required ports.
- Application command results are checked; structured Application errors and expected validation/runtime failures are surfaced in the Inspector. Successful commits refresh interlock and signal-mapping projections.
- This closes a stale-selection and missing UI action-compatibility preflight gap; it does not replace Core/Application validation or claim complete signal-mapping engineer acceptance. CTL-07 remains IMPLEMENTED — UNACCEPTED; regression authoring and authorized journey acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- CTL-06 remove-then-add component incarnation identity remains open. Madhuri PR #1904 is a contract-only proposal for a persisted `component_instance_id`; no production identity/schema migration has been integrated pending the project clone/fork identity decision.


### CTL-07 continuation — current-source mapping and stable removal identity (2026-12-19)
- Hardened signal mapping authoring to re-resolve current component/input/type, action-binding ownership and equipment target, Core signal existence, and MeasurementChannel existence plus signal-type/phase/unit contract before command construction.
- Mapping rows now retain immutable binding identity, not row index. Diagnostic focus and removal resolve the exact binding; removal rejects stale selections rather than deleting a different binding after list reorder or replacement.
- Mapping command application reports success/failure explicitly, refreshes projections only after accepted commit and surfaces structured Application/validation errors. CTL-07 remains implemented-unaccepted; regression authoring and engineer-journey acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL regression recovery — 2026-12-19
- Selectively reconciled Madhuri #1906 onto the latest #1696 head rather than merging its stale-base PR. Added Application Control history/persistence/rollback, ladder movement and project Undo/Redo toolbar regression source. No production code changed; tests remain authored/unexecuted. CTL-03/CTL-06 acceptance remains open.



### CTL-03 selection/removal journey follow-up — 2026-12-19
- Corrected the rung-selection branch in `LadderInteraction.select_at()` to clear the previous component selection through the canonical SelectionManager before projecting rung selection. This prevents a stale component Inspector focus after a rung-background selection.
- Hardened `ControlWorkspace._remove_rung()`: re-read the active Control model before dispatch, fail closed when the project is unavailable or the selected rung no longer exists, clear stale rung selection, and dispatch `RemoveLadderRung` only for a current rung identity.
- Added source regressions for component/connection/rung/empty-canvas selection transitions, component removal through `RemoveControlComponent`, valid rung removal dispatch, and stale rung removal without dispatch.
- CTL-03 remains IN PROGRESS / UNACCEPTED. Existing layout, insert/reorder and navigation source coverage is retained; full engineer-journey acceptance and authorized verification remain outstanding.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-06 component-family typed-port matrix — 2026-12-19
- Selectively reconciled Madhuri PR #1909 after its source branch became stale relative to the canonical head. Added `tests/ui/test_control_signal_component_family_matrix.py`, deriving source outputs and target inputs from `CONTROL_COMPONENT_CAPABILITIES` and actual Core component definitions, then comparing UI preflight with Core `LogicEngine.connect()` for each advertised pair.
- The matrix adds no UI-side port registry and no duplicate Core compatibility policy. It is regression source only; not executed or accepted. CTL-06 remains open for authorized verification, component incarnation identity, interactive connection/disconnection, undo/redo and save/reopen acceptance.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-06 — interactive connection/disconnection acceptance follow-up (2026-12-19)
- Source regressions now cover the two-click signal-connect gesture, final current-read-model signal-type revalidation, exact immutable connect/disconnect command identities, and stale canvas connection rejection.
- The component-family typed-port compatibility matrix is already present on the canonical #1696 branch. Existing Application source regressions cover exact disconnect undo/redo and save/reopen connection identity persistence.
- These are authored source contracts only. No test execution, Qt interaction, GUI acceptance or runtime verification is claimed. CTL-06 remains open pending authorized verification, component remove/re-add incarnation identity decision, and complete engineer-journey acceptance.

### CTL-07 continuation — stale-safe interlock removal preflight (2026-12-19)
- Control Inspector interlock removal now re-reads the active Application Control read model and resolves the exact selected interlock identity before dispatch. A stale/missing selection refreshes the list and rejects without issuing a command.
- The Inspector identifies action bindings that still reference the selected interlock and explains the required reconfiguration/removal instead of relying on a generic Application rejection. Application configuration validation remains authoritative and is still invoked for the actual removal.
- This closes a stale-selection and dependency-guidance gap only; it does not add cascading deletion or weaken the existing reference invariant. Source-only implementation; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### CTL-07 continuation — stale-safe action-binding removal (2026-12-19)
- Added an explicit Control Inspector action-binding removal operation using the immutable Application `RemoveControlActionBinding` command. The selected binding is re-resolved against the current Control read model and current selected component immediately before dispatch; stale or cross-component identities refresh the projection and fail closed.
- Removal is blocked while any project engineering signal mapping references the action decision identity. The Inspector reports the dependent mapping count and requires those mappings to be removed first, avoiding dangling mapping destinations; no cascading deletion is performed. Successful removal refreshes action, signal-mapping and interlock projections.
- Application command validation remains authoritative. Source-only implementation and register reconciliation; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-07 — stale-safe Action Binding and signal mapping follow-up (2026-12-19)
- Added focused Inspector source regressions for action-binding source component/output, equipment target, supported action, and interlock identity revalidation, plus exact command payload dispatch for a current selection.
- Added signal-mapping source regressions for changed Control input type, missing action-binding identity, and MeasurementChannel signal type/phase/unit drift; stale selections must fail closed without a mapping command.
- No validation rules were moved into UI; the existing Inspector continues to resolve authoritative Application read models before constructing immutable commands.
- Regression source only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. CTL-07 remains unaccepted.


### CTL-07 — mapping replacement and interlock dependency consistency (2026-12-19)
- Added an idempotent exact-mapping no-op and explicit successful replacement feedback for the canonical component/input destination.
- A mapping cannot be moved away from an input while that input remains required by the previous action binding's interlock. The Inspector resolves this dependency from the current Application Control read model and rejects without dispatch, preserving the previous mapping.
- Added regression source for exact duplicate mapping, successful replacement, and interlock-required input rejection. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. Acceptance remains pending.


### CTL-07 — stale prior mapping dependency rejection (2026-12-19)
- Mapping replacement rejects an orphaned previous action binding or missing previous interlock identity before dispatch. Existing mappings remain intact; interlock-required inputs remain protected until explicit reconfiguration.
- Added regression source for both stale dependency cases. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. Acceptance remains pending.

### CTL-08 contribution merge record — 2026-12-19
- Madhuri PR #1912 was merged into canonical PR #1696 at `0406b4a6c154895dcb89aee7e71e01cebcf09c2b`. The contribution closes the source-level generic icon-ID fallback and SR/RS latch glyph metadata gap and adds parameterized icon-resolution regression source.
- CTL-08 remains IMPLEMENTED — UNACCEPTED (SOURCE); no test execution or GUI acceptance is claimed. CTL-06 component remove/re-add incarnation identity remains separately blocked on the project clone/fork identity decision recorded above.


### CTL-06 — incarnation identity implementation tranche 1 (2026-12-19)
- Approved policy C: project clones preserve component incarnation UUIDs; independent forks regenerate all UUIDs through one atomic old-to-new map applied to every Control-owned reference. Semantic `component_id` remains unchanged.
- Implemented Core `LogicComponentRecord.component_instance_id`, UUID validation and active identity lookup; Ladder records preserve identity across restore/move; Application add commands allocate identity once, read models expose it, and removal can require an expected identity. Removal undo and in-place replacement rollback preserve the original UUID.
- Nested Control schema v2 now persists component and Ladder element UUIDs. Legacy v1 snapshots migrate deterministically with UUIDv5 scoped to project/program/component and next save emits v2. V2 Ladder-reference mismatches and duplicate component UUIDs fail closed.
- Added `tests/core/control/test_component_incarnation_identity.py` source for fresh remove/re-add identity, exact restore, v2 round-trip, deterministic v1 migration and mismatched Ladder reference rejection. Tests are authored only, not run.
- Remaining coordinated work: identity-bearing connection/dependency/action-binding references, UI selection/removal command propagation, complete fork remapping and project-copy lifecycle integration. CTL-06 remains IN PROGRESS / UNACCEPTED.


### CTL-06 — incarnation identity implementation tranche 2 (2026-12-19)
- Extended `LogicConnection` and `LogicDependency` with source/target component incarnation UUIDs. Core resolves UUIDs at creation, validates them against active records, and rejects stale endpoint operations. Connection-derived dependencies preserve the exact connection endpoint identities; dependency removal accepts expected UUIDs.
- Application Control connection read models expose both endpoint UUIDs. Connect/disconnect commands carry expected endpoint identities; disconnect undo restores the exact connection identity. LadderInteraction captures the source component UUID at the start of a two-click gesture, rejects a replaced source, and supplies endpoint UUIDs to connect/disconnect commands.
- `ControlActionBinding` persists its source component UUID. Application creation rejects stale source identity, read models expose it, and removal can require the expected source UUID. Runtime action binding normalizes legacy in-memory bindings to the current identity and rejects explicitly stale identities.
- Nested Control schema v2 serializes component UUIDs on connections, dependencies and action bindings; v2 load rejects missing reference UUIDs, and v1 migration derives references from the deterministic migrated component UUIDs. Configuration validation verifies every connection, dependency and action binding still points to the active component incarnation.
- Added regression source for stale connection/dependency endpoint reuse, action-binding stale source rejection, and v2 connection/dependency/action-binding persistence guards. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- Canvas selection now retains the captured connection UUID pair in its shared SelectionManager key and rejects stale disconnect selections against the current Application read model. ControlConfiguration.clone_for_project() and fork_for_project() now implement detached Control-aggregate cloning and atomic UUID remapping. Remaining: connect these operations to the whole-project package duplication workflow; additional undo/redo and full save/reopen acceptance. CTL-06 remains IN PROGRESS / UNACCEPTED.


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
- Boundary update: the Control aggregate clone/fork contract is now wired into ProjectPersistenceService, ProjectLifecycleService and Application.duplicate_project(). The copy is detached and does not activate or mutate the current project. Remaining acceptance is the UI duplicate/fork journey, a complete project-domain provenance audit, save/reopen, stale-safe Inspector callers, undo/redo and authorized verification. CTL-06 remains IMPLEMENTED — UNACCEPTED (SOURCE).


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


### CTL-06 — whole-project clone/fork package lifecycle integration (2026-12-19)
- Added `ProjectPersistenceService.duplicate_project(source_path, target_path, mode=...)` as a package-level, detached duplication boundary. It validates the source package before copying, creates a new project identity, rewrites explicit project-scoped `project_id` provenance throughout the canonical package, and refuses to overwrite an existing target or modify the source.
- Clone mode delegates to `ControlConfiguration.clone_for_project()` and preserves all component incarnation UUIDs. Fork mode delegates to `fork_for_project()` and regenerates component incarnation UUIDs through its single mapping across Ladder elements, logical connections, explicit dependencies and action-binding references.
- Added `ProjectLifecycleService.duplicate_project()` and composed it with `ProjectPersistenceService` in Application bootstrap; exposed `Application.duplicate_project()` without activating or mutating the source/current project.
- Added authored package regressions for clone identity preservation, fork identity remapping, project provenance, target collision and source immutability, plus an Application lifecycle composition regression. Tests were authored and fetched back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Full UI duplicate/fork journey, complete project-domain provenance audit, save/reopen acceptance and authorized verification remain outstanding.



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

### CTL-06 follow-up — engineer-facing project clone/fork workflow (2026-12-19)
- Added canonical Project Clone and Project Fork surface actions and routed both through the existing ProjectWorkspaceApplicationAdapter to Application.duplicate_project().
- The workspace adapter accepts only a saved, clean active project package; it rejects an unsaved project or dirty workspace rather than copying stale persisted data. Duplication remains detached: it does not activate the duplicate or publish a project-workspace transition.
- The composition root prompts for a destination package path, presents structured failure feedback, and confirms that the current project/workspace remains open. Both actions are disabled unless a saved clean project is active.
- Added adapter-level regression source for delegation, dirty-state rejection and missing saved-project rejection. Tests were authored/fetched back only; no test, import, compilation, CI/workflow, startup, runtime, GUI or numerical checks were run.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Full GUI journey, end-to-end project package provenance audit, save/reopen identity acceptance and authorized verification remain open.
### CTL-06 provenance audit correction — Protection runtime state (2026-12-19)
- Static source audit found that recursively rebinding `project_id` in a duplicated package is insufficient for `protection_runtime_state`: each timer snapshot also carries a configuration-content digest and acquisition/activation incarnation bound to the source project.
- Clone/fork now omits `protection_runtime_state` while retaining and rebinding the Protection engineering configuration. This forces runtime timer state to be reinitialized in the new project and leaves the source package unchanged.
- Added a persistence regression source that saves a valid ANSI 32 timer snapshot, duplicates the package, reloads the duplicate, and asserts the Protection configuration remains while runtime snapshots are absent and the source snapshot remains intact.
- Source-only review/fetch-back. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- Status: PARTIAL — one identified project-bound runtime-state domain corrected. Full inventory of all project-owned identity/provenance domains and save/reopen acceptance remain OPEN.

 
### CTL-06 follow-up — dynamic-model activation provenance (2026-12-19)
- Clone/fork now resets each persisted DynamicMachineModelAssociation.activation_generation to the new project's initial activation scope (1), while preserving authored machine-model parameters, machine/bus associations and rebinding project_id.
- The source activation generation is a lifecycle fencing token and must not be inherited as if it were valid in the duplicated project's lifecycle.
- Extended persistence regression source to exercise both clone and fork, retaining Protection engineering configuration, dropping source-bound Protection runtime timer snapshots, resetting dynamic-model activation generation, and confirming the source package remains unchanged.
- Static audit classified acquisition profiles, temperature instruments, instrumentation wiring, CT transient model definitions and Protection presentation as authored configuration/presentation data rather than live runtime samples/adapters; CT transient result samples and live acquisition adapters are not serialized in those records.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Full project-domain provenance inventory and authorized save/reopen/GUI/regression acceptance remain OPEN. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### CTL-06 / Studies persistence follow-up — Study Case revision provenance (2026-12-19)
- Clone/fork now resets persisted StudyCaseDefinition.source_revision counters to the new project's initial ProjectRevision while retaining Study Case UUID, typed engineering configuration and fingerprint. Source revision counters are freshness provenance in the source project's revision namespace and must not be transplanted into a new project identity.
- Corrected Study Case persistence to round-trip all seven ProjectRevision dimensions: model, topology, presentation, persisted, instrumentation, Protection equipment and Protection configuration.
- Added parameterized clone/fork regression source covering all seven revision counters, duplicate initial revision, retained Study Case identity/configuration fingerprint and unchanged source package. Not executed.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Study execution freshness and save/reopen acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### Studies persistence follow-up — authored Study Case revision and SLD scope (2026-12-19)
- Corrected the Study Case codec to persist and restore case_revision; legacy schema-1 records without the field default to revision 1. This is authored Study Case edit history and is distinct from source_revision freshness provenance.
- Extended clone/fork persistence regression to retain case_revision and Study Case fingerprint, reset source_revision to the duplicate project's initial revision, rebind SLD document project_id while preserving document_id/active_document_id, and confirm the source package remains unchanged.
- Reconciled Madhuri PR #1920 as a stale-base test/register-only contribution (5 ahead / 6 behind current PR head). Its SLD identity assertions were integrated into the canonical regression; its expectation to preserve source_revision was not adopted because duplicate project starts a new revision namespace. The PR remains open pending a refreshed base; no wholesale merge.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Full clone/fork save-reopen and Study freshness/GUI/regression acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### Shared application navigation — focused-surface routes (2026-12-19)
- Enabled the previously disabled Project, Libraries and Reports destinations without introducing duplicate workspace or editor authorities.
- Project opens the canonical Project Explorer tab; Libraries opens the existing Equipment Explorer surface; Reports activates the Study workspace and refreshes its published Study Result projection.
- MainWindow now separates the selected navigation destination from the canonical active editor workspace. Project/Libraries remain selected while hosted by SLD; Reports remains selected while hosted by Studies. Contextual toolbar scope continues to follow the real editor workspace.
- Navigation selection is committed only after the composition-owned activation callback returns; failed transitions retain the previous checked route.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Interactive navigation, dirty-project transitions, visual shell review and GUI acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

- Added authored regression source `tests/ui/test_main_window_navigation_aliases.py` covering Project/Reports aliases, preservation across status refresh, and Study/Reports shared editor identity. Not executed.

- Regression source also covers the Libraries alias and confirms it remains selected across canonical SLD project-state refreshes. Test remains unexecuted.


### Protection zone Application lifecycle — first implementation tranche (2026-12-19)
- Added transactional create/update/delete commands for project-owned Protection zones and registered them through the canonical ProtectionConfigurationHandlers/Application command registry.
- Application service validates active project ownership, resolves the protected object against the authoritative Core Network, checks exact Relay membership against active Core Relays, checks trip targets against active Core Breakers, and delegates Protection element/measurement-binding membership validation to ProtectionProjectConfiguration.
- Every mutation records a transaction inverse; duplicate/missing identities and invalid membership return structured Application errors. Added Application read access to immutable active-project zone records. Existing project configuration persistence already serializes the zone aggregate.
- Status: IMPLEMENTED — UNACCEPTED (SOURCE). Protection zone authoring UI, topology-revision freshness, zone coverage validation, trip-path/coordination integration, undo/redo and save/reopen acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

- Added authored service regression source `tests/application/test_protection_zone_lifecycle.py` for transactional create/update/delete inverse journals and fail-closed protected-object type, target-existence and Breaker-trip-target validation. Not executed.

- Follow-up integration: zone create/update/delete command IDs are included in Protection runtime recomposition and semantic ProtectionChanged event publication, so existing workspace projections receive the lifecycle event and runtime composition is not left on a prior zone snapshot. UI authoring and zone-aware execution/coverage semantics remain pending. No tests run.

- Added explicit generic-Core-Branch target coverage to the Protection zone regression source. Concrete line/cable TYPE identity and generic `branch` identity are reconciled through the Core Branch abstraction. Test not run.


### CTL-06 DraftNetwork clone/fork provenance correction (2026-12-19)
- Selectively reconciled Madhuri PR #1922's non-overlapping DraftNetwork duplication correction onto the current #1696 head; did not merge its stale-base branch wholesale.
- Clone/fork now resets DraftNetworkCollection and every document child activation_generation to 1, clears source-Core-derived validation_state, and preserves pending authored equipment/connections and draft identities.
- Expanded the existing clone/fork persistence regression to inspect raw package metadata, source byte immutability and the duplicated collection/child runtime fence. Test source authored only; not run.
- PR #1922 is superseded by the canonical integration; its other audit/register content was reviewed and reconciled without replacing newer canonical entries.


### Libraries, Reports and cross-workspace integration — reconciled to #1696 head 2bab2d1ef138fb4a69b7fc246204bd1f2c03a8d8 (2026-12-19)
- Added canonical Libraries WorkspaceDefinition/Area/Editor route and enabled application-chrome + Workspaces-menu navigation. Libraries is an independent Editor; Project remains the focused SLD Explorer surface.
- Equipment Library uses the one PresentationBootstrap EquipmentRegistry. Model Library exposes canonical EngineeringParameterDefinition/CreationDefinition schemas attached to equipment definitions. Project Equipment is an Application.read_network() projection. Shared type definitions remain read-only; creation uses ToolManager and project instance edits remain in PropertiesPanelWidget/Application commands.
- Project identity is fenced by (project_id, activation_generation, object_id). Selection hands the exact object ID to SelectionManager and navigates to SLD Properties. Equipment/model activation first switches to SLD and then activates the registered tool through ToolManager. Project lifecycle and relevant element/network events refresh inventory; event subscriptions are released on widget destruction.
- Added an independent Library Messages panel fed by existing ApplicationEventMessagesProjection and ValidationProjection through UIProjectionCoordinator. Action failures and targeted diagnostics are mirrored; SLD targets navigate back to SLD before selection. No second event bus or validation authority.
- Reports navigation reuses existing StudyEditor/ReportsWorkspaceView (live results, transient runs, archive/integrity, detailed results and comparisons), preserving StudyProjection/Application result identity; no duplicate report store.
- Added regression source for Library workspace registration, equipment/model schema listing, project identity selection and ToolManager activation. Not executed.
- Boundary: Model Library currently exposes canonical equipment creation/model-parameter schemas; it does not invent a plugin-owned numerical solver model catalogue. Plugin-specific model family discovery remains a separate open integration contract.
- Manual and engineering registers updated. Static fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. Full Libraries/Reports interactive acceptance and model-family catalogue breadth remain OPEN.

### Protection contribution reconciliation — PRs #1871/#1876/#1879 (2026-12-19)
- Compared all three stale Madhuri contributions against current #1696. #1879 shares merge base 6b678e7d10bf89270d49435beb1f79049694b1fe and is 855 commits behind the current integration head; direct merge is rejected.
- Current branch already contains stronger producer-clock epoch provenance and transition authorization, ANSI 24/32 timer continuity checks, schema-v2 typed runtime snapshots, project lifecycle restore gating, and signed operator disposition controls. Do not overwrite these with the older PR #1879 snapshot adapter or revert current ANSI 24/32 catalogue status to the earlier #1871 PARTIAL state.
- Selectively corrected the public core.protection API to export ReversePowerSettings, ReversePowerRelay, VoltsPerHertzSettings, and VoltsPerHertzRelay. Commit: 13e6643d00ca29ed9f650e32951aab1833124363.
- Not merged: #1871/#1876/#1879 are superseded by the current canonical implementation; test files in the contributions were not run. Later test tranche should cover producer restart, failed project-activation rollback, snapshot restore gating and operated-latch disposition. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### Libraries Simulation Providers — reconciled and corrected from PR #1925 (2026-12-19)
- Selectively integrated the read-only Simulation Providers catalogue into the canonical Libraries workspace, backed by Application.solver_provider_registry.descriptors() and descriptor(provider_id). Provider identity, contract/version, backend, workload, precision, coupling, availability, determinism and checkpoint/rollback metadata remain descriptive; no solver is instantiated and no second registry is introduced.
- Expanded Model Library inspection to show the existing canonical CreationDefinition and EngineeringParameterDefinition contract, including validation, mappings, terminal/topology/conditional requirements and placement flags. Shared definitions remain read-only; project creation/editing retains ToolManager/Application/Inspector authority.
- Corrected Project Equipment navigation index handling, cleared provider rows on each refresh to prevent duplicates, and connected provider-row selection to its details projection.
- PR #1925 was not merged wholesale because the branch is stale by four commits after the current #1696 head advanced. Contribution test changes were not copied or executed per tests-later instruction. Dynamic provider registration refresh and interactive acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### CTL-02 explicit Control Explorer composition — 2026-12-19
- Passed `ControlWorkspace.editor_explorer` directly into `ControlSurfaceHost` and then into `ControlEditor(explorer=...)` at editor construction. The prior late `set_region_widgets` replacement has been removed for Explorer; Inspector and Status remain mounted through the existing region binding path.
- Added a composition-time `validate_required_region_widgets("control", ("explorer", "sidebar", "status"))` guard so missing Control presentation regions fail closed rather than leaving a hidden placeholder.
- CTL-02 source integration is now **IMPLEMENTED — UNACCEPTED**. The read-only Project → Ladder Program → Rungs → Components projection and selection bridge are mounted. The Application read model still has no routine collection; routine navigation is not claimed. Project-switch identity behavior, interactive selection synchronization and actual GUI visibility remain unaccepted. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-03 middle-button pan integration — 2026-12-19
- Source review of merged Madhuri PR #1898 found that `_LadderView` owned a `NavigationController` and advertised middle-button pan support in that controller, but did not forward mouse press/move/release events to `start_pan`, `update_pan` and `end_pan`. As a result, Control ladder middle-button pan was not connected.
- Wired middle-button gesture lifecycle to the existing UI-only NavigationController; pan movement is consumed while active, and release/disposal clears pan state. Left-button rung reorder and tool placement paths remain separate.
- CTL-03 remains **IN PROGRESS — SOURCE-REVIEWED, UNACCEPTED**: insertion/reorder/zoom/fit and pan wiring are present, but removal, selection, project lifecycle, full ladder layout and interactive GUI acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### LIB-03 Line/Cable editor — selective reconciliation from PR #1927 (2026-12-19)
- Selectively integrated the project-scoped Line/Cable editor into the latest Libraries workspace without replacing the newer Simulation Providers catalogue or current #1696 work.
- Exposes canonical Line positive-/zero-sequence resistance/reactance, shunt susceptance and continuous rating; Cable length, positive-/zero-sequence R/X/B, rated voltage/current, thermal limit and conductor count, with explicit units.
- Captures project ID, activation generation and object ID; checks the active scope and re-resolves exactly one matching project object before preparing an immutable engineering update via `Application.prepare_engineering_update()` and `Application.execute()`.
- Cable aliases are translated to canonical update parameter IDs. Canonical CreationDefinition validation remains authoritative; the UI does not mutate Core or shared library definitions.
- Corrected two integration defects while reconciling: Line/Cable selection now also invokes the canonical project-selection/SLD Inspector handler (the contribution had suppressed it); a project refresh with no surviving selected row now clears and hides stale branch-editor state. Narrowed rejection handling to expected Application/validation/type/runtime errors rather than masking arbitrary programming exceptions.
- Status: **PARTIAL — SOURCE ONLY**. Manufacturer/model/serial/asset-register identity, nameplate and test-evidence provenance, versioned model references, explicit optional-field clearing, interactive and save/reopen acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### PR #1927 disposition — closed unmerged after selective integration
PR #1927 is closed with `merged=false`; its Line/Cable source was selectively integrated and corrected directly on #1696. The stale contribution branch was not merged. #1696 remains the canonical integration target.


### LIB-03 explicit physical conductor inventory clearing — 2026-12-19
- Added a dedicated, unchecked-by-default confirmation checkbox to the project-scoped Line/Cable editor for clearing optional physical conductor inventory.
- When selected, the view sends `clear_conductor_system=True` through `Application.prepare_engineering_update()` and the existing `UpdateLineCommand` / `UpdateCableCommand` contract. Application services already snapshot, clear, validate and restore this field transactionally; no Core mutation was added to the UI.
- Blank optional numeric fields continue to mean unchanged, not cleared. The checkbox is the explicit destructive operation and is reset whenever a different branch editor is configured.
- Manufacturer/model/serial/nameplate and test-evidence provenance is deliberately not added to V2: the only located lifecycle architecture defines that as proposed V3 work and explicitly requires approval before implementation. Keep that item open pending a V2 data-contract decision.
- LIB-03 remains **PARTIAL — SOURCE ONLY**; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — SLD background reconciliation activation fence (2026-12-19)
- Added the active ProjectLifecycle activation generation to the background SLD reconciliation cache scope alongside project ID and Application revision.
- When project identity or activation generation changes, cached document fingerprints and diagnostics are retired before reconciliation; identical project/document IDs and topology across a reopen cannot reuse diagnostics from the prior activation.
- The background audit now requires a valid positive activation generation and rechecks project/generation after obtaining a fresh Application network read model before caching results. A transition during refresh fails closed rather than associating the read model with a different activation.
- SH-06 remains PARTIAL: other event producers and asynchronous workspace completion paths still require audit, and document/project transition and GUI acceptance remain open. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Control event projection activation fence (2026-12-19)
- Updated ControlUpdateCoordinator to capture project ID and ProjectLifecycle activation_generation before processing an Application event and reject explicitly scoped events from another activation.
- Delayed ProjectClosed events no longer clear a newly active project's Control canvas. Control read models are published only when the project/activation identity remains unchanged across the read; failed reads clear only the still-current activation.
- SH-06 remains PARTIAL: the broader event-producer metadata audit and GUI/project-transition acceptance remain open. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — asynchronous DraftNetwork failure cleanup race (2026-12-19)
- Removed redundant UI-side abort_async_commit() calls from the three Future.result() failure handlers in PropertiesPanelWidget. The Application worker already releases the single-flight guard in execute_captured_commit() before its failed Future is observed.
- The former second abort could race with a newer commit started after the worker released its guard, clearing that newer commit's pending state. UI completion now reports the failed Future without issuing a second, unscoped Application-wide abort.
- Application.complete_async_commit() remains the authoritative success/stale-activation fence and owns its own finally-based guard release. SH-06 remains partial pending the broader event-producer and workspace transition audit. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Motor telemetry project-activation provenance (2026-12-19)
- Extended MotorSimulationReadModelStore summaries and publish() with paired project_id/activation_generation provenance; partial scope metadata is rejected.
- MotorTransientResultPublisher now forwards the canonical StudyCompleted event's project activation into the read-model publication. MotorSimulationResult.publish_to() carries these optional provenance fields without changing solver output or Core state.
- MotorTelemetryDashboardWidget rejects queued completion events unless their project ID and activation generation exactly match the stored summary. This prevents a delayed prior-project completion from rendering a different activation's telemetry and prevents unscoped legacy snapshots from being treated as current dashboard data.
- SH-06 remains PARTIAL: audit other plugin/workspace consumers and event producers, and complete project-switch/reopen GUI acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Protection queued study-event activation fence (2026-12-19)
- ProtectionWorkspace now captures `(project_id, activation_generation)` at study-event ingress and carries it through the queued Qt signal envelope. The UI-thread consumer rejects a queued event if the active project/activation changed or if the event payload's own project provenance does not match.
- Study-event sequence clocks are keyed by project ID, activation generation and study ID rather than study ID alone. ProjectLoaded/ProjectClosed retire both ingress and applied sequence state, preventing reused Study Case IDs from inheriting ordering state across activations.
- SH-06 remains PARTIAL: other asynchronous consumers/producers and project-transition GUI acceptance remain to be audited. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Protection status and diagnostics projection fence (2026-12-19)
- Added an active-project scope helper to the Protection diagnostics/status panels. Each refresh captures `(project_id, activation_generation)` before reading Protection runtime status, relay/configuration read models and execution-audit records.
- Both panels recheck that exact activation immediately before publishing widget text; an activation transition during the read sequence discards the result, and stale-scope read failures cannot overwrite the replacement project's status.
- SH-06 remains PARTIAL: Protection canvas/read-model and other plugin consumers still require audit, alongside project-transition GUI acceptance. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Protection canvas, Explorer and Inspector activation fence (2026-12-19)
- ProtectionGraphicsSurface, ProtectionExplorer and ProtectionInspector now capture the active project ID and activation generation before reading relay/configuration read models, then recheck the same scope before building or publishing their projections.
- The canvas clears stale scene state and withholds rendering on a missing/changed activation. Explorer restores its signal/refresh guard state on a scope change; Inspector withholds details and wiring navigation state.
- SH-06 remains PARTIAL: other Protection subpanels and plugin consumers plus project-transition GUI acceptance remain open. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Protection TCC and coordination-study projection fence (2026-12-19)
- ProtectionTCCPanel now captures active project ID and activation generation before reading relay/TCC models and rechecks before publishing curve tables, chart series and summary text. A project switch during either read withholds the stale projection.
- ProtectionCoordinationStudyPanel now captures activation before the Application study-result read, uses that captured scope for result filtering, and rechecks before publishing rows/summary/plot. Read failures from superseded activations cannot overwrite the replacement project's panel.
- SH-06 remains PARTIAL: remaining Protection measurement-binding editor command callbacks and other plugin consumers still require lifecycle audit, followed by project-transition GUI acceptance. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — Protection binding-editor read/command activation fence (2026-12-19)
- ProtectionMeasurementBindingEditor now shares an active-project scope capture helper. Persisted binding inventory is discarded if activation changes during the read; stale-scope read failures cannot populate the replacement project's list.
- Create-binding and instrument-commissioning callbacks recheck the captured editor activation immediately before Application.execute and refuse to continue presenting success if the command returns after the project activation changed. Existing project-scoped read models and explicit engineering input validation are retained.
- SH-06 remains PARTIAL: other plugin consumers and project-transition GUI acceptance remain open. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-06 follow-up — StudyProjection activation-scoped refresh transaction (2026-12-19)
- `StudyProjection` now captures active project ID/activation generation for multi-read refreshes, stages Study Case and result projections locally, and publishes caches only after the same activation is re-confirmed. A switch during network/case/result reads discards the staged refresh.
- `ProjectLoaded` notifications are accepted only when their event provenance matches the active activation. A delayed `ProjectClosed` notification is ignored when a replacement project is already active, preventing it from clearing the new project's Study Cases.
- SH-06 remains PARTIAL: shared Study Results tab refresh and remaining plugin consumers still require audit, followed by project-transition GUI acceptance. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-06 follow-up — selected live Study Result and transient presentation activation fence (2026-12-19)
- `ui/projection/study_projection.py`: selected-result reads capture the active project/activation, reject cached or freshly read results whose provenance does not match, and recheck activation after transient presentation reads before publishing the specialized view. Superseded results are withheld and the SLD overlay is cleared. Source-only correction; runtime/GUI acceptance remains deferred. SH-06 remains PARTIAL.


### SH-06 follow-up — Reports workspace activation fencing (2026-12-19)
- `ui/workspace/engineering_workspace_tabs.py`: Reports refresh captures the active project/activation and discards the complete staged inventory if the scope changes during live-result, transient-run or archive reads. Archive verification requires the same activation and matching project identity; archived transient inspection rechecks activation after presentation reads; live/archive comparison is withheld if activation changes during comparison or integrity verification. Source-only correction; runtime/GUI acceptance remains deferred. SH-06 remains PARTIAL.


### SH-06 follow-up — Study Cases archive read-path activation fence (2026-12-19)
- `ui/projection/study_projection.py`: archive history/integrity refresh stages reads and publishes only after confirming the same active project activation; archive search and comparison recheck activation; archive selection rejects records from another project; archived transient presentation must match project, record and Study Case identity and remain historical. Earlier activation records from the same project remain valid historical evidence. Source-only correction; SH-06 remains PARTIAL.


### SH-06 follow-up — Element Explorer live inventory activation fence (2026-12-19)
- `ui/projection/element_list_projection.py`: capture active project ID and activation generation before live network reads; reject explicit event provenance mismatch; recheck activation before publishing rows; clear inventory when no project is active; ignore delayed ProjectClosed events after a newer project activation. Source-only correction; SH-06 remains PARTIAL.


### SH-06 follow-up — Project Hierarchy activation and workspace snapshot fence (2026-12-19)
- `ui/projection/project_hierarchy_projection.py`: capture active Application project ID and activation generation before projecting workspace hierarchy; reject explicit lifecycle-event provenance mismatch; reject workspace snapshots for another project; recheck project activation and adapter snapshot identity after network read before publishing. A delayed ProjectClosed event cannot clear a newly active project's hierarchy; no-active-project state clears the hierarchy. Source-only correction; SH-06 remains PARTIAL.


### SH-06 follow-up — Selection and validation projection activation fences (2026-12-19)
- `ui/projection/selection_projection_coordinator.py`: scope each refresh to active project ID + activation generation; reject explicit stale event provenance; prevent delayed ProjectClosed from clearing a newer project's selection; guard Properties clear/target publication after reads against activation changes.
- `ui/projection/validation_projection.py`: scope validation reads and diagnostic target publication to active project activation; reject stale explicit event provenance; delayed ProjectClosed cannot clear newer project diagnostics. Source-level correction only; SH-06 remains PARTIAL.

- Follow-up refinement: fence batch Inspector target and phase-domain navigation writes at publication; ValidationProjection now clears diagnostics when no active Application project exists.


### CTL-07 correction and canonical integration (2026-12-19)
- Integrated Panda's Action Binding edit workflow into canonical PR #1696 after source reconciliation.
- Corrected the public command export for `UpdateControlActionBinding`.
- Strengthened Application service validation: strict binding/source UUID, mapping, non-empty text fields, action type and interlock ID checks; no implicit string coercion.
- Added authoritative interlock ownership validation against both source component ID and source component incarnation UUID before applying an update.
- Stable action-binding ID and source component incarnation remain unchanged. Invalid updates are rejected before mutation; configuration validation and transactional undo remain authoritative.
- Status: source integrated, acceptance pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-07 correction — Action Binding edit reconciliation (2026-12-19)
- Integrated Panda's bounded Action Binding edit command, handler, Application service and Inspector implementation into canonical PR #1696.
- Application service rejects malformed payloads, invalid UUIDs, unsupported update fields, invalid field types and unsupported action/target types. Interlock attachment is rejected unless persisted interlock metadata matches both the action binding's source component ID and current component incarnation UUID.
- The command's public export is present. Stable binding ID and source component incarnation are retained through updates.
- Status: source integrated; CTL-07 remains partial/unaccepted pending interactive, undo/redo and project-switch acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-07 Inspector edit ownership correction — 2026-12-19
Static re-audit found the Inspector's interlock owner check was present on the create-binding path but not in `_update_action_binding()`. Added the same fail-closed ownership check to the edit path: both recorded `source_component_id` and `source_component_instance_id` must match the selected component before `Application.execute()` is called. Focused Inspector regression source is present in Panda PR #1933 and deferred from canonical integration under the current no-tests tranche. Application service ownership validation remains authoritative. Tests are not executed; CTL-07 remains PARTIAL / UNACCEPTED pending runtime and engineer-journey acceptance.


### CTL-07 action-binding selection refresh — 2026-12-19
Static review found `_refresh_signal_mapping_lists()` cleared the selected action-binding item after a successful edit refresh. It now captures the selected binding ID and restores selection only when the refreshed binding still belongs to the same selected component ID and incarnation; a removed/replaced binding is not reselected. Focused UI regression source for selection preservation and incarnation mismatch clearing is present in Panda PR #1933 and deferred from canonical integration under the current no-tests tranche. Tests remain unexecuted; CTL-07 is still PARTIAL / UNACCEPTED.


### SH-06 follow-up — direct StatusPlugin event activation fence (2026-12-19)
- `ui/plugins/status_plugin.py`: the direct ApplicationEventBus subscriber now revalidates `project_id` and `activation_generation` against the live ProjectLifecycle before applying a queued `validation.changed` status transition. The authoritative status refresh still reads current Application/UI state; a stale or unscoped event cannot mark the replacement project's validation state as changed. This closes the identified direct-subscriber stale-validation path. SH-06 remains PARTIAL pending remaining event-producer/consumer and document-transition audit plus GUI acceptance. Source-only correction; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-06 follow-up — SLD event-ingress activation fence (2026-12-19)
- `ui/events/sld_update_coordinator.py`: the shared SLD event consumer now requires exact live `project_id` and `activation_generation` provenance before processing ProjectLoaded, DraftChanged or other project-owned SLD events. ProjectClosed clears the SLD projection only when no replacement project is active; a delayed close event cannot clear a newer canvas. This also prevents stale DraftChanged notifications from reaching document-keyed draft caches. SH-06 remains PARTIAL pending remaining producer/consumer and document-transition audit plus GUI acceptance. Source-only correction; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-06 follow-up — remaining direct SLD and instrument-panel event consumers (2026-12-19)
- `ui/sld/sld_controller.py`: ProjectLoaded now requires exact live project ID/generation; delayed ProjectClosed is ignored when a replacement activation exists. `ui/sld/sld_layer_manager_widget.py`: SLD presentation/lifecycle events are marshalled to the widget owner thread and scoped to the live activation before refresh. `ui/panels/ct_secondary_channel_editor.py`: MeasurementChannelChanged delivery is queued to the owner thread and requires exact project/generation provenance. `ui/panels/voltage_transformer_secondary_circuit_panel.py`: wiring and lifecycle events are queued to the owner thread; wiring, successful activation, transition-failure and close handling are guarded against superseded project identity. SH-06 remains PARTIAL pending audit of remaining direct event subscribers/producers and document-transition GUI acceptance. Source-only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-06 — Control project-transition and asynchronous execution fence (2026-12-19)
- Integrated Panda PR #1934 source selectively: `ui/events/control_update_coordinator.py`, `ui/control/control_workspace.py`, and `ui/canvas/control_canvas.py`. `ProjectClosed` now clears Control only when no replacement activation is active; ControlWorkspace fences manual/periodic outcomes by project ID and activation generation while retaining Application-owned Future handles until collection; scheduler pause/stop/failed-transition rollback state is reconciled without resuming an outgoing scheduler; incomplete rollback clears stale Control presentation; ControlCanvas reset clears its read-model snapshot and transient previews.
- Regression files from the contribution were deliberately excluded under the current no-tests instruction. Source-level reconciliation only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-06/CTL lifecycle acceptance remains partial and unverified.

### LIB-05A — Archived Study Result evidence eligibility (2026-12-19)
- Added explicit archived evidence eligibility and refusal reasons to `ArchivedStudyResultReadModel`; completed status, discard/stale metadata, and immutable Study Execution Manifest provenance are evaluated independently of the current project revision.
- Reconciled the archived Study Case identity: manifest `study_id` must match the archived result's stable Study Case ID, and manifest project, activation generation, study type and source revision must match the archived result. Missing or malformed case revision/fingerprint and manifest identity mismatch fail closed. Numerical live/archive comparison now rejects ineligible archived evidence; archive integrity remains a separate verification gate.
- Source-only integration of Madhuri PR #1932, with stronger manifest identity checks. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run; archive acceptance remains unverified.

### LIB-04 — CT/PT/CVT commissioning qualification and cross-workspace enforcement (2026-12-19)
- Selectively integrated Madhuri PR #1930's source across Core Protection commissioning/binding records, Application read models/services, Control signal mapping and the Library/Protection editors. Schema-v2 commissioning stores CT ratings in A/A and PT/CVT ratings in V/V; display conversion is explicit and quantity-preserving. Schema-v1 payloads remain legacy-unqualified and are retained in commissioning history when replaced.
- Application MeasurementChannel read models now expose source family, qualification state and diagnostics. Qualification requires an exact active Protection binding, instrument/channel identity, canonical channel unit, phase/terminal/polarity and commissioning-record agreement. Qualification reads are fenced to the active project ID/generation. Control mapping authoring and shared runtime resolution fail closed unless instrument-backed channels are QUALIFIED. Protection association validation reports missing/unqualified/inconsistent evidence; Protection Study results are ineligible engineering evidence unless evaluation status is `evaluated`.
- Corrected stale Library inventory publication with strict non-coercing activation-generation validation and post-read scope recheck; hardened malformed commissioning schema metadata against integer coercion. Shared Model Library routing remains read-only for definitions and directs edits to project instances/canonical Inspector.
- Status: **PARTIAL — SOURCE ONLY**. Unified Reports live/archive evidence disposition is partially advanced by LIB-05A but report-level presentation remains open; remaining transformer/generator/motor model-family breadth, full persistence/migration round-trip and interactive/save-reopen acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### LIB-05A correction — archive integrity remains an independent comparison gate (2026-12-19)
- Numerical comparison now requires archived records to have `integrity_status == "verified"` in addition to `evidence_eligible`; unverified/invalid archive envelopes are refused independently of engineering evidence eligibility. Archived retrieval already annotates integrity from the archive verification scan. Source-only; no tests or numerical checks run.

### SH-06 correction — explicit cancellation on clean project transitions (2026-12-19)
- Integrated Panda PR #1935's focused Core Application correction: normalize the transition decision before the clean-state fast path, and return without mutation when the caller explicitly selects `CANCEL`, even when the project and workspace are clean. Applies to New/Open/Close through the shared transition gate.
- Selective source-only port. PR #1935's additional editor-host/workspace-realization changes were not imported: the branch is 2,812 commits behind the canonical #1696 head and those changes require a separate current-base reconciliation. No tests/imports/compilation/CI/workflows/startup/runtime/GUI checks run.

**2026-12-19 editor-host activation reconciliation:** `ui/editors/common/editor_host.py` now validates and prepares a candidate editor before deactivating the current editor; outgoing maximized presentation is restored before Area/editor/workspace change; failed outgoing teardown clears host identity rather than advertising a partially released editor; explicit deactivation clears identity/maximize metadata even when teardown fails; maximize state is published only after the editor presentation callback succeeds. This is source-only integration from Panda PR #1935, manually reconciled against canonical #1696 while retaining canonical project-scoped cleanup ownership. Independent workspace lifecycle/realizer changes remain excluded pending a current-base, file-by-file reconciliation. SH-03/SH-06 remain PARTIAL; no tests or runtime/GUI acceptance claimed.


### 2026-12-19 — selective Panda #1936 integration
- Integrated the stable-document dirty-marker preservation correction in DocumentManager.replace().
- Integrated the SLD DraftNetwork asynchronous UI completion bridge: worker execution, MainWindow-owned QTimer polling, and UI-thread Application.complete_async_commit() publication with project/generation/document stale-result fencing.
- These are source-integrated, not runtime-accepted. Tests, imports, compilation, CI/workflows, startup, runtime and GUI checks were not run.
- Panda #1936 remains open and unmerged. Its remaining workspace rollback, editor host, plugin lifecycle and observer-cleanup changes are not copied wholesale; they require file-by-file reconciliation against current #1696 source and its ownership contracts.


### 2026-12-19 — plugin lifecycle observer isolation
- Integrated the narrow PluginManager event-observer isolation correction from Panda #1936. Canonical lifecycle event history is recorded first; exceptions from the optional observer are retained separately and cannot interrupt lifecycle rollback/commit.
- Added source regression coverage. Tests are authored, not executed.
- Remaining Panda plugin lifecycle changes (cleanup-pending compensation state, dependency invariants and panel/status/shell observer teardown) remain open for separate file-by-file reconciliation. SH-06 remains PARTIAL.

### SH-06 — failed plugin-initialization cleanup retry and exact observer teardown (2026-12-19)
- Reconciled the failed-initialization compensation lifecycle against the current #1696 source rather than copying the older Panda #1936 files wholesale.
- Added canonical `PluginState.cleanup_pending` state. A failed compensation retains the registered/enabled plugin instance with `initialized=False`; pending cleanup blocks initialization, enablement, disablement and unregistration.
- Added retry through `PluginManager.shutdown()`, `shutdown_all()` and `unload()`. A retry failure retains pending state and registration; only successful compensation clears the pending flag. Rollback no longer discards an instance whose cleanup failed.
- Made PanelsPlugin always attempt Properties observer teardown even when `initialized=False`, preserving its references when teardown fails so a later manager retry can release them.
- Added exact observer ownership/disconnection for Properties controller signals, CT and PT/CVT Application event subscriptions, StatusPlugin signals/Application/project observers, and ShellPlugin engineering-context subscription. Failed disconnections retain callback ownership for retry.
- Added regression source for cleanup-pending state transitions, shutdown/unload retries, retry lifecycle observations and PanelsPlugin failed-init observer teardown.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime or GUI checks were run. SH-06 remains PARTIAL pending static audit of any additional bound child-editor observers and runtime acceptance.

### SH-06 follow-up — CT transient editor partial-subscription cleanup (2026-12-19)
- Extended Properties panel teardown to include the CT transient model editor, which independently subscribes to CTTransientModelChanged, ProjectLoaded and ProjectClosed.
- Replaced implicit two-event lifecycle subscription assumptions with an exact list of successfully acquired event types. A partial acquisition failure now leaves the acquired callback/type pairs available for deterministic retry.
- Added a regression source case where ProjectClosed subscription fails after CTTransientModelChanged and ProjectLoaded have succeeded; the test asserts exact release of the acquired subscriptions.
- Disposition remains **REMEDIATED — VERIFICATION REQUIRED**; no tests/imports/compilation/CI/workflows/startup/runtime/GUI checks run. SH-06 remains PARTIAL.

### SH-06 observer inventory follow-up (2026-12-19)
- Completed the remaining static inspection of the Properties child editors bound by the current panel composition. TransformerConfigurationEditor and PhaseDomainConductorPanel do not acquire additional Application event-bus subscriptions; CTTransientModelEditor was the remaining independent subscriber and is now covered by the preceding correction.
- This closes that bounded source-inventory question only. No runtime observer leak test or GUI lifecycle acceptance has been run; SH-06 remains PARTIAL.

### SH-06 follow-up — SLD project observer teardown retry (2026-12-19)
- Static inspection found a second observer-lifecycle gap outside the plugin group: SLDLayerManagerWidget acquired three Application event subscriptions without tracking partial acquisition, and its destruction-only cleanup had no public retry path if an unsubscribe failed.
- Added exact event-type/callback ownership, rollback on partial acquisition, explicit idempotent/retryable dispose(), and a guarded QObject-destruction fallback.
- SLDController now tracks each ProjectLoaded/ProjectClosed subscription, rolls back partial acquisition, ignores delayed callbacks after disposal, and retains failed unsubscriptions for a subsequent dispose retry.
- Added regression source for partial acquisition rollback and failed-unsubscribe retry in both SLD owners.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only; tests were not run. SH-06 remains PARTIAL pending runtime lifecycle acceptance.

### SH-06 follow-up — retryable CanvasComposition disposal (2026-12-19)
- Static inspection found CanvasComposition.dispose() logged cleanup failures but then unconditionally marked the composition disposed and discarded the failed operation list. A failed observer/resource release therefore had no retry path.
- Reworked disposal to retain only failed labeled cleanup operations. Successful steps are not repeated on a subsequent dispose(); the composition is marked disposed and detached from its surface only after every owned cleanup succeeds.
- Added regression source proving a failed navigation-observer detach is retried while successful teardown steps are not repeated.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only; tests were not run. SH-06 remains PARTIAL pending runtime teardown acceptance.

### SH-06 follow-up — ProtectionWorkspace observer and child teardown retry (2026-12-19)
- Static inspection found ProtectionWorkspace.dispose() marked the workspace disposed before teardown, then unsubscribed Application events and disposed child owners sequentially. One failed unsubscribe aborted all later cleanup, while the early disposed guard prevented retry.
- Added a retained labeled cleanup queue. Every cleanup step is attempted; successful steps are removed, failed steps remain for the next dispose() call. The workspace rejects new event work immediately but is not considered fully disposed until pending cleanup is empty.
- Application subscription ownership is removed individually only after successful unsubscribe. Constructor rollback now preserves both initialization and compensation failures in a BaseExceptionGroup.
- Added regression source for one failed event unsubscribe, completion of other teardown steps, and retrying only the failed operation.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only; tests were not run. SH-06 remains PARTIAL pending runtime acceptance.

### SH-06 follow-up — ControlWorkspace teardown retry (2026-12-19)
- Static inspection found ControlWorkspace.dispose() set its disposed flag before stopping the scheduler and releasing interaction/view/projection resources. A failure in any later step prevented the remaining cleanup and the early-return guard blocked retry.
- Added a labeled pending-cleanup queue. All teardown steps are attempted; successful steps are removed and only failed steps are retried on the next dispose() call. Existing handling of an already-stopped/unavailable Application scheduler and already-disconnected Qt signals is preserved.
- Added regression source demonstrating that a failed view teardown is retried without repeating successful teardown operations.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only; tests were not run. SH-06 remains PARTIAL pending runtime acceptance.

### SH-06 follow-up — composition-root cleanup retry and retired-shell retention (2026-12-19)
- Static inspection found that startup rollback logged cleanup failures but discarded the failed operation list; normal shutdown raised an aggregate without retaining failed operations; recovery logged old-shell teardown failure and still scheduled the old window for deletion.
- Added a composition-root cleanup queue keyed by startup/shutdown lifecycle. It attempts every pending operation, removes successful operations, and retains only failed operations for a subsequent cleanup pass.
- Startup rollback performs a second pass over only failed operations and attaches the still-owned resource registry to the original startup exception if cleanup remains incomplete. Recovery-candidate rollback does the same and surfaces persistent cleanup failure to the recovery coordinator.
- Normal shutdown retains its failed queue in the shell resource registry; main retries it once before allowing the teardown failure to propagate.
- Recovery retries failed old-shell cleanup once. If it still fails, the old window and resource registry are retained by the replacement window rather than scheduling the old window for deletion. The active shell's final shutdown makes another pass over retained retired shells.
- Added regression coverage for retrying only failed operations and updated the existing lifecycle failure expectations for aggregate errors.
- **Disposition: REMEDIATED — VERIFICATION REQUIRED.** Source/test fetch-back only; tests were not run. No imports, compilation, CI/workflows, startup, runtime or GUI checks were run. SH-06 remains PARTIAL pending runtime lifecycle acceptance.

### Panda #1936 selective reconciliation — project/document lifecycle (2026-12-19)
- PR #1936 is OPEN against root `main` (base SHA `46c5917915b0abf9a179cbfcffca4ee8cb922022`), whereas this contribution targets `ui-rebuild/engineering-workbench-foundation` (base SHA `2128347495d4e63b7b9935ecca79bf9f6f003462`). Its 31-file/98-commit branch is not copied wholesale or retargeted.
- Re-audit confirmed the engineering-workbench base already contains explicit CANCEL handling before the clean-state fast path, the SLD asynchronous Future/UI-thread completion bridge, manager-owned dirty-state preservation in DocumentManager.replace(), inactive logical document/view preservation, and WorkspaceController realization/commit rollback.
- Found and corrected two remaining gaps:
  1. ProjectWorkspaceApplicationAdapter.replace_document() unconditionally redirected Application.presentation and its bridge when replacing an inactive document. It now does so only for the active document and restores presentation ownership only when it changed it. Regression source added.
  2. WorkspaceRealizer.realize() retained stale previous realization metadata after candidate and rollback failure; failed initial host deactivation could also bypass clearing. It now clears metadata after failed restoration/deactivation, attempts host deactivation independently, and restores focus/maximization after successful rollback. Two regression tests added.
- PR #1936's proposed GF-MASTER-0123 and GF-MASTER-0124 conflict with identifiers already assigned on the engineering-workbench base (Control diagnostic navigation and CTL-11 cancellation architecture). Those rows were not imported. New findings are GF-MASTER-0125 and GF-MASTER-0126.
- Master CSV integrity was checked by the Master ID column: 124 unique IDs before the two new findings; 126 unique IDs afterward, 0 duplicates, highest GF-MASTER-0126. Metadata count was corrected.
- **Disposition:** source corrections are REMEDIATED — VERIFICATION DEFERRED. Tests authored but not run. No imports, compilation, CI/workflows, startup, runtime or GUI checks. SH-06 remains PARTIAL.

