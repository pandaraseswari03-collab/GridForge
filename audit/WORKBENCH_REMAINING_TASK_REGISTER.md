## 2026-12-27 — CAD Drawing Manager GUI regression coverage (GF-MASTER-0189)

- [x] Add regression source for Libraries workspace launch and project-scope capture.
- [x] Add stale-row/search, pre-export project-scope, source-navigation and record-removal rejection tests.
- [x] Remove the duplicate shadowed artifact-preservation test definition.
- [ ] Execute focused Qt UI tests and complete live project-switch / engineer-journey acceptance in an authorized environment.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/ODA/persistence checks were run.

## 2026-12-27 — CAD-03G Drawing Manager action-error invalidation (GF-MASTER-0188)

- [x] Add one shared action-error handler for DWG export, source navigation and register removal.
- [x] Invalidate stale project scope on generation mismatch or Application-reported scope/project-change failure.
- [x] Preserve the earlier artifact-preservation regression source; do not replace it with the narrower contributor test file.
- [ ] Execute focused Qt tests and verify stale scope transitions during each action in the running GUI.
- **Disposition:** PR #2086 source correction integrated; PR remains open/draft because GitHub close action returned HTTP 403 for an unverified authenticated email address.
## 2026-12-27 — Incoming PR status after latest CAD tranche

- [x] #2083 explicit DWG export host composition selectively integrated.
- [x] #2084 multi-page declared-scale validation selectively integrated.
- [x] #2085 stale Drawing Manager project-scope hardening selectively integrated.
- [ ] #2083, #2084 and #2085 remain open/draft; GitHub rejected close operations with HTTP 403 because the authenticated account has no verified email address. Their source changes are in #2022; PR state is not represented as closed.
- [ ] #1628 remains open/draft for canonical DAE dynamics adapter and production generator/load/motor/transformer integration.
- [ ] #1682 source overlaps are reconciled; PR remains open/draft because GitHub close/comment operations were rejected with the same HTTP 403.
- [ ] #1937 remains open/draft; the worker API is selectively integrated, while OS-level sandboxing/security acceptance remains outstanding.
- **Verification:** GitHub source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/ODA/persistence/recovery/numerical/security checks were run.
## 2026-12-27 — CAD-03G Drawing Manager stale-scope hardening (GF-MASTER-0185)

- [x] Fail closed on project/activation-generation mismatch during refresh, search population and selection rendering.
- [x] Clear stale rows, cached entries and details; disable source navigation, removal and export.
- [x] Revalidate project scope immediately before starting export and invalidate on stale source/remove actions.
- [x] Preserve metadata-only register removal; never delete the exported artifact from this action.
- [ ] Execute focused Qt tests and validate project switching, selection changes and export gating in the running GUI.

## 2026-12-27 — CAD-03H multi-page scale correction (GF-MASTER-0186)

- [x] Validate numeric sheet scale as a finite positive numerator:denominator ratio.
- [x] Compare declared ratio with actual paper-space viewport height and model-space view height before creating the viewport.
- [x] Preserve explicit NTS/AS NOTED labels as non-numeric scale declarations.
- [ ] Validate horizontal model extents, page orientation and viewport fit; run ODA conversion/round-trip and independent CAD interoperability acceptance.

## 2026-12-27 — CAD-01 explicit DWG export activation (GF-MASTER-0187)

- [x] Add canonical EngineeringPluginHost composition for DWGExportPlugin and its workflow.
- [x] Expose paired explicit configuration and plan-builder factory through initial startup and replacement-shell recovery.
- [x] Keep default startup fail-closed with export disabled unless both reviewed inputs are supplied.
- [ ] Supply the production ODA executable, reviewed SymbolRegistry and revision-consistent SLD/Control plan-builder factory.
- [ ] Complete focused composition, recovery, Qt GUI, ODA, persistence and independent CAD interoperability acceptance.

### PR #1937 / issue #836 — selective worker API integration — 2026-12-27

- [x] Added the explicit opt-in `IsolatedPluginContainer` / `PluginContainerSpec` worker supervisor to the Plugin SDK and exported the public API.
- [x] Added bounded JSON-byte IPC, request correlation, recursive configuration detachment/freezing, finite timeout validation, stale worker-handle cleanup and safe pipe cleanup when process startup fails.
- [x] Documented the non-sandbox boundary and confirmed no default activation in EngineeringPluginHost or UI PluginManager.
- [ ] Add canonical Application-owned worker lifecycle/telemetry integration only after defining plugin result schemas and command authorization.
- [ ] Implement Windows Job Objects, filesystem allowlisting, dedicated low-privilege OS identity, network egress denial, subprocess restrictions and deployment-level isolation.
- [ ] Complete security review, negative protocol tests, cross-platform lifecycle acceptance and resource-limit evidence.
- **Disposition:** PR #1937 remains open/draft; only the unique worker API was integrated. The 300-file branch was not merged wholesale due broad overlap with newer #2022 source. Issue #836 remains PARTIAL and NOT SECURITY ACCEPTED.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/security checks were run.

## 2026-12-27 — PR #1937 isolated worker source integration

- [x] Added explicit `core/plugin_sdk/isolated_container.py` worker supervisor and public SDK exports.
- [x] Deep-detached and recursively froze worker config; create a fresh JSON tree only at worker launch.
- [x] Dispose stale process handles and IPC pipes before restarting a worker that exited between calls.
- [x] Close both pipe endpoints if process startup fails before ownership is established.
- [x] Documented that the worker protocol is not the existing GridForgePlugin HostPluginContext lifecycle; a reviewed adapter is required.
- [x] Added `audit/PLUGIN_SECURITY_TRACEABILITY_REGISTER.md` and explicit security limits.
- [ ] Integrate worker lifecycle under one canonical Application/EngineeringPluginHost owner, with no parallel plugin manager or scheduler.
- [ ] Define per-plugin bounded request/result schemas and Application-side authorization/command adapters.
- [ ] Implement and accept Windows Job Object limits, network egress isolation, filesystem allowlists and low-privilege OS identity.
- [ ] Review worker import side effects, inherited handles, native extensions, process-tree behavior and shutdown races.
- [ ] Execute protocol fuzzing, repeated crash/restart, timeout, resource-ceiling and cross-platform acceptance when authorized.
- **Disposition:** PR #1937 remains open/draft; source is a process supervisor only. It is not security accepted and must not be described as an OS sandbox.
- **Verification:** source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/cross-platform/security checks were run.

## 2026-12-27 — PR #1628 electrical dynamics reconciliation

- [x] Retained the current Core physical measurement source and project instrumentation collection/service rather than replacing them with the PR's older Application-owned duplicate.
- [x] Retained current Application wiring endpoint resolver, schedules and export source where it already contains later corrections.
- [x] Added shared plugin-facing `plugins/electrical_dynamics/contracts.py`, `composition.py` and a constrained package `__init__.py`.
- [x] Audited candidate Core dynamic solver modules. Removed the imported legacy state-layout/assembly/network-coupling modules because they require `DynamicStateComponent`, `DynamicComponentInputs` and `DynamicTerminalInjection`, while current #2022 uses the newer versioned `DynamicComponent` contract with typed identity, state descriptors, typed terminal outputs and equilibrium initialization. Keeping those files would have left import-time API incompatibilities.
- [ ] Design and implement an explicit adapter from the current versioned component contract to the composed global-state layout; do not replace the current contract with the older PR variant.
- [ ] Integrate generator, load, motor and transformer dynamics against the one Application-owned composition and StudyService scheduler; no parallel scheduler/service locator.
- [ ] Preserve accepted/rejected-step checkpoint and sampled-feedback commit semantics; map terminal outputs only through exact captured Core terminal identity bindings.
- [ ] Validate network current bases, phase identity, injection sign convention, algebraic convergence and study evidence before enabling plugin activation.
- **Disposition:** PR #1628 remains open/draft because the unique production dynamics integration is not complete. Physical instrumentation and schedule-export slices are already integrated in current source.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/numerical checks were run.

## 2026-12-27 — PR #1682 phase-domain / exchange reconciliation

- [x] Confirmed network_exchange.py and power_flow_exchange.py are byte-identical to current #2022.
- [x] Confirmed generator_dynamics/incremental_solver.py is byte-identical to current #2022.
- [x] Confirmed current phase-domain Core includes explicit single-terminal Generator/Motor/Load conductor nodes and the builder API.
- [x] Confirmed current EndpointReference exposes the CVT equipment-type alias.
- [x] Confirmed current Application contains history-scope provider rollback and bound-SLD fallback, read-model cycle detection, and safe optional transient telemetry handling.
- [x] Confirmed current ProjectWorkspaceAdapter compatibility alias.
- [x] Excluded PR workflow changes under the current restriction; retained newer current-branch files rather than copying stale snapshots.
- **Disposition:** PR #1682 closed as source-integrated/superseded; no wholesale merge.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/numerical checks were run.

## 2026-12-27 — PR #1528 first-use SLD workspace reconciliation

- [x] Confirmed current #2022 first-use SLD defaults expose Explorer, Inspector/sidebar and Diagnostics while keeping Tool Settings contextual.
- [x] Retained newer current-branch region sizing and splitter persistence/restore behaviour rather than replacing it with the older candidate values.
- [x] Retained current SLD/Control/Protection/Study editor implementations and current canvas/preview/connection-preflight source; candidate connection_preflight was older and lacked the current explicit import and existing safeguards.
- [ ] Preserve PR #1528 first-use and workspace-diagnostics regression cases in the later authorized test tranche; identify any unique remaining behavior through the 57-image SH-11 matrix.
- **Disposition:** PR #1528 closed as superseded by current #2022 source; no wholesale merge.
- **Verification:** source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI checks.

## 2026-12-27 — PR #1398 paired Line/Cable endpoint replacement reconciliation

- [x] Retained current #2022 Core BranchConductorSystem and BranchConductorConfigurationEditor rather than overwriting newer versions from the stale PR.
- [x] Added immutable paired endpoint replacement command with exact branch FROM/TO terminal identity and expected current endpoint IDs.
- [x] Added canonical ElectricalConnectionService handler dispatch, paired prevalidation, transaction undo and rollback if either Core attach fails.
- [x] Added topology/network semantic event publication for paired replacement.
- [x] Integrated BranchEndpointReplacementPanel into the Properties Inspector with project-bound candidates, preview, confirmation and unbind lifecycle.
- [ ] Add/execute regression acceptance for stale preview, same-bus duplicate attachment, failure during second attach, undo/redo and project-generation change.
- [ ] Verify line/cable conductor impedance and study read-model invalidation after endpoint replacement.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

## 2026-12-27 — Incoming PR reconciliation snapshot after CAD integration

- [x] #2082 — merged into the #2022 continuation branch (Drawing Manager, Drawing Register Application/UI path, governed status boundary, restored DWG regression sources).
- [x] #2079 — selectively integrated multi-page DWG schema-v3/ODA layouts, revision comparison, missing read-model DTOs and relevant regression sources; closed after reconciliation.
- [x] #2078 — closed as superseded by #2082.
- [x] #1554 — production instrumentation wiring / Control signal endpoint binding / CT secondary circuit / schedule export source confirmed present in the continuation; closed with regression-test acceptance explicitly deferred.
- [ ] #1628 — do not merge wholesale: 78 files / broad instrumentation and electrical-dynamics changes on a stale branch. Reconcile Application-owned instrumentation authority and each generator/load/motor/transformer dynamics adapter against current solver and StudyService contracts; no duplicate instrumentation collection or parallel lifecycle.
- [ ] #1528 — do not merge wholesale: 25-file SLD first-use/UI branch is stale and overlaps current SH-11 editor/workspace composition. Audit only unique functional gaps against current SLD source.
- [ ] #1398 — audit the physical conductor configuration editor against current conductor Core model, Application commands and Inspector ownership; branch is stale and not mergeable.
- [ ] #1682 — audit phase-domain/network exchange contributions selectively. Do not import or run CI/workflow files under the current restriction; reconcile Core/Application contracts first.
- [ ] #1937 — hold the 300-file worker-isolation contribution. Process boundary source is not equivalent to OS-level sandbox/security acceptance; reconcile narrowly and keep security acceptance pending.
- **Integration rule:** preserve useful contributor source and history, but do not wholesale-merge stale branches or overwrite current registers. Create a new continuation branch for genuinely unintegrated work only after the per-file source reconciliation.
- **Verification:** GitHub metadata, source diffs and fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

## 2026-12-27 — PR #2079 selective multi-page DWG reconciliation

- [x] Integrate missing `DrawingRegisterEntryReadModel` and `DrawingRegisterReadModel` DTOs required by the #2082 Application query path.
- [x] Integrate schema-v3 `DrawingSheet` immutable plan values, duplicate identity/number/sequence rejection and canonical sequence ordering.
- [x] Integrate deterministic schema-v3 serialization and detached snapshot factory support.
- [x] Integrate ODA one-layout/one-viewport-per-sheet generation while keeping engineering entities in shared modelspace once.
- [x] Integrate sheet-aware revision comparison and plugin capability/manifest metadata.
- [x] Correct primary-sheet summary validation so DrawingDocumentMetadata.sheet_size and scale must match the first sheet.
- [x] Add multi-page plan, source-document activation and stale Drawing Manager projection regression sources; preserve #2082's export fail-closed regression source.
- [ ] Verify declared drawing scale against actual viewport model/paper dimensions; ensure displayed scale cannot misrepresent output.
- [ ] Execute schema, ODA export, round-trip, recovery, persistence and Qt engineer-journey acceptance in an authorized environment.
- **Verification:** fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/ODA/persistence/interoperability checks were run. CAD-03H/I remains PARTIAL pending scale and export acceptance.

## 2026-12-27 — SH-12 project-close failure visibility
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** `ProjectCloseController` now records close/save/transition exceptions through module logging and an optional failure callback. The composition root displays the actual failure while leaving the active project/window open; explicit CANCEL and Save As cancellation remain normal non-error outcomes.
- This is diagnostic hardening, not a claim that all shutdown symptoms are resolved. Next: trace the first surfaced close-transition exception; then reconcile synchronous teardown, executor/thread ownership and Qt process-exit behavior. Do not bypass SAVE / DISCARD / CANCEL or terminate workers unsafely.
- No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. SH-12 remains PARTIAL; shutdown acceptance remains OPEN.

## SH-11 Explorer / Inspector source reconciliation — 2026-12-24
- [x] Review ProjectPanelWidget hierarchy, canonical equipment selection synchronization and exact document navigation.
- [x] Review EquipmentPanelWidget canonical catalogue search, category filtering, tool activation and stable-type drag payload.
- [x] Review PropertiesPanelWidget scrollable engineering form, specialist transformer/CT/PT-CVT/phase-domain editors, validation/commit diagnostics, Apply/Commit and batch actions.
- [x] Review MessagesPanelWidget filters, search, navigation and feedback.
- [x] Review SLDEditor four-column composition, nested Tool Settings/Overlay splitters, Messages/Status regions and geometry-aware preference restoration.
- **Disposition:** no additional source defect established; no speculative UI change made. Compare actual rendered density, panel visibility and splitter proportions when GUI acceptance is authorized. SH-11 remains PARTIAL.

# GridForge V2 — Workbench Balance and Remaining-Work Register

**Baseline date:** 2026-12-25  
**Authoritative implementation branch:** balance/engineering-workbench-continuation-2026-12-25  
**Integrated foundation:** https://github.com/SubhenduMishra29/GridForge/pull/2021 (merged)  
**Balance continuation:** https://github.com/SubhenduMishra29/GridForge/pull/2022 (Draft)  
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

**The reconciled PR #1696 foundation is merged to main, but the agreed workbench is not complete or accepted as a whole. All remaining tasks stay open unless their own evidence supports closure.**

**2026-12-19 shell tranche update:**

**2026-12-19 contextual-toolbar tranche update:** canonical action definitions now drive a second persistent contextual toolbar. Toolbar actions dispatch through UIActionRouter, use router-provided enabled/checked state, and are filtered by active workspace. The current mapping includes core SLD editing/navigation/history actions and editor-scoped Control/Protection/Studies tools. SH-04 remains PARTIAL; no GUI acceptance is claimed. Latest PR head after this tranche: `6900782fd59038cf9f9309b1f77967fa33acc629`. persistent top-level navigation and project/revision/save-state chrome have been added to `MainWindow` and wired to the composition-owned `WorkspaceController` / `ProjectWorkspaceApplicationAdapter`. SLD, Control, Protection and Studies navigation have activation routes. Project, Libraries and Reports remain visible but disabled because independent canonical workspace definitions/activation routes are not yet implemented. This is source implementation only; no execution or GUI acceptance is claimed.** PR #1696 was re-fetched at the start of the 2026-12-19 Subhendu shell tranche as Open, Draft, mergeable, base main at 46c5917915b0abf9a179cbfcffca4ee8cb922022 and head 6aa848dd058cba3f0779512cb3c13949e9e8ee21. The shell implementation below has since advanced the PR head; the latest head is recorded in the tranche entry. The source/register commits remain on the Draft branch; no merge or issue closure is authorized.

## 2026-12-25 baseline migration

The 339-file PR #1696 foundation is now on main through reconciled PR #2021. The original branch head remains recoverable from `archive/pr-1696-pre-split-2026-12-25`. The active balance branch is `balance/engineering-workbench-continuation-2026-12-25`. This is an integration baseline only; it does not close the open engineering, visual, persistence or acceptance tasks below.

## Tranche 0 — Baseline, inventory and integration control
- [x] T0-01 Re-fetched PR #1696, current branch/main heads and integration PR #2021 for the 2026-12-25 migration; continue re-fetching before each later tranche.
- [x] T0-02 Recorded this tranche's disposition: PR #1696 work selectively carried into #2021; seven newer main commits retained; original #1696 closed as superseded; archive branch preserves its exact head. Continue this disposition discipline for later contributor PRs.
- [ ] T0-03 Reconcile relevant contributor branches and PRs selectively; avoid wholesale merges of divergent branches.
- [x] T0-04 Synchronized this register, Modification_Register.txt and Engineer_Journey_Functional_Traceability_Register.md for the 2026-12-25 baseline migration; continue for every material tranche.
- [ ] T0-05 Preserve Core → Application → UI boundaries; no Qt/scene objects in Core and no direct UI mutation of Core state.
- [ ] T0-06 Keep current instruction: source correction only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks until authorized.
- [x] T0-07 Merge gate was explicitly authorized; reconciled successor PR #2021 was merged to main. Original PR #1696 was closed as superseded after its complete changed-file set was preserved.



**2026-12-19 global command/equipment search tranche update:** extended the existing command palette to include searchable active-project equipment results sourced from `Application.read_network()`. Selecting a result validates the current project object, activates SLD, selects its exact equipment identity and reveals Explorer. SH-05 remains PARTIAL; no GUI acceptance is claimed.

**2026-12-24 SH-11 visual consistency update:** `ui/editors/sld/sld_editor.py` now resolves the canonical `StyleTokens` and uses the shared small/extra-small spacing tokens for the SLD editor header margins. The four-region splitter geometry and intentional zero-margin/zero-spacing root layout remain unchanged. This is source alignment only; SH-11 remains PARTIAL pending complete 57-image visual comparison and authorized GUI acceptance.

**2026-12-24 SH-11 Studies/Reports visual consistency update:** `ui/workspace/engineering_workspace_tabs.py` now resolves canonical `StyleTokens` and applies the shared margin/spacing scale across the Study Results, transient/archive results, comparison, execution catalog and engineering-report layouts. The outer workspace host's intentional zero-margin composition is preserved. This changes presentation density only; Application result/report ownership and selection behavior are unchanged. Source-only; SH-11 remains PARTIAL pending reference comparison and GUI acceptance.

**2026-12-24 SH-11 SLD contextual action-strip update:** `ui/canvas/graphics_view.py` now uses the shared StyleTokens and stylesheet for the transient selection toolbar instead of a widget-local hard-coded palette and spacing. The viewport overlay remains transient and selection-aware; action routing and SLD scene content are unchanged. Source-only; SH-11 remains PARTIAL pending 57-image comparison and authorized GUI acceptance.

**2026-12-24 SH-11 graphics typography update:** `ui/styling/presentation_style.py` now resolves graphics title, section, engineering and annotation font roles through the canonical StyleTokens. Added a micro-text token while preserving the existing default 13/11/9/8 pt rendering sizes, so theme typography overrides apply consistently to QGraphics labels. Source-only; SH-11 remains PARTIAL pending detailed reference comparison and authorized GUI acceptance.

**2026-12-24 — SH-11 reference-pack inventory review:** inspected all 57 image entries in Library artifact `57-images.zip` using contact sheets; SHA-256 deduplication confirms 54 unique references and exact duplicate pairs 29/30, 35/36 and 51/52. The unique references span SLD/network modelling, control/logic diagrams, protection coordination and relay settings, study plots, equipment/property views, workspaces and engineering reports. This establishes the visual reference inventory, not a completed pixel-level product comparison: per-reference mapping to current GridForge screens and authorized GUI acceptance remain open.

**2026-12-24 SH-11 engineering layout dimension update:** `StyleTokens` now owns minimum-width values for Tool Shelf/search, project-state label, Study inputs and Control Inspector/canvas. The corresponding UI consumers use the named values while retaining their existing effective dimensions and splitter ownership. Source-only; SH-11 remains PARTIAL pending reference-by-reference screen comparison and GUI acceptance.

**2026-12-24 SH-11 Protection/Results layout update:** added shared semantic height tokens for the Protection canvas, Study/transient charts, transient boundary table and commit-diagnostic list. Corrected `TopologyWorkspaceView` to resolve StyleTokens in its own constructor before applying tokenized margins and spacing. Existing dimensions and engineering behavior are preserved. Source-only; SH-11 remains PARTIAL pending detailed reference comparison and authorized GUI acceptance.

**2026-12-24 SH-11 Protection analytical plots:** TCC and Protection coordination plot minimum heights now resolve through shared StyleTokens; the existing 260 px and 280 px dimensions and plot behavior are unchanged. Source-only; detailed reference comparison and authorized GUI acceptance remain outstanding.

**2026-12-24 SH-11 Protection dialog/panel spacing:** the Protection Function Authoring dialog, dynamic form, ANSI catalogue, TCC and Coordination Results layouts now use the shared spacing tokens. Existing field order, focus order, command behavior and analytical content are unchanged. Source-only; reference comparison and authorized GUI acceptance remain outstanding.

**2026-12-24 SH-11 Transient Results layout:** the outer result view, signal selector, playback controls and event timeline header now use shared spacing tokens. Widget/focus order, playback timing and event behavior remain unchanged. Source-only; reference comparison and authorized GUI acceptance remain outstanding.

**2026-12-24 SH-11 Results/transient inventory disposition:** all nested Results/archive/comparison/catalogue/report layouts already use shared spacing tokens; the transient playback view's outer and three row layouts are now tokenized. The workspace host's zero margins are intentional. No further dimensions or stretch factors will be changed without screen-specific reference evidence. Reference mapping and GUI acceptance remain open.

**SH-11 reference-family matrix added:** `audit/SH11_REFERENCE_SCREEN_MATRIX.md` classifies all 54 unique images into five engineering screen families and maps each family to candidate GridForge source surfaces. This is not exact screen matching; individual-image review, discrepancy records and GUI acceptance remain open.

## SH-11 SLD reference-to-source pass — 2026-12-24
- [x] Reopen the original archive and correct the preliminary SLD family membership; direct SLD/network references now identified as ordinals 4, 6, 8, 13, 24, 26, 38, 44, 46 and 49.
- [x] Map reference families to SLDEditor, ToolShelf, Project/Equipment Explorer, Properties Inspector and Messages/diagnostics source surfaces.
- [x] Record discrepancy candidates before code changes in audit/SH11_REFERENCE_SCREEN_MATRIX.md.
- [x] Corrected SH11-SLD-SRC-01: ToolShelf.__init__ now resolves canonical StyleTokens before its first width-token access; later duplicate assignment removed. Source fetch-back confirms ordering; runtime verification remains deferred.
- [ ] Compare Explorer tree search versus Equipment Library search against the actual reference screen; no unified-search requirement is accepted yet.
- [ ] Capture and compare actual GridForge SLD/Inspector/Messages screens when GUI verification is authorized; source inventory is not GUI acceptance.
- **Status:** reference mapping/source inventory advanced; SH-11 remains PARTIAL. Tool Shelf source defect SH11-SLD-SRC-01 was corrected in the subsequent source pass. The current Explorer/Inspector reconciliation found no additional source defect warranting a speculative code change.

## Tranche 1 — Shared commercial application shell
- [ ] SH-01 Complete persistent application chrome showing project identity, revision, dirty/save state and active workspace. **PARTIAL — SOURCE CORRECTION (2026-12-24):** `main.py::_refresh_status` now reads the authoritative `Application.revision` (`ProjectRevision`) and formats model/topology/presentation counters plus persisted-save generation; it no longer looks for revision fields on `ProjectContext` (which intentionally contains identity/name/path only). `MainWindow.refresh_engineering_chrome` now displays an abbreviated project ID alongside the project name and exposes the full ID in tooltip and accessible description. Dirty state remains sourced from `ProjectWorkspaceApplicationAdapter.is_dirty`; active workspace remains sourced from `WorkspaceController`. Remaining: confirm whether revision display needs separate instrumentation/protection freshness counters; exercise project creation/open/save/save-as/dirty transitions and active workspace updates interactively. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- [ ] SH-02 Complete persistent top navigation: Project, SLD, Control, Protection, Studies, Libraries, Reports. **PARTIAL — SOURCE RECONCILIATION (2026-12-23):** all seven entries have composition-owned activation routes. SLD, Control, Protection, Studies and Libraries activate canonical `WorkspaceController` definitions; Project is a focused surface alias into the SLD Explorer; Reports is a focused surface alias into the Study Results/Reports view. The older statement that Project/Libraries/Reports are disabled is stale and corrected here. Remaining: decide whether Project and Reports require independent workspace definitions or remain intentional aliases; complete full journey and visual acceptance.
- [ ] SH-03 Ensure navigation switches workspaces within one application shell, not disconnected mini-apps or duplicate shells. **PARTIAL — SOURCE RECONCILIATION (2026-12-23):** all seven navigation destinations remain inside the single MainWindow/ShellPlugin composition. Libraries is a canonical Library workspace; Project and Reports are explicit aliases into the canonical SLD and Study workspaces respectively, not separate shells. Remaining: decide whether these aliases meet the final product navigation contract and verify all routes interactively.
- [ ] SH-04 Complete contextual toolbar/action routing for each workspace using canonical action definitions. **PARTIAL — SOURCE CORRECTIONS (2026-12-24):** added shared project undo/redo, editor maximize and Explorer/Inspector/Messages/Tool Settings visibility actions to SLD, Control, Protection and Studies contextual toolbars; retained workspace-scoped canonical tool actions. The composition-root observer refreshes contextual, Menu and primary Toolbar projections on EngineeringContext, region-visibility and Controller-history changes. Tool action checked state now reflects the active editor-scoped tool; successful Control/Protection/Study tool activation mirrors the runtime-selected tool into EngineeringContext so all action surfaces show the same state. Source inventory confirms the toolbar tool set is composed from runtime SLD ToolManager IDs, ControlWorkspace definitions, ProtectionInteractionController definitions and StudyToolRuntime definitions; PluginRegistry/PluginManager do not provide an independent tool-definition registration path. Remaining: interactive checks of action availability, checked state, focus and dispatch across selection/tool/project/workspace transitions, plus verification if a future plugin-contributed tool API is introduced. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- [ ] SH-05 Implement global command/equipment search with actionable results and correct workspace routing. **PARTIAL —** the existing Ctrl+K command palette now searches the active project's Application network read model as well as canonical actions/tools. Equipment results route to SLD, validate the current identity, select the exact equipment ID and reveal Explorer. Remaining: broader cross-workspace object search, result freshness/ambiguity handling and GUI acceptance.
- [ ] SH-06 Complete shared project/document switching and active-project scoping for all workspace services and diagnostics. **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-23):** shared ingress and UI projection teardown now retain exact subscription/projection ownership, compensate partial acquisition, suppress queued delivery during teardown, and retry failed cleanup without repeating successful releases. Project-scoped consumers (Control, Study/Reports, Protection, Selection, Validation/Messages, Explorer and SLD projections) enforce exact active project ID and activation-generation provenance at their relevant mutation/refresh boundaries. Direct Application-event consumers reconciled include LibraryWorkspaceView, SLD layer manager, SLDController, ProtectionWorkspace, StatusPlugin, CT secondary-channel editor, PT/CVT secondary-circuit panel and MotorTelemetryDashboard; each retains exact callback/event-bus ownership for partial acquisition compensation and/or retryable teardown. Motor telemetry shutdown is ordered before widget close. The separate ToolEventBus remains a distinct UI-tool event domain, not a second ApplicationEventBus. Application._publish_semantic_events() now requires a valid active project ID and positive activation generation, rejects foreign/stale ApplicationResult provenance, and uses the canonical merged scope for CT transient-model and instrumentation-wiring event validation. StudyService queued/started/terminal lifecycle events and ProjectLoaded/ProjectSaved/ProjectClosed producers were source-audited as carrying the relevant project/generation identity; ProjectClosed intentionally references the closing activation. Library, CT, PT/CVT and shared-ingress residual corrections were committed directly to #1696; no Panda branch is required. **Remaining (acceptance only):** execute injected register-then-raise and unsubscribe-failure retry cases; verify project close/open/switch, document-switch and worker-queue drain journeys when verification is authorized. The source producer inventory is complete: Application-owned semantic/model/topology/SLD/Control/Protection/measurement/validation and project lifecycle/Study Case producers were reconciled; StudyService queued/started/terminal producers carry project ID and activation generation; plugin source contains no ApplicationEventBus publishers (MotorTelemetryDashboard is a subscriber); `ui/tools/tool_dispatcher.py` remains on the separate ToolEventBus. Two Protection event paths that could emit a missing project ID have been corrected to publish only when the same valid active project activation still owns the result. Source-only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. Keep #1696 Draft; SH-06 is not runtime-accepted.
 Asynchronous completion fencing also reconciled: StudyProjection captures event project/generation and rechecks after terminal result reads and before cache mutation; live results must match that activation. PropertiesPanelWidget captures the original Application/controller plus project/generation/document scope for DraftNetwork commit futures, suppresses stale completions from a rebound Inspector, and asks the original Application to reject/finalize stale success so its commit guard is released. Application worker and semantic publication scope guards remain authoritative.
- Legacy composition-root `main.py` DraftNetwork commit polling now captures `(project_id, activation_generation, document_id)` at submission, suppresses worker errors and successful UI status updates after the activation/document changes, and still calls the canonical Application completion path so stale success is rejected and the Application commit guard is released.
 Study scheduler shutdown is retryable across `wait=False` → `wait=True`, direct execution is fenced after shutdown, and StudyProjection detaches panel callbacks with retryable disposal steps.
- `StudyCaseController` now assigns a unique per-submission token to each active Study Case scope. Duplicate runs are rejected without overwriting the original cancellation owner; failed submission releases only its own reservation; a late completion callback can remove only the exact run token it created. Cancellation continues to use the project ID and activation generation captured for that execution.

- `UIUpdateBoundary` now serializes ingress/delivery against disposal, rejects new direct and queued ingress once teardown begins, and suppresses already-queued callbacks before they enter `UIProjectionCoordinator`. Suppressed envelopes decrement `pending_count` and increment a separate `dropped_count` rather than being reported as delivered. Subscription rollback/unsubscription and projection disposal remain retryable; the lifecycle lock is re-entrant to permit synchronous event-bus callbacks without deadlocking the boundary.
- Queued Qt event envelopes now carry unique IDs and are tracked until delivery. Disposal drains envelopes that have not reached the UI thread, decrements their pending count, records them as dropped, and makes any late Qt callback a no-op so it cannot double-decrement metrics or enter a disposed projection.
- Public direct `handle()` calls now use the same re-entrant lifecycle gate as queued delivery, closing the direct-call race with coordinator disposal.

- `UIProjectionCoordinator` now serializes event fan-out, registration and disposal under a re-entrant lifecycle lock. Disposal attempts each projection independently, removes successful owners immediately, and retains only failed owners for a retry; event fan-out is fenced throughout teardown.
- Projection teardown now isolates `BaseException` failures as well as ordinary exceptions, continues attempting sibling projection owners, and raises a `BaseExceptionGroup` containing the failed owners; successfully disposed projections are removed immediately, leaving only failed owners for retry.
- Composition-root `_run_cleanup_queue()` now persists a per-owner completion marker after all operations succeed. Repeated shell shutdown/startup-cleanup calls therefore return without reseeding and re-running already-completed disposals; failed operations alone remain queued for retry.

- `ControlUpdateCoordinator` now has an explicit disposed state: late `refresh()` and `refresh_current()` calls are ignored, disposal is idempotent, and the coordinator releases both its canvas and Application references. This prevents post-disposal workspace callbacks from reaching a released Control canvas.

- [ ] SH-07 Complete shared selection/navigation contracts; reject ambiguous or foreign-project identities. **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-23):** one `DiagnosticNavigationRouter` now fences workspace activation and route execution against exact project ID/activation generation for SLD, Control and Protection. Messages mirrors current structured Control cycle diagnostics and Protection relay/dependency/durable-outcome diagnostics, and routes them through the owning workspace resolver and canonical discipline selection/Inspector path; SLD validation deep links retain exact document provenance and the SLD-only selection allowlist. Protection dependency targets carry exact element, relay, ANSI function and diagnostic evidence and are re-read before selection; durable outcomes are re-read from their exact originating cycle. Control targets are revalidated against the current cycle and Control runtime generation. Keyboard item activation and accessible names/descriptions/focus are source-wired across Messages, Control and Protection. **Still open:** interactive cross-workspace engineer journeys, keyboard-only traversal and screen-reader acceptance; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
- [x] SH-08 Complete persistent Diagnostics/Messages access, severity, source attribution and navigation. **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-23):** The composition root retains Messages in the shared engineering Diagnostics region and binds a second Messages surface for Libraries; both use the same project-scoped MessagesPanel implementation. ValidationProjection remains project/activation scoped and fail-closed. MessagesPanel now provides text search across message/source/object/code, severity and stream filters, dynamically populated source filtering, visible/total counts, and bounded in-session event, routed-diagnostic and legacy-target retention. Item metadata exposes normalized severity, stream, source/subsystem, object identity and diagnostic code while preserving canonical SLD/Control/Protection navigation targets. Retention is deliberately project-activation scoped and bounded in memory; no disk-backed audit archive is claimed. **Acceptance still open:** exercise visibility and filtering across workspaces, verify retention/reset behavior during project transitions, and complete keyboard-only/screen-reader and diagnostic-navigation journeys. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- [x] SH-09 Complete explicit SAVE / DISCARD / CANCEL behavior for dirty project/workspace transitions, failed saves and cancelled transitions. **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-23):** The adapter and Application enforce explicit decisions for dirty project/workspace transitions; CANCEL and Save-As cancellation return before outgoing-project mutation; SAVE persists the project/workspace collection before transition and aborts if save/revalidation fails; DISCARD is handled at the Application lifecycle boundary. ProjectWorkspaceLifecycle snapshots project/document/view/workspace identity, dirty-document markers, focused Area and maximized Area. Rollback now restores both populated and empty focus/maximize states; WorkspaceRealizer and WorkspaceController use the same exact restoration boundary. **Acceptance still open:** injected save/activation/rollback failures, Save/Save-As cancellation journeys, discard/reopen persistence and interactive transition acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- [x] SH-10 Complete keyboard navigation, focus order, accessible names, shortcuts and non-mouse operation. **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-24):** completed source-level dialog and dynamic-control inventory across the 96 changed UI Python modules plus `main.py`; completed accessible dialog, SLD Inspector and Studies/Results dynamic-control corrections; audited the ToolDefinition → action catalog → UIActionRouter → MenuPlugin and GraphicsView shortcut path; reserved G/Ctrl+G/O; removed the duplicate tool Delete shortcut so canonical Delete owns that key; added normalized runtime menu collision rejection and SLD canvas shortcut preflight. **Master audit:** GF-MASTER-0146. **Acceptance still open:** end-to-end keyboard-only engineer journeys, screen-reader announcement/reading-order verification, native file-dialog focus behavior and dynamic third-party plugin runtime collision/context behavior. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- [ ] SH-11 Complete visual hierarchy, spacing, typography, status indicators and consistent panel/tool behavior against accepted reference pack without copying third-party branding.
  - **Source progress (2026-12-24): PARTIAL — ACCEPTANCE DEFERRED; master finding GF-MASTER-0148.** Added shared typography/spacing/control-height tokens; applied tokenized hierarchy and density in the shared stylesheet; bound ToolShelf layout spacing to active tokens; added explicit project saved/dirty/inactive chrome styling and StatusPlugin project/validation semantic visual states. Source follow-through (2026-12-24): `ui/panels/messages_panel.py`, `ui/panels/default_panels.py` and `ui/panels/study_cases_panel.py` now resolve the canonical StyleTokens for Messages, Project Explorer, Equipment Library, Properties Inspector and Study Case authoring layout margins/spacing. `ui/protection/protection_workspace.py` now applies shared token spacing to the Protection Inspector control rhythm and ANSI settings form. `ui/control/control_workspace.py` and `ui/control/control_toolbar.py` now use the same spacing scale for Control scheduler/navigation rows and toolbar density; the existing `panelTitle` role continues to use the shared stylesheet. Remaining: inspect all 57 references at useful detail, complete panel-by-panel source reconciliation, and perform GUI acceptance when authorized. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.
- [ ] SH-12 Ensure workspace activation/deactivation, project replacement and disposal do not leak timers, subscriptions, stale selection or project-scoped services. **PARTIAL — SOURCE CORRECTION (2026-12-25):** `ProjectLifecycleService.dispose()` now idempotently releases lifecycle-owned Application callback references and project/network/presentation references; disposed-state guards prevent reactivation/rebinding; `Application.shutdown()` invokes disposal after executor teardown even when an earlier shutdown stage raises. Focused idempotence, shutdown-failure and ownership acceptance remains open; no tests or runtime checks were run.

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
  **SOURCE HARDENING (2026-12-25):** `SLDEndpointResolver` rejects malformed/non-finite scene anchors and preserves scene-space coordinates without viewport scaling. Full snap candidate selection and interactive zoom-independence acceptance remain open.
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
- [ ] SLD-14 Complete explicit intermediate conductor/series-node identity and terminal incidence for stacked CT/PT/CVT insertion. **SOURCE PROJECTION PRESENT — INTEGRATION ACCEPTANCE OPEN (2026-12-25):** the phase-domain builder materializes CT P1/P2 terminal nodes, one deterministic intermediate primary segment per CT and explicit continuity incidences; PT/CVT primary terminals remain independent shunt nodes. Complete insertion lifecycle, rollback, deletion, undo/redo, save/reopen and acceptance remain open. See `audit/SLD_CT_PRIMARY_ORIENTATION_MATRIX.md`.
- [ ] SLD-15 Complete multiple instruments on one feeder, including deterministic lineage, adjacency and insertion order.
- [ ] SLD-16-EARTH Complete PT/CVT phase-neutral-earth attachment and explicit primary/secondary conductor arrangements; do not infer grounding, neutral or impedance. **PARTIAL — PHASE/NEUTRAL AND SECONDARY ROUTING PRESENT; PRIMARY EARTH ENDPOINT BLOCKED (2026-12-25):** PT/CVT insertion retains two distinct canonical primary endpoints and explicit PHASE_TO_PHASE / PHASE_TO_NEUTRAL roles with A/B/C/N conductor evidence; secondary circuits retain distinct terminals, routes, fused-leg identity and secondary-to-PE accessory. Primary PHASE_TO_EARTH remains fail-closed because no equipment-owned local-earth endpoint/binding exists; generic EARTH_NODE/EARTH_REFERENCE, BOND, GROUND_ELECTRODE or EARTH_RETURN cannot substitute for it. Implement typed local-earth identity, dedicated primary binding, impedance/commissioning provenance, topology snapshot/projection, schema migration and composite lifecycle/undo. See `audit/SLD16_EARTH_DOMAIN_ENDPOINT_CONTRACT_AUDIT_2026-12-25.md` and `audit/SLD16_PRIMARY_EARTH_ENDPOINT_CONTRACT.md`; coordinate physical return/bonding semantics with `audit/SLD18_EARTH_NEUTRAL_TOPOLOGY_CONTRACT.md`.
- [ ] SLD-17 Complete PT/CVT shunt primary electrical projection and secondary instrumentation circuits.
- [ ] SLD-18 Complete explicit grounding/bonding variants and earth/neutral return topology with declared terminals and impedances. **PARTIAL — SOURCE CONTRACT AUDITED; ATOMIC APPLICATION LIFECYCLE IMPLEMENTED IN FOLLOW-UP (2026-12-25):** preserve distinct local EARTH_NODE and numerical EARTH_REFERENCE; typed electrode/bond/return edges and separate declared impedances. This first tranche implements only the aggregate lifecycle operation against the existing project-scoped Network graph; the six design recommendations remain subject to engineering-owner approval in `audit/SLD18_EARTH_NEUTRAL_TOPOLOGY_CONTRACT.md`. This tranche adds Core atomic replacement of one local earth node plus its exact dependent connection set, reversible Application create/update/delete command, transaction compensation, public command export and the project/activation/topology-fenced Application entry point. Full candidate graph validation precedes mutation; stale/incomplete snapshots fail closed; no implicit cascade or inferred paths. Dedicated earth commissioning evidence, connectivity schema evolution/migration, solver qualification and SLD-16 PT/CVT consumer integration remain open. Preserve the phase-to-earth guard until provider/consumer contracts are reconciled.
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
- [ ] REP-01 Complete unified Reports workspace and report catalog. **PARTIAL — SOURCE:** Application-owned immutable SLD, Control, Protection and live/archive Studies reports; project-persisted report snapshots; unified catalog with project/activation/source revision and section status. REP-03C adds discipline/source filters, free-text search and exact Study source navigation through the existing Execution Catalog. Remaining: interactive catalog/filter/navigation acceptance.
- [ ] REP-02 Complete report generation for SLD, Control, Protection and Studies. **PARTIAL — SOURCE:** four immutable Application report builders and deterministic package facade; session catalog and unified Reports UI; automatic Control/Protection cycle publication; schema-v12 durable report-document persistence, schema-11-to-12 migration, historical activation/revision preservation, lifecycle restore/rollback and project save integration. REP-03C adds package schema-v2 reproducibility lineage. Remaining: interactive engineer acceptance.
- [ ] REP-03 Complete comparison, diagnostics, provenance and revision/evidence traceability in reports. **PARTIAL — SOURCE:** live/archive Execution Catalog preserves evidence eligibility/refusal reasons separately from archive integrity. Engineering Reports catalog records discipline, source identity, project, activation, source revision and section status. REP-03C adds per-document SHA-256 lineage, exact Study execution UUIDs, archived record IDs, saved_at timestamps, integrity and evidence-eligibility metadata. Remaining: cross-discipline comparison/diagnostic aggregation and end-to-end acceptance.
- [ ] REP-04 Complete report export, archive linkage and reproducibility. **PARTIAL — SOURCE:** existing Execution Catalog retains Application-backed live/archive JSON/CSV export; Engineering Reports catalog supports single-document JSON and complete four-discipline package JSON export. REP-03B persists report documents through ProjectPersistenceService; REP-03C package v2 includes canonical document hashes and exact Study archive lineage references without duplicating StudyResultArchive. Remaining: byte-for-byte reproducibility and archive-link acceptance.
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


### Workspace transition rollback — selective Panda #1936 reconciliation (2026-12-19)
- Reconciled the workspace transition/identity contribution against the current preference-aware #1696 sources. The editor-host transactional preparation and active-identity invalidation logic was already present; no duplicate replacement was made there.
- Added a shared WorkspaceController realization/commit boundary for activate, activate_default, apply_layout and reset. A manager commit failure now restores the prior realized layout/workspace, persisted presentation preferences, focused Area and maximized Area.
- Hardened WorkspaceRealizer failure recovery: restore focus/maximize state, clear metadata when the host cannot be restored, and always clear metadata after explicit deactivation even if host teardown raises.
- Consolidated canonical visible-region resolution for main-Area activation and focus_area.
- **Disposition: SOURCE RECONCILED — VERIFICATION REQUIRED.** Fetch-back only; no tests/imports/compile/CI/startup/runtime/GUI checks were run. SH-06 remains PARTIAL.

### SH-06 follow-up — direct PluginRegistry cleanup-pending guards (2026-12-19)
- Panda #1936 identified a direct-registry bypass: PluginManager already tracked failed-initialization compensation and retried it, but callers reaching PluginRegistry.initialize/unregister directly could bypass the manager-level cleanup-pending policy.
- Added fail-closed guards at the registry boundary. A cleanup-pending plugin cannot be initialized or unregistered until its compensating cleanup succeeds. Existing PluginManager retry and PluginStateStore state were already present on #1696 and were retained.
- **Disposition: SOURCE RECONCILED — VERIFICATION REQUIRED.** Static fetch-back only; no tests/imports/compile/CI/startup/runtime/GUI checks were run. SH-06 remains PARTIAL.

### Panda #1936 selective reconciliation — inactive SLD document replacement (2026-12-19)
- PR #1936 remains a separate open PR against root `main`; its 31-file/98-commit branch is not copied wholesale into the engineering-workbench line.
- Re-audit confirmed that explicit clean-project CANCEL handling, SLD asynchronous Future/UI-thread completion, manager-owned document dirty-state preservation, inactive logical document/view identity, and WorkspaceRealizer rollback metadata clearing are already present on the latest engineering-workbench base.
- One remaining defect was found: `ProjectWorkspaceApplicationAdapter.replace_document()` unconditionally redirected Application.presentation and its presentation bridge when replacing an inactive SLD document. It now does so only when the replacement identity is the active document; rollback restores presentation ownership only if it was changed. Added focused regression source.
- PR #1936's proposed GF-MASTER-0123/0124 identifiers conflict with existing Control diagnostic navigation and CTL-11 cancellation architecture findings on this base. No conflicting rows imported. Added GF-MASTER-0125.
- Master CSV integrity corrected: 124 unique IDs before this update; 125 unique IDs afterward, no duplicates, highest GF-MASTER-0125. Metadata count updated.
- Source/test fetch-back only; tests, imports, compilation, CI/workflows, startup, runtime and GUI checks were not run. SH-06 remains PARTIAL.



## SH-06 — shared event delivery and Library subscription lifecycle closeout (2026-12-23)

**Implementation disposition: SOURCE-RECONCILED — VERIFICATION REQUIRED.** Canonical implementation was completed directly on PR #1696; no Panda branch or contributor availability is required.

- Shared ingress: `UIUpdateBoundary` retains subscription ownership when acquisition rollback fails. `UIProjectionCoordinator` now enters a non-delivering teardown state, releases each projection only after successful disposal, and retains failed projection owners for a later `dispose()` retry. Queued deliveries arriving during teardown are drained without refreshing projections.
- Library: `LibraryWorkspaceView` records each attempted event subscription before acquisition, compensates partial construction, exposes explicit retryable `dispose()`, retains only failed unsubscriptions, and uses a non-throwing Qt destruction fallback. `LibraryEditor.dispose_editor()` owns that release. The composition-root presentation cleanup unregisters the Library editor before Application shutdown; failed unregistration leaves the editor registered for the existing cleanup retry queue.
- Remaining direct Application-event consumers reconciled: SLD layer manager, SLDController, ProtectionWorkspace and StatusPlugin now record attempted subscriptions before acquisition so constructor rollback can compensate a late subscribe failure. Their existing disposal paths retain failed unsubscriptions for retry. MotorTelemetryDashboard now has explicit retryable disposal, acquisition rollback, and a composition-root shutdown operation ahead of widget close.
- Consumer audit: Control, SLD, Protection, Study/Reports, Selection, Validation, Element Explorer, Project Hierarchy and diagnostic projections are routed through the canonical UI projection ingress or their existing project-scoped coordinators. Direct subscribers in CT secondary-channel and PT/CVT wiring editors retain exact callback/application references until unsubscription succeeds. The separate ToolEventBus in tool dispatch remains a distinct UI-tool event domain and is not misrepresented as an ApplicationEventBus consumer.
- Project activation provenance remains enforced at the consumer boundary for queued Control, Protection, Study, SLD, Status and motor telemetry deliveries; Library inventory refresh reads the currently active Application model rather than applying event payload data as a model snapshot.
- No duplicate event bus, second projection authority, Core dependency on Qt, or Panda wholesale merge was introduced.

**Acceptance boundary:** authored regression coverage is present in the repository but was not executed in this tranche. Tests, imports, compilation, CI/workflows, startup, runtime, GUI and numerical checks were not run. Live project-switch/close/open, worker-thread queue draining, injected partial-subscription rollback and forced-unsubscribe retry acceptance remain verification gates. SH-06 is source-reconciled, not runtime-accepted; keep PR #1696 Draft/open and do not merge to `main`.


### SH-06 closeout follow-up — queued completion teardown fence (2026-12-23)
- Final fetch-back audit added a guard to the Library queued refresh consumer so a refresh already in Qt's queue cannot run after disposal begins.
- Motor telemetry now marks itself disposed only after subscription release succeeds and ignores already-queued StudyCompleted deliveries after successful disposal. Shutdown explicitly invokes dashboard disposal through the retry queue before requesting widget close.
- This follow-up is source-only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. Runtime acceptance remains pending.


### SH-07 follow-up — exact project-scoped selection and Explorer navigation (2026-12-23)
- `SelectionProjectionCoordinator` now observes the live project ID/activation-generation pair independently of event delivery. On first attachment or any activation change it clears only SLD-owned transient selection domains and the prior Inspector projection, preventing an old unqualified object ID from being re-resolved against a replacement project.
- Project-owned Application events are accepted only with an exact nonblank string project ID and positive, non-boolean integer activation generation matching the live activation. Missing, malformed, coercible or foreign-project metadata fails closed.
- Selected draft equipment, Core equipment and Protection relay identities now require exactly one matching read-model record; duplicate IDs are treated as ambiguous and are not projected.
- Element List and Project Hierarchy now apply strict event provenance and active-project scope checks. Both suppress duplicate/invalid equipment IDs rather than exposing ambiguous clickable rows.
- **Status: PARTIAL — SOURCE.** This closes identified stale/ambiguous selection paths only. Shared navigation across all Explorer/List/Inspector/SLD/Control/Protection surfaces, document-level selection identity, diagnostic deep links, keyboard navigation and interactive engineer-journey acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-08 follow-up — Diagnostics/Messages provenance and severity (2026-12-23)
- `ValidationProjection` now observes the active project ID/activation-generation pair and clears outgoing diagnostics as soon as that live scope changes. ValidationChanged and ProjectLoaded notifications require exact nonblank project identity and positive, non-boolean integer generation; stale, missing, malformed and foreign-project events fail closed.
- Validation rows now identify their source as Application Validation while preserving severity, diagnostic code, typed target identity and the existing fail-closed SLD navigation target contract. Optional result project/generation provenance is checked when present before publication.
- Application event messages normalize severity and append explicit source/producer/subsystem/service, command ID, correlation ID and causation ID only when those fields are actually supplied by the event payload/contract.
- MessagesPanel item data now exposes normalized severity and stream kind (validation, event, targeted diagnostic) to support accessible downstream filtering and navigation without parsing display strings. Targeted diagnostics without an authored severity remain UNSPECIFIED.
- **Status: PARTIAL — SOURCE.** Persistent panel visibility/retention policy, user filtering/search, richer per-diagnostic source attribution, complete cross-workspace diagnostic navigation and interactive acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-09 follow-up — exact project-workspace rollback presentation state (2026-12-23)
- ProjectWorkspaceLifecycle transition snapshots now capture the realized workspace's focused Area and maximized Area in addition to project/document/view/workspace identity and the manager-owned dirty-document set.
- Rollback reconstructs the exact manager-owned dirty projection by clearing dirty markers for restored documents and reapplying only the captured dirty-document IDs. This preserves non-Document.modified reasons such as document ordering.
- After restoring the prior workspace and layout, rollback independently attempts to restore focus and Area maximization. Missing maximize capability is reported as a rollback failure rather than silently claiming presentation restoration.
- The existing adapter SAVE/DISCARD/CANCEL path was source-audited: CANCEL and Save-As cancellation return before transition guards/configuration; SAVE persists the project/workspace collection before transition; failed save propagates before outgoing project mutation; DISCARD is delegated to the Application transition boundary. This PR does not claim runtime acceptance of those paths.
- **Status: PARTIAL — SOURCE.** Full failure-injection coverage, Save/Save-As cancellation GUI journeys, discard/reopen persistence checks, and transition rollback acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-23 — integration-wide source reconciliation checkpoint
- Current #1696 head after main-ancestry and LIB-05B reconciliation: `0f3fa8a189cda81e84e4361bda380c8fa074eef1`; PR remains Open/Draft against `main`, GitHub reports 311 changed files and mergeable=true, and compare reports 0 commits behind main. LIB-05B PR #1956 is merged into #1696; original Madhuri PR #1945 remains open/Draft on its stale base and is not to be merged wholesale. The two main-only plugin lifecycle commits (#1938/#1946) were selectively reconciled and main ancestry was added to the feature branch by a two-parent merge commit. This updates the feature branch only; #1696 has not been merged to main. PR #1956 added the unified live/archive Reports Execution Catalog and merged at `0f3fa8a189cda81e84e4361bda380c8fa074eef1`. The branch remains a broad cross-domain integration baseline, not an SLD-only diff; maintain one authoritative implementation path and reconcile contributor PRs by changed-file overlap and exact source comparison.
- Corrected stale SH-02/SH-03 status: main.py routes all seven chrome entries; Libraries uses a canonical Library workspace, Project focuses the SLD Explorer, and Reports focuses the Study Results view inside the Study workspace. Project and Reports remain aliases rather than independent workspace definitions.
- Studies source audit found a writer/reader contract mismatch: StudyExecutionManifest writer emits case_revision and case_fingerprint, while strict archive schema-10 reader originally rejected those fields. Corrected in the current tranche by versioning the archive format to schema 11 and accepting both exact historical schema-10 manifest shapes while requiring both Study Case provenance fields for schema 11.
- Current source implementation remains distinct from acceptance: provider resolution is recorded when a Study execution actually creates provider-backed solver instances; built-in paths can explicitly report not_reported. Full provider selection, composition/replay policy, archive round-trip and GUI/engineering acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### 2026-12-23 — Study transient comparison evidence-eligibility parity
- Corrected the shared Application comparison path so both live and archived transient Study results must satisfy their canonical `evidence_eligible` read-model contract. Archived transient records with missing/invalid manifest or Study Case provenance, discarded status metadata or stale-draft metadata are rejected even when their archive checksum is valid.
- Reconciled stale STD-012/STD-013 facility notes: generic comparison already applied completion, evidence eligibility and archive-integrity gates; JSON/CSV export already carries freshness, evidence-eligibility and reasons when supplied by canonical read models.
- Acceptance remains open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### 2026-12-23 — main-side plugin lifecycle reconciliation into #1696
- Reconciled the two main-only commits after #1696's merge base: PR #1938 observer-failure isolation and PR #1946 retryable cleanup/dependency preflight. Current main-only diff was limited to `ui/plugins/plugin_manager.py` plus `Modification_Register.txt`.
- The first reconciliation pass temporarily preserved the branch's state-store cleanup flag. The subsequent single-owner alignment below supersedes that intermediate design and adopts main's `PluginManager._cleanup_pending` authority; the dependency and retry safeguards remain.
- Adopted main's sanitized `event_sink_errors` diagnostics; the superseded `event_observer_failures` API is removed with the corresponding later test-source migration. Observer failures remain non-authoritative and cannot interrupt lifecycle compensation.
- Source-only reconciliation; no tests, imports, compilation, CI/workflows, startup, runtime or GUI checks were run. Main ancestry reconciliation is complete at merge commit `1b8d8499ab2ec4bbf1c7ab3f93b24dca34d5b993` (main parent `a700b8eb8cafc039aa4f492c383262d1cf0e6f9d`); compare now reports zero commits behind. No merge of #1696 to main.


### 2026-12-23 — canonical plugin cleanup ownership aligned with main
- The earlier SH-06/Panda-derived implementation placed `cleanup_pending` in `PluginStateStore`; main's reconciled PR #1946 deliberately places this compensation obligation in `PluginManager._cleanup_pending`, separate from canonical registered/enabled/initialized runtime state. The two authorities must not coexist.
- This correction aligns #1696 with main: `PluginStateStore` again records only canonical plugin runtime facts; `PluginManager` owns retryable failed-initialization cleanup obligations and exposes `cleanup_pending_ids`. The main dependency guards, disable preflight, retry-before-disable/unload and observer diagnostics are retained.
- The previous branch-specific `cleanup_pending_plugin_ids` / `event_observer_failures` API and tests referencing PluginStateStore cleanup state are superseded. Regression-source reconciliation is deferred under the current instruction to update tests later; no tests were run or edited.
- This is a source-ownership correction, not plugin lifecycle acceptance. Fault-injection, dependency ordering, repeated cleanup failure/retry, observer failure and shutdown/unload acceptance remain open.


### LIB-05B catalog navigation correction (2026-12-23)
- The catalog's final column is named **Source Record ID**, not Execution ID. The live source key is the Study Case/result key currently exposed by the Application read model; the archive source key is the unique archive record ID. The catalog does not invent a separate live run ID that the current StudyResult contract does not expose.
- Double-click navigation now clears only the destination page's presentation filters before locating the exact source record, and clears prior multi-selection before opening a live result. This ensures stale/ineligible results visible in the catalog remain reachable even if the separate Results/Archive page had filters hiding them.


### LIB-05B contribution disposition — 2026-12-23
- Madhuri PR #1945 (`madhuri/lib-05b-reports-20261223`) contains a useful Reports Execution Catalog implementation but is based on an older #1696 head and GitHub reports it non-mergeable. Its six changed files overlap current Reports navigation and result projections. The catalog source was selectively ported and corrected onto the latest #1696 head; do not merge the stale fork branch wholesale. Keep the contributor PR open pending source reconciliation/closure decision; interactive acceptance remains open.

- Catalog selection/export resolution also revalidates active project identity: live results must match both project ID and activation generation; archived records must match the active project ID while retaining historical generation provenance. A stale catalog row refreshes rather than opening/exporting a foreign-project record.


### 2026-12-23 — shared editor identity and alias routing reconciliation
- Corrected `ui/control/control_surface_host.py` so one canonical editor-alias table resolves SLD, Control, Protection, Study/Reports and Library/Libraries identifiers for activation, region visibility reads/writes/toggles, region-widget injection and required-region validation.
- Before this correction, activation accepted the `reports` alias but the region APIs did not, while each operation maintained its own duplicated mapping. Reports remains a presentation/navigation alias of the Study editor; no second Study/Reports editor, Study Case store or result identity authority is introduced.
- This is a source-level integration correction. It does not close SH-10 or establish complete workbench acceptance. Cross-workspace region operations, persisted layout behavior and GUI focus/keyboard acceptance remain pending. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-23 — workspace preference persistence inventory correction
- Re-audited ui/workspace/workspace_preference_store.py, workspace_controller.py, workspace_realizer.py and main.py. Per-workspace QSettings persistence for region visibility and splitter sizes is already wired into the composition root; the prior Workbench Facility Register label WB-009 NOT IMPLEMENTED was stale.
- WB-009 is now recorded as PARTIALLY IMPLEMENTED; interactive persistence/restore, cross-window sizing and reset acceptance remain outstanding. No new preference authority or project-package data was introduced.
- SH-10 accessibility remains partial. No tests, imports, compilation, CI/workflows, startup, runtime or GUI checks were run.


### 2026-12-23 — shared editor identity and alias routing reconciliation
- Corrected `ui/control/control_surface_host.py` so one canonical editor-alias table resolves SLD, Control, Protection, Study/Reports and Library/Libraries identifiers for activation, region visibility reads/writes/toggles, region-widget injection and required-region validation.
- Before this correction, activation accepted the `reports` alias but the region APIs did not, while each operation maintained its own duplicated mapping. Reports remains a presentation/navigation alias of the Study editor; no second Study/Reports editor, Study Case store or result identity authority is introduced.
- This is a source-level integration correction. It does not close SH-10 or establish complete workbench acceptance. Cross-workspace region operations, persisted layout behavior and GUI focus/keyboard acceptance remain pending. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-23 — workspace preference persistence inventory correction
- Re-audited ui/workspace/workspace_preference_store.py, workspace_controller.py, workspace_realizer.py and main.py. Per-workspace QSettings persistence for region visibility and splitter sizes is already wired into the composition root; the prior Workbench Facility Register label WB-009 NOT IMPLEMENTED was stale.
- WB-009 is now recorded as PARTIALLY IMPLEMENTED; interactive persistence/restore, cross-window sizing and reset acceptance remain outstanding. No new preference authority or project-package data was introduced.
- SH-10 accessibility remains partial. No tests, imports, compilation, CI/workflows, startup, runtime or GUI checks were run.


### 2026-12-23 — cross-editor region visibility and live preference persistence
- Corrected the shared ControlSurfaceHost region visibility route. SLD and Libraries use their editor-owned visibility methods; Control, Protection and Study now use the same host-level fallback over their canonical Region widgets, with structural-region guards and workspace_preferences_changed emission so WorkspaceController persists user changes immediately.
- LibraryEditor now emits region_visibility_changed for actual user visibility changes and workspace_preferences_changed when its body splitter moves. This brings Libraries into the same live preference-persistence contract as the other editors.
- Source-only integration correction. Independent splitter behavior, panel visibility, maximize/restore and application-restart restoration still require interactive acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

- The catalog search, source/evidence/integrity filters, export action and table now expose accessible names/descriptions. The table is explicitly keyboard-focusable and row activation uses the same navigation path for Enter and pointer activation; Reports navigation focuses the catalog search field. This is source-only SH-10 progress; screen-reader/keyboard-only acceptance remains open.


### SH-06 follow-up — composition-root observer ownership (2026-12-23)
- Corrected `main.py` ownership for two `EngineeringContextStore` observers and the `ProjectWorkspaceApplicationAdapter` workspace-change handler. Exact callback identities are retained in composition resources and explicitly unsubscribed by both startup-failure and normal/recovery cleanup queues.
- Detachment occurs after `UIUpdateBoundary.dispose()` fences event ingress and before workspace/projection teardown. Failed unsubscriptions remain in the retry queue; successful cleanup is not repeated.
- **Status: PARTIAL — SOURCE.** Remaining direct consumer inventory and runtime lifecycle acceptance are still open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


- Follow-up source correction binds each deferred unsubscription to its exact owner method and observer at construction time, avoiding late-binding capture across the EngineeringContextStore and ProjectWorkspaceAdapter cleanup registrations. Static source check only; SH-06 remains partial pending runtime acceptance.

### SH-06 follow-up — StatusPlugin observer acquisition boundary (2026-12-23)
- Corrected `ui/plugins/status_plugin.py`: `_project_change_subscribed` is set before `project_adapter.subscribe(project_changed)`, so the existing rollback releases a callback even when subscription registers successfully and then raises. This closes a concrete observer leak in the status consumer's partial-acquisition path.
- **Status: PARTIAL — SOURCE.** Remaining consumer audit and runtime fault-injection/lifecycle acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — active-document-qualified SLD selection (2026-12-23)
- `SelectionProjectionCoordinator` now includes the active Application presentation's document ID in its selection scope, in addition to project ID and activation generation.
- The canonical presentation-activation bridge in `main.py` notifies the coordinator synchronously after the workspace host accepts the activated document. A changed document scope clears only SLD NODE/CONNECTION/TERMINAL selections and the Inspector projection; Control and Protection domains are preserved.
- The notification rejects a mismatch between the committed workspace document ID and the Application-authoritative presentation ID. This avoids treating a partially completed or divergent activation as a valid selection scope.
- **Status: PARTIAL — SOURCE.** The document-scope fence is implemented; shared navigation, diagnostics deep links, keyboard navigation and interactive Explorer/Element List/Inspector/canvas journeys remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — document-qualified diagnostic navigation (2026-12-23)
- Extended `ValidationIssue` with optional `document_id` provenance. `ValidationService` now preserves the source SLD document ID when projecting association and connection-audit diagnostics across the project's document collection.
- `ValidationProjection` now scopes retained messages to `(project_id, activation_generation, active_document_id)`. It creates a navigation target only when the diagnostic's document ID exactly matches the active Application presentation; missing, legacy-unqualified, inactive-document and ambiguous identities remain visible but non-navigable.
- The workspace activation reconciliation refreshes both engineering and Library validation projections after updating the active document context, so an old document's target set is cleared and rebuilt against the new active presentation.
- **Status: PARTIAL — SOURCE.** Active-document diagnostic navigation is source-wired; cross-document jump-to-document behavior, keyboard activation and interactive diagnostic-to-Inspector acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — cross-document diagnostic activation (2026-12-23)
- Validation diagnostic targets now retain the originating SLD document ID even when that document is not the currently active presentation. Unqualified diagnostics remain visible but non-navigable.
- MessagesPanel carries the optional source document identity separately from the SLD object locator and requires a document-activation callback before resolving a target.
- The composition root validates that the requested document is a registered SLD document belonging to the currently active project, activates the SLD workspace, and switches documents through ProjectWorkspaceApplicationAdapter.activate_document(). The existing SLD focus resolver and SelectionManager remain the only object-navigation authority.
- If the source document has been removed, belongs to another project, or cannot be activated because the canonical transition guard rejects the switch, navigation fails closed and reports that the target document is unavailable.
- **Status: PARTIAL — SOURCE.** Cross-document diagnostic activation is wired; shared navigation across all workspaces, keyboard activation, diagnostic-to-Inspector interaction and interactive acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — keyboard-accessible diagnostic activation (2026-12-23)
- `MessagesPanelWidget` now routes both pointer activation and the QListWidget item-activation signal through the same document-aware diagnostic navigation handler. The list exposes an accessible name/description and explicit keyboard focus policy.
- Enter/keyboard activation therefore follows the same canonical document-activation, SLD focus-resolution and SelectionManager path as pointer activation; no separate keyboard navigation authority is introduced.
- **Status: SOURCE WIRED — UNACCEPTED.** Runtime keyboard-only and screen-reader acceptance remain deferred. Shared navigation across Explorer/Element List/Inspector/SLD/Control/Protection and diagnostic-to-Inspector interaction remain open.


### SH-06 source closeout — canonical producer inventory (2026-12-23)
- **Source status: COMPLETE. Runtime/GUI acceptance: DEFERRED.** This supersedes earlier SH-06 notes that listed producer inventory and asynchronous source fencing as outstanding implementation work.
- Producer inventory reconciled: `Application` owns model, topology, SLD presentation, Control, Protection, measurement, validation, project lifecycle and Study Case publication; `StudyService` owns StudyQueued/Started/Completed/Failed/Cancelled publication. Study lifecycle metadata includes study ID/type, project ID, activation generation and captured source revisions. ProjectLoaded, ProjectSaved and ProjectClosed include project ID and activation generation; ProjectClosed deliberately records the outgoing activation generation.
- `Application._publish_semantic_events()` validates active project identity/generation and ApplicationResult provenance before semantic publication. Direct Control/validation/measurement/Study Case producers were source-reviewed for project/generation metadata.
- Plugin publisher inventory found no plugin publishing to `ApplicationEventBus`. MotorTelemetryDashboard is a direct subscriber only. `ui/tools/tool_dispatcher.py` publishes through its separate `ToolEventBus` and is not a second Application event producer.
- Corrected two residual `ProtectionChanged` paths: cycle-evaluated and measurement-triggered cycle-failed notifications now publish only while the exact originating project context and positive activation generation remain active. Missing/changed project scope suppresses the UI event rather than emitting a null or stale project identity; the Protection execution result/error behavior remains unchanged.
- Existing source corrections retained: subscription acquisition compensation, exact callback unsubscription, retryable cleanup, queued UI delivery fencing, StudyService shutdown/cancellation ownership, and stale asynchronous completion guards across Study, Inspector/DraftNetwork, Control and composition-root commit polling.
- **No source tasks remain in SH-06.** Deferred acceptance comprises register-then-raise/unsubscribe-failure injection, project close/open/switch, document-switch and worker-queue drain journeys. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. PR #1696 remains Draft; SH-06 is not runtime-accepted.


### SH-07 follow-up — domain-owned shared selection and workspace routing (2026-12-23)
- `SelectionManager.selection_state_changed` is now the authoritative domain-aware signal; the older flattened `selection_changed` remains a compatibility signal and is explicitly documented as insufficient to observe a same-ID domain transition.
- Added the dedicated `protection.object` selection domain. Protection canvas, Explorer, Inspector and interaction tools now read/write only that domain and subscribe to domain-aware state changes; clearing Protection selection no longer clears SLD/Control selection.
- Project Explorer and Element List select and synchronize only the SLD NODE domain. SLD annotation/Inspector projection, selection projection, status refresh and composition-root action context observe domain-state changes and read only their owning domains.
- SLD action helpers, semantic copy/delete/transform context and select-tool hit testing now use only SLD NODE/CONNECTION/TERMINAL identities. Project Search and Library-to-SLD navigation select through the SLD NODE domain.
- The composition root routes a single unambiguous selection group to its owning SLD, Control or Protection workspace. When Element List/Explorer selects an SLD node while another discipline is active, the SLD workspace is activated without discarding the initiating selection. Mixed-domain additive selections do not trigger an automatic workspace switch.
- Instrumentation wiring reverse navigation now retains the target editor in its callback and selects Control consumers in `control.component` or Protection consumers in `protection.object`, rather than writing both into the legacy default domain.
- **Status: PARTIAL — SOURCE.** This closes the domain-leakage and workspace-routing paths identified in the source audit. Remaining: shared document-qualified navigation for every Explorer/List/Inspector/SLD/Control/Protection target, complete cross-workspace diagnostic-to-Inspector routing, and interactive engineer-journey acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — project-activation-qualified diagnostic deep links (2026-12-23)
- `ValidationProjection` now stamps every navigable document diagnostic with the originating project ID, activation generation and document ID. A diagnostic without a complete active-project scope remains visible but receives no navigation target.
- `MessagesPanelWidget` validates the complete provenance tuple before invoking document activation. Document-qualified targets without project/generation evidence fail closed; legacy non-document targeted diagnostics retain their existing locator behavior.
- The composition-root document activator requires the same active project ID and activation generation before workspace switching, rechecks the activation after workspace routing, and verifies the exact document remains active after the canonical `ProjectWorkspaceApplicationAdapter.activate_document()` transaction.
- Only after the provenance checks and canonical document activation succeed does the panel resolve the SLD identity against the active scene and select/focus the object. This prevents a stale diagnostic row from navigating into a replacement project that reuses a document ID.
- **Status: PARTIAL — SOURCE.** This closes stale cross-project diagnostic activation. Remaining: generalize the same document/project-qualified navigation contract to Explorer, Element List, Inspector, Control and Protection object targets; complete diagnostic-to-Inspector synchronization and interactive engineer-journey acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

- Corrected the `SelectionProjectionCoordinator` stored-scope type to match its actual project ID + activation generation + document ID tuple, keeping document identity explicit in the source contract.


### SH-07 follow-up — diagnostic selection domain isolation (2026-12-23)
- Hardened `MessagesPanelWidget` so validation/diagnostic locator results may write only to the SLD NODE, CONNECTION or TERMINAL selection domains.
- A malformed or stale locator result that resolves to Control, Protection or an unknown domain remains visible as a diagnostic but cannot mutate another discipline's selection state.
- This preserves the existing document/project activation provenance checks and the SelectionProjectionCoordinator → Properties Inspector projection path. Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — Project Explorer document navigation (2026-12-23)
- Project hierarchy projection now publishes the complete registered document collection with document ID, owning project ID, project activation generation and active-document state.
- Project Explorer document rows are selectable navigation targets. Activation is delegated to the existing composition-root document activator, which validates project/generation provenance and uses the canonical ProjectWorkspaceApplicationAdapter transaction before changing the active document.
- Document rows without complete provenance remain non-navigable. Equipment rows continue to use the SLD NODE selection domain; document activation does not create a second selection authority.
- Source-only integration. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — Element List document-qualified navigation (2026-12-23)
- Element List rows now carry the active SLD document ID, project ID and activation generation alongside the unique Core equipment identity.
- Row activation first delegates to the same canonical document activator used by Messages/Diagnostics and Project Explorer. Only after exact project/document activation succeeds does the panel write the equipment ID into the SLD NODE selection domain.
- Rows without complete provenance, duplicate equipment identities, stale project generations or failed document activation do not mutate selection.
- Source-only correction; interactive row navigation remains unaccepted. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-07 follow-up — document-qualified Inspector projection (2026-12-23)
- Extended immutable `ProjectionState` with optional project ID, activation generation and document ID provenance. Partial/invalid provenance is rejected at state construction.
- Centralized Inspector publication in `SelectionProjectionCoordinator._set_panel_target`: every projected target is stamped with the exact active Application project/document scope; pre-qualified conflicting targets fail closed; scope is rechecked immediately before publishing to PropertiesPanel.
- This applies uniformly to equipment, connections, terminals, draft objects, instrumentation records and protection/measurement-derived Inspector projections that use the shared publication boundary. Targets are cleared when no valid active project/document scope exists.
- Source-only correction; Inspector document switching, stale-target behavior, editing and GUI acceptance remain pending. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


[2026-12-23] SH-07 Inspector edit-boundary provenance enforcement — `ui/panels/default_panels.py`: added a single authoritative active-scope reader using `ProjectWorkspaceLifecycle` project ID, activation generation and presentation document ID. Existing single-target `configure_parameter()` and Apply/Commit now require exact complete target provenance and recheck target identity plus active scope immediately before submission. Batch Inspector updates capture their target tuple, validate every target before preparing changes and revalidate the complete tuple immediately before the atomic batch submission. Creation/draft workflows remain separate and are not forced to carry committed-target provenance. Stale or unqualified Inspector edits fail closed with explicit feedback; Application/Core remain the final mutation authority. Source-only correction. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run; SH-07 remains PARTIAL pending broader navigation, diagnostic-to-Inspector synchronization and interactive acceptance.


[2026-12-23] SH-07 specialized engineering editor provenance enforcement — centralized active project/activation/document scope extraction and target-scope validation in `ui/projection/projection_state.py`. Applied commit-time target-scope guards to Transformer winding/multiport Apply, CT/PT/CVT secondary measurement-channel create/update/delete and stale read projection, CT transient-model configure/remove and stale read projection, PT/CVT physical secondary-circuit create/update/delete and stale inventory projection, and phase-domain conductor node/segment create/update/remove. Phase-domain graph is project-scoped and therefore fences on project ID plus activation generation; equipment Inspector editors require exact project ID, activation generation and SLD document ID. PT/CVT staged record identity now resets when target provenance changes. Source fetch-back completed. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run. SH-07 remains PARTIAL: cross-workspace navigation, complete diagnostic-to-Inspector synchronization, keyboard/screen-reader acceptance and interactive engineer journeys remain outstanding.


[2026-12-23] SH-07 Control/Protection selection lifecycle isolation — `ui/core/selection_manager.py` now names the canonical `CONTROL` selection domain. `ui/projection/selection_projection_coordinator.py` tracks project activation separately from active SLD document identity: a document switch clears SLD NODE/CONNECTION/TERMINAL selection and Inspector projection while preserving Control/Protection selections in the same project activation; a project activation change, initial application binding, detach, or project lifecycle reload clears all discipline selections and Inspector projection. This prevents unqualified Control/Protection IDs from leaking across project activations while preserving valid cross-workspace selections during same-project document navigation. Source fetch-back completed; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run. SH-07 remains PARTIAL pending Control/Protection diagnostic-to-Inspector synchronization, document-aware cross-workspace navigation and interactive/accessibility acceptance.


[2026-12-23] SH-07 Protection diagnostic-to-Inspector navigation — `ui/protection/protection_workbench_status.py` now projects actionable diagnostic rows from unconfigured relay inventory and durable per-element execution outcomes. Each target carries project ID and activation generation; durable outcome targets are exposed only when the element maps to exactly one configured relay and the record activation matches the current project activation. Activation rechecks, current Application read-model membership and exact relay/function identity validation run before writing the canonical Protection selection domain. The Protection Inspector already observes domain-aware selection and now receives the selected relay/function from these diagnostic rows. `ui/protection/protection_workspace.py` injects the shared SelectionManager into the diagnostics panel. Diagnostic rows are cleared before each refresh to prevent stale targets surviving failed or changed-scope reads. Source fetch-back completed; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run. SH-07 remains PARTIAL pending equivalent diagnostic synchronization for all Control/Protection diagnostic types, cross-workspace document-aware navigation, keyboard/screen-reader acceptance and interactive engineer journeys.


[2026-12-23] SH-07 Protection dependency-integrity diagnostic navigation — ui/protection/protection_workbench_status.py: the Protection Diagnostics read projection now consumes the Application-owned dependency registry, validates its project ID and activation generation against the active project scope, and displays incomplete descriptor diagnostics alongside the existing relay and durable-cycle evidence. A descriptor diagnostic becomes actionable only when its element ID maps to exactly one current configuration, its function code matches that configuration, and its relay still exists in the active Protection read model. Activation rechecks and the existing exact relay/function selection validation remain in force. Registry-level diagnostics remain visible but deliberately non-navigable because they do not identify one exact consumer. Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run. SH-07 remains PARTIAL pending Control diagnostic coverage, remaining Protection diagnostic types, cross-workspace navigation and accessibility/interactive acceptance.


[2026-12-23] SH-07 Control diagnostic navigation hardening — ui/control/control_workspace.py: Control execution diagnostic rows now expose an accessible name/description, strong keyboard focus and Enter/activation navigation through the same canonical handler as the Locate button. Added a shared freshness predicate requiring the originating cycle's project ID/activation generation and Control runtime generation to remain current; stale rows are disabled and navigation rechecks freshness immediately before SelectionManager mutation. Existing structured control/interlock/input/source resolution remains the sole target authority. Evaluation diagnostics without structured identity remain visible but deliberately non-navigable; no target is inferred from prose. Static source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run. SH-07 remains PARTIAL pending remaining diagnostic types, cross-workspace navigation and interactive/accessibility acceptance.


### SH-07 — Control diagnostic navigability preflight (2026-12-23)
- `ui/control/control_workspace.py`: the Locate action is now enabled only when the current Application resolver returns `resolved`, exactly one Control component, and the same project ID/activation generation as the originating cycle. Missing, partial, ambiguous, stale or resolver-failure targets remain visible but are not offered as navigable. The click handler retains its independent resolution, active-project, runtime-generation and exact-component checks immediately before canonical Control selection.
- This closes the source-level gap between 'has structured identity' and 'is actually uniquely navigable'. Evaluation prose without structured identity remains visible and non-navigable. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-07 remains PARTIAL pending cross-workspace navigation and acceptance.


### SH-07 — Messages diagnostic provenance fail-closed correction (2026-12-23)
- `ui/panels/messages_panel.py`: diagnostic activation now requires the complete five-part target `(identity, SLD domain, document_id, project_id, activation_generation)` and successful activation through the canonical document adapter. Legacy 2/3/4-part targets remain visible but cannot be resolved against whichever SLD document happens to be active. Tooltips distinguish visible-only legacy rows from provenance-qualified navigable rows. The existing SLD-only selection-domain allowlist remains intact; this change does not create a second Control/Protection selection authority.
- Cross-workspace diagnostic routing remains incomplete. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-07 remains PARTIAL.


### SH-07 shared diagnostic routing — source implementation (2026-12-23)
- Added `ui/projection/diagnostic_navigation.py::DiagnosticNavigationRouter` as the common workspace-activation and project-activation fence. Discipline-specific resolvers remain authoritative; the router does not own a second selection model.
- `main.py` composes the router and wires Messages, Control and Protection. Control cycle diagnostics and Protection diagnostics are mirrored into both Messages surfaces with exact originating project ID and activation generation. Messages routes SLD validation targets to the exact originating document and Control/Protection targets to their owning resolver.
- Control mirrors retain the originating cycle object and Control runtime generation; navigation requires the exact current cycle, unique Application resolver result, current component membership and canonical Control selection/Inspector mapping.
- Protection diagnostics now use structured target dictionaries. Dependency targets carry relay ID, element ID, ANSI function code and exact diagnostic text; navigation re-reads the Application dependency registry and requires the same current diagnostic. Durable outcome targets carry cycle ID and are re-read from that exact audit cycle before selection.
- Messages, Control and Protection diagnostic lists expose keyboard focus and accessible names/descriptions; Enter/item activation uses the same navigation handler as pointer activation. This is source support, not proof of accessibility acceptance.
- **Disposition: SOURCE COMPLETE — ACCEPTANCE DEFERRED.** Interactive SLD→Control→Protection→Messages engineer journeys, stale-project/document/cycle rejection under live interaction, keyboard-only traversal and screen-reader acceptance remain unverified. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### SH-10 follow-up — Protection engineering results and Study Case authoring accessibility (2026-12-23)
- `ui/protection/protection_engineering_panels.py`: ANSI function catalogue, selected-relay TCC status/chart/sample table, and Protection coordination status/operating-point plot/grading table now expose explicit accessible names and engineering descriptions. Read-only chart and table surfaces accept keyboard focus; no Protection setting, grading or mutation path was added.
- `ui/panels/study_cases_panel.py`: Study Case selection, Power Flow, Short-Circuit, phase-domain fault-leg, Transient Stability, Contingency and Protection scenario/coordination authoring controls now expose explicit accessible names/descriptions and strong focus. Run, Run Draft, Cancel, edit/create, archive search/filter/selection/comparison/export and detailed/contingency result tables are named and keyboard-focusable. Existing StudyService/Application handlers and execution lifecycle remain unchanged.
- Source fetch-back only. SH-10 remains PARTIAL — SOURCE; complete focus order, shortcut collision/context review, remaining SLD contextual forms/dialogs/diagnostics and interactive keyboard-only/screen-reader acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run.


### SH-10 follow-up — SLD Inspector, dialogs and layer manager accessibility (2026-12-23)
- `ui/panels/default_panels.py`: canonical Properties Inspector and discipline-specific transformer, CT secondary/transient, PT/CVT secondary-circuit and phase-domain conductor editors now expose accessible names/descriptions. Dynamic creation and engineering parameter controls receive parameter identity, datatype/unit/required-state descriptions and keyboard focus; diagnostics, Apply/Commit, Commit Network and batch editing surfaces are named. Existing Application command authority and Inspector tab-order builder remain intact.
- `ui/canvas/graphics_view.py`: Line/Cable replacement and PT/CVT primary conductor dialogs now expose named dialogs, explicit engineering selector descriptions and focusable accept/cancel controls.
- `ui/sld/sld_layer_manager_widget.py`: layer list, name, visibility, lock, opacity, reorder/create/rename/delete actions and status expose explicit accessible contracts and keyboard focus.
- `ui/dialogs/command_palette.py`: command palette search/results/instructions and Getting Started guide/actions expose accessible names/descriptions and focus.
- SH-10 remains PARTIAL — SOURCE. Complete end-to-end deterministic focus order, shortcut collision/context audit, remaining unreviewed dialogs/diagnostics and keyboard-only/screen-reader acceptance remain open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks run.


### SH-10 follow-up — Inspector dynamic controls and diagnostics accessibility reconciliation (2026-12-23)
- Corrected the dynamic Properties Inspector control contract so numeric, Boolean and enum engineering parameters, as well as read-only/derived values, all receive parameter-specific accessible names/descriptions and keyboard focus where interactive.
- Reconciled Protection Diagnostics' duplicate accessible-description assignment into one complete contract and named the runtime-restore status.
- Messages/Diagnostics search, severity/stream/source filters and panel heading now expose descriptions and keyboard focus; existing project-scoped diagnostic routing is unchanged.
- SH-10 remains PARTIAL — SOURCE; end-to-end focus order, shortcut collision/context audit, remaining dialogs/diagnostics and interactive keyboard-only/screen-reader acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-10 follow-up — Control and Protection focus-chain reconciliation (2026-12-23)
- `ui/control/control_workspace.py`: cycle time/period, scheduler lifecycle, physical readback, canvas zoom/fit, execution report and diagram surfaces now expose accessible names/descriptions and keyboard focus. Added explicit Control traversal sequence from cycle configuration through scheduler, canvas tools/view, execution report and diagnostics to shared Explorer/Inspector.
- `ui/protection/protection_workspace.py`: Protection explorer and inspector tab widgets/tab bars are keyboard-focusable; added explicit traversal across explorer, Protection canvas, inspector, diagnostics and status projections.
- `ui/main_window.py`: project/revision/save state has a read-only accessible description; workspace navigation actions have descriptions aligned to their status tips. Existing Alt+1..Alt+7 window-scoped shortcuts retained.
- This is a deterministic local focus sequence, not proof of the complete cross-shell Qt focus chain. SH-10 remains PARTIAL — SOURCE pending SLD/global transitions, remaining focus surfaces, shortcut conflict/context audit and interactive acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-10 follow-up — SLD and Study Cases deterministic focus sequences (2026-12-23)
- `ui/editors/sld/sld_editor.py`: added a deterministic local focus order across snap sensitivity, endpoint snap radius, terminal visibility, grid/object toggles, panel visibility and restore; continues into document tabs, Tool Shelf, Tool Settings and the drawing canvas. The four-region composition and controller ownership are unchanged.
- `ui/panels/study_cases_panel.py`: added an explicit Study Cases focus sequence spanning case selection, engineering authoring fields (including Short-Circuit phase-domain and Protection coordination), create/edit/run/cancel, result detail, contingency and archive workflows. Hidden discipline-specific controls remain skipped by Qt visibility behavior.
- Shortcut source review: workspace navigation uses MainWindow WindowShortcut Alt+1..Alt+7; SLD canvas controls use SLD-editor WidgetWithChildrenShortcut (G/Ctrl+G/O); canonical editor actions use canvas WidgetWithChildrenShortcut; menu copies of SLD shortcuts use WidgetShortcut on their menus. No cross-context duplicate was identified in the reviewed definitions, but dynamic toolbar action specs and live Qt conflict behavior still require interactive confirmation.
- SH-10 remains PARTIAL — SOURCE; cross-workspace transitions, remaining dialogs and diagnostics, complete shortcut collision inventory and keyboard-only/screen-reader acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-10 source reconciliation correction (2026-12-23)
- Control focus is correctly assigned to the QGraphicsView, not the canonical ControlCanvas QGraphicsScene. The explicit local sequence now targets QWidget surfaces only.
- Removed an obsolete no-op placeholder from SLD focus construction and kept workspace QAction accessibility metadata on the owning toolbar rather than calling QWidget-only accessibility APIs on QAction.
- Re-fetched all affected source and register files after these corrections. These are source inspections only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### SH-12 — dependency-ordered retryable shell shutdown (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** `ui/lifecycle/ui_lifecycle.py` now retains failed document-close, workspace-teardown and presentation-cleanup stages for retry, and stops at the failed dependency boundary instead of disposing later owners prematurely.
- `main.py::_shutdown_components()` now completes `UILifecycle.close()` before disposing UI event delivery, subscriptions, workspace services, plugins and Application services. `_cleanup_startup_failure()` also attempts lifecycle shutdown first and retains all later resources when a lifecycle stage fails. Duplicate `WorkspaceController.close()` operations were removed from both lifecycle-owned paths.
- Recorded as GF-MASTER-0132. GF-MASTER-0126..0129 are assigned to the four Panda #1970 findings; Panda proposals GF-MASTER-0130/0131 are superseded aliases for canonical GF-MASTER-0132/0133. No reservation remains for Panda #1972/#1973.
- **Still open:** timer registry integration/review, complete observer and subscription ownership audit, stale-selection invalidation, project-scoped service disposal, startup-failure/recovery-shell ordering, cleanup failure injection and interactive lifecycle acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 — composition-owned timers and ordered cleanup retry (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** Added `ui/lifecycle/owned_timer_registry.py`. The DraftNetwork commit polling timer is registered for shutdown. Workspace projection retries now use parented single-shot QTimers registered with shell-wide and transition-scoped registries; newer workspace transitions cancel obsolete retries while activation-generation fencing remains.
- `_run_cleanup_queue()` supports stop-on-first-failure and retains unattempted operations for retry. Startup-failure and normal shutdown queues stop at dependency boundaries. UILifecycle runs before dependent workspace/service disposal; duplicate workspace teardown is removed.
- Recorded as GF-MASTER-0132 (ordered shutdown) and GF-MASTER-0133 (timer ownership). GF-MASTER-0126..0129 are assigned to Panda #1970; proposals GF-MASTER-0130/0131 are superseded aliases. No pending #1972/#1973 ID reservation remains.
- **Still open:** complete observer/subscription ownership audit, stale-selection invalidation, project-scoped service disposal, shutdown timer failure acceptance, startup/recovery-shell acceptance and interactive lifecycle journeys. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 — stale selection invalidation (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** `main.py` now tracks the active project/document identity tuple at the canonical workspace event boundary. A committed project or active SLD document identity change clears the shared SelectionManager before workspace projection synchronization. Same-scope rollback publication retains selection.
- Recorded as GF-MASTER-0134. Selection remains transient UI state; no Core or persisted engineering model data is changed.
- **Still open:** project-scoped service disposal, complete observer/signal/subscription ownership audit, async completion fencing beyond workspace retry timers, and runtime lifecycle acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 — retryable outgoing project solver disposal (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** Application now retains an explicit pending project-scope cleanup flag when an outgoing solver instance fails shutdown after a committed project transition. Before another project activation, it retries `MultiPluginSolverOrchestrator.close()` and re-arms `SimulationSessionService` only after all outgoing solver instances are released. A failed retry blocks the next project activation.
- Recorded as GF-MASTER-0135. Existing orchestrator behavior retains failed instances while removing successfully closed instances; no new solver ownership layer was introduced.
- **Still open:** audit other project-scoped runtime/measurement/protection services and subscriptions, complete observer teardown ownership, and runtime lifecycle acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 — Protection/measurement project activation order (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** Found duplicate MeasurementChannelService activation: Application lifecycle attachment composed an early activation before bootstrap's project-state activator, while bootstrap also activates measurements after instrumentation wiring and temperature services. Early PT/CVT validation could inspect outgoing-project secondary-circuit inventory and reject a valid candidate project.
- Added explicit `measurement_activation_managed_by_project_state` ownership declaration. Canonical bootstrap sets it to true and remains the sole ordered measurement activation owner; the default fallback remains available for other compositions. Callback binding remains Application-owned.
- Recorded as GF-MASTER-0136. Acceptance still requires PT/CVT project switch/open, rollback after later activation failure, and close/reopen lifecycle coverage. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 — Protection diagnostics observer-reference teardown (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** `ProtectionDiagnosticsPanel` retained the shared Messages diagnostic sink and cross-workspace diagnostic-navigation router after `ProtectionWorkspace.dispose()`; the retryable workspace cleanup queue did not release either reference.
- Added `ProtectionDiagnosticsPanel.dispose()` to clear both external references and registered it as an owned retryable cleanup step. Application event subscriptions are disconnected before child observer references are released. No separate disposal contract was invented for the in-memory `ProtectionRuntime`.
- Recorded as GF-MASTER-0137. **Still open:** audit any remaining project-scoped observers/services, verify partial-construction and retry paths, and complete lifecycle acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-06 — Panda #1970 lifecycle register reconciliation (2026-12-23)
- Added four individual primary audit records GF-MASTER-0126 through GF-MASTER-0129 for manager-owned dirty-state preservation, asynchronous DraftNetwork completion, WorkspaceRealizer identity invalidation, and EngineeringEditorHost candidate preparation.
- These production corrections and regression sources were already present on canonical #1696; this is provenance/register reconciliation only. Panda's original colliding identifiers are retained as aliases; canonical GF-MASTER-0123 through GF-MASTER-0125 remain unchanged.
- Panda proposals GF-MASTER-0130/0131 are superseded by canonical SH-12 records GF-MASTER-0132/0133. GF-MASTER-0132 through GF-MASTER-0137 remain unchanged.
- SH-06 remains PARTIAL pending the separate canonical event-delivery/consumer-ownership audit and runtime acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — Motor Telemetry dashboard partial-construction ownership (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** MotorTelemetryDashboardWidget previously acquired its external StudyCompleted subscription in its constructor, before main.py stored the widget in startup cleanup resources. A failed compensating unsubscribe could leave a bus-retained callback without a retryable composition owner.
- Added `auto_subscribe=False` plus explicit idempotent `subscribe()`. Canonical composition records the dashboard in resources before subscription acquisition. Startup-failure cleanup explicitly calls `dispose()` before `close()` and retains the failed operation for retry.
- Recorded as GF-MASTER-0138. **Still open:** injected subscribe-after-register failure, failed compensation, disposal retry, and startup cleanup ordering; continue the audit for other partially constructed external owners. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — SLD observer partial-construction ownership (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** SLDController and SLDLayerManagerWidget previously subscribed to Application events inside their constructors before main.py recorded the instances in startup cleanup resources. A late subscribe failure followed by failed compensation could leave an event-bus callback without a retryable owner.
- Added `auto_subscribe=False` and explicit retryable `subscribe()` methods while retaining default auto-subscription for standalone callers. Canonical composition stores each instance before acquiring subscriptions. The layer manager now participates in the shared retryable owned-subscription cleanup queue; SLDController remains explicitly disposed in startup and normal shutdown.
- Recorded as GF-MASTER-0139. **Still open:** inject late subscribe/failed unsubscribe for both owners, retry disposal, and verify startup/normal shutdown ordering. Continue the audit for other partially constructed external owners. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — Protection workspace partial-construction observer ownership (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** ProtectionWorkspace previously bound child SelectionManager signals and Application events during construction, before main.py recorded the object in startup cleanup resources. Partial acquisition plus failed compensation could leave external callbacks without a retryable owner.
- Added `auto_subscribe=False` and explicit retryable `subscribe()`; canonical composition stores the workspace before acquiring child signal and Application observers. Existing startup and normal shutdown queues own its `dispose()` method.
- Recorded as GF-MASTER-0140. **Still open:** inject partial signal binding, subscribe-after-register failure, failed compensation and repeated disposal; verify startup/normal shutdown ordering. Continue auditing other partially constructed external owners. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — Control selection observer partial-construction ownership (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** ControlWorkspace previously connected its shared SelectionManager callback at the end of construction before main.py retained the workspace. A late connection failure could leave a callback without a retryable startup owner.
- Added `auto_bind_selection=False` and idempotent `bind_selection_manager()`. Canonical composition stores the workspace before binding; existing startup and normal shutdown queues own its retryable `dispose()` path.
- Recorded as GF-MASTER-0141. **Still open:** inject signal-bind failure, verify callback release and repeated disposal, and verify startup/normal shutdown ordering. Continue auditing other partially constructed external owners. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — SelectionProjectionCoordinator partial composition ownership (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** SelectionProjectionCoordinator previously connected SelectionManager and attached Application read models before CanvasComposer appended its dispose callback to the compose rollback stack. Application attachment failure could therefore leave a shared callback without rollback ownership.
- Added `auto_bind_selection=False` and explicit `bind_selection_manager()`. CanvasComposer now creates the coordinator without external acquisition, registers `dispose()` on its cleanup stack, then binds SelectionManager and attaches Application read models.
- Recorded as GF-MASTER-0142. **Still open:** inject signal-bind and Application-attach/read failures, verify reverse-order cleanup and no retained callback. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SLD — DraftNetwork selection identity across commit/undo/redo (2026-12-23)
- **SOURCE CORRECTION APPLIED — ACCEPTANCE DEFERRED:** CommandHistory previously discarded the authoritative `created_elements` mapping after a DraftNetwork commit, so undo events could not restore selected Core equipment to its draft identity. Projection updated only the first matching node/connection and did not atomically preserve terminal/multi-selection domains.
- CommandRecord now retains recursively frozen commit identity metadata; CommandManager publishes it on undo and redo uses the fresh mapping from re-execution. SelectionProjectionCoordinator reconciles one full snapshot atomically, preserves all SLD multi-selection and terminal roles, and leaves Control/Protection domains untouched.
- Recorded as GF-MASTER-0143. **Still open:** commit/undo/redo acceptance for multi-selection, terminal/bus-attachment roles, stale identities, multiple documents and unaffected other-discipline selections. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### 2026-12-23 — SLD-14/15 implementation tranche
- Refreshed from current authoritative #1696 head `d22cade3210356015938b5bf32ca52070f0bae7e`; retained all upstream commits.
- Added Core CT P1/P2 terminal and intermediate-segment projection, strict two-incidence continuity validation, Simple Wire/Junction role-preserving projection, and separate PT/CVT shunt terminal nodes.
- Added Application CT-only stacked-primary insertion path with transactional disconnect of a previous Bus attachment and terminal-to-terminal replacement Simple Wire. PT/CVT primary and CT secondary endpoints remain guarded. Ordinary equipment-terminal insertion is not broadened or blocked by the CT-specific helper.
- Added a three-CT graph-chain regression plus focused source regressions. Solver remains fail-closed for topology-only instrument projections.
- SLD-14/15 remain PARTIAL: complete first/middle/last user journey, all orientation/endpoint permutations, SLD-42 lineage and deterministic insertion-order integration, rollback/undo/redo, deletion, persistence round-trip and functional acceptance are not yet demonstrated. Tests were authored, not executed; no imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SLD-15 lineage follow-through (2026-12-23)
- Existing SLD-42 persistent lineage contract was isolated into a deterministic SLDService resolver and retained without changing serialized property names or immediate-parent semantics.
- Added three-stage lineage and malformed-provenance regression source. This verifies the lineage calculation contract at source level only; repeated multi-device insertion and persistence acceptance remain open.


### SLD-14/15 — Application acceptance expansion (2026-12-23)
- Added a three-CT Application journey covering stacked insertion on a CT primary endpoint at either side of a selected connection and a CT-to-CT primary lead.
- Acceptance assertions cover Core terminal binding, replacement connection identity in Core and SLD, insertion lineage/provenance on inserted CT nodes and both replacement wires, and three-command undo/redo.
- Still open: save/reopen identity preservation; transactional failure injection at each Core child-command boundary; full orientation matrix for P1/P2 at both connection ends. Test source has not been executed per source-only instruction.


### SLD-14/15 — persistence acceptance update (2026-12-23)
- Added a ProjectPersistenceService-backed save/reopen leg to the three-CT Application journey.
- Source assertions cover project identity, all three CT identities, active/inactive Core wire identities, SLD equipment/wire identities, and insertion provenance on equipment nodes and replacement wires after reload.
- Still open: complete P1/P2 × connection endpoint orientation matrix; injected failure at every Core/SLD child-command boundary; verify actual execution when authorized. No test execution performed.


### SLD-14/15 — Core child-command rollback source matrix (2026-12-24)
- Added six parametrized Application rollback regressions for failures at each insertion child-command boundary: CT creation, P1/P2 terminal connection, original-wire removal, and first/second replacement-wire creation.
- Assertions cover original Core/SLD wire restoration, removal of inserted CT/replacement wires, empty command history, and Core topology validity.
- Still open: execution when authorized; partial-mutation failures inside individual child handlers; exhaustive SLD projection failure injection; end-to-end P1/P2 × endpoint-orientation insertion matrix.


### SLD-14/15 — partial SLD projection mutation injection (2026-12-24)
- Expanded the Application transaction regression with injected exceptions after partial SLD node creation and after each replacement presentation-wire creation.
- Each injected failure checks exact original connection restoration, absence of the inserted node/replacement wires, and the existing Core/history rollback invariants.
- Still open: document dirty-state restoration assertions, failures within compensation routines, exhaustive failure points, complete P1/P2 × endpoint-orientation insertion journeys, and execution when authorized. No tests were run.

Added exact SLD document dirty-state restoration to the partial projection failure regression; compensation-routine failures remain open.


### SLD-14/15 — rollback-compensation failure handling (2026-12-24)
- Added a regression for an SLD inverse failing after a partial insertion mutation. It verifies fail-closed DEGRADED state, read-only/recovery-required status, zero undo history, and rejection of subsequent commands without Core mutation.
- Existing recovery contract replaces the degraded Application from the last canonical saved package; this branch does not configure durable unsaved recovery artifacts, and the in-memory diagnostic record must not be represented as a recoverable snapshot.
- Still open: validate the replacement-Application recovery composition/UI path; decide whether durable unsaved recovery artifacts are required; verify all compensation failure permutations; complete end-to-end CT orientation journeys and execution when authorized.


### SH-10 follow-up — dynamic Protection editor controls (2026-12-24)
- Source correction applied: dynamically generated Protection function setting controls and ANSI 67 directional-polarization controls now expose accessible names/descriptions and StrongFocus; their local Tab sequence includes Apply/Discard. Physical Relay name and lifecycle flags now expose accessible names/descriptions and a local deterministic Tab sequence.
- Existing Application command/validation ownership is unchanged. Source-only fetch-back; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks. SH-10 remains PARTIAL — SOURCE; full remaining control/dialog and shortcut audit plus interactive acceptance are open.


### SH-10 follow-up — Protection dynamic editor and authoring dialog (2026-12-24)
- Source correction applied to `ui/protection/protection_workspace.py`: dynamic relay function settings, ANSI 67 directional fields, physical Relay lifecycle editor and the ANSI function authoring dialog now have accessible names/descriptions, explicit focus policies and deterministic local Tab sequences. The authoring sequence is rebuilt when the selected function changes.
- No Application command/validation ownership changed. Source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks. SH-10 remains PARTIAL — SOURCE pending cross-workspace focus/shortcut and remaining-dialog inventory plus interactive acceptance.


### SH-10 follow-up — workspace navigation focus handoff (2026-12-24)
- `ui/main_window.py`: workspace navigation toolbar buttons now expose accessible names/descriptions including Alt+1…Alt+7, use StrongFocus and have an explicit local Tab sequence. Contextual toolbar action buttons expose canonical action title/description, use StrongFocus and have an explicit local Tab sequence.
- After a successful workspace navigation transition, focus moves to the first visible/enabled contextual action for the active workspace; if none exists, focus falls back to the central presentation surface. The handoff occurs only after the composition-owned activation handler succeeds.
- MainWindow remains a Qt presentation host; workspace activation and contextual action dispatch remain composition/router-owned. Source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks. SH-10 remains PARTIAL — SOURCE pending remaining dialog/diagnostic and shortcut-context reconciliation plus interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — explicit keyboard diagnostic navigation action (2026-12-24)
- `ui/panels/messages_panel.py`: added a named/described, StrongFocus “Navigate to selected diagnostic” action and placed it directly after the diagnostic list in the Tab sequence. The action is enabled only for SLD targets carrying the complete document/project/activation tuple or Control/Protection targets carrying a valid workspace/project/positive activation-generation envelope. Missing, legacy and incomplete targets remain disabled; activation still enters the existing shared diagnostic handler/router, which retains its current-project and activation-generation checks.
- Added selected-row state synchronization so keyboard users can select a row, Tab to the explicit action and invoke the same navigation path as Enter/double-click. No alternate selection authority or Application mutation path introduced.
- Source commit `6d488c9c843acd0154a6213045690272be122e02`; source and register fetch-back verified. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining dialog/diagnostic inventory, full shortcut-context reconciliation and interactive keyboard-only/screen-reader acceptance.


[2026-12-24] SH-10 — diagnostic navigation enablement fail-closed refinement — `MessagesPanelWidget._has_actionable_navigation_target` now validates every SLD target field (identity, selection domain, document ID, project ID and positive non-Boolean activation generation) and requires the document activator, locator and SelectionManager bindings before enabling the action. Control/Protection targets additionally require the shared router and the matching registered workspace handler. Binding changes refresh the action state. This prevents a superficially five-field or provenance-only row from enabling an action that cannot actually navigate. No navigation authority changed. Source commit `6d488c9c843acd0154a6213045690272be122e02`; source and register fetch-back verified. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining inventory and interactive accessibility acceptance.

### SH-10 follow-up — SLD contextual insertion dialog traversal (2026-12-24)
- `ui/canvas/graphics_view.py`: completed explicit keyboard focus sequences for the Simple Wire → Line/Cable replacement type dialog, its dynamic engineering-parameter dialog, and the PT/CVT primary conductor configuration dialog. Dynamic parameter editors follow their visible form order, then the individual Accept/Cancel buttons; PT/CVT traversal follows arrangement → conductor A → conductor B → Accept/Cancel.
- Added accessible names/descriptions and StrongFocus to each individual dialog action, clarifying whether the engineer continues, accepts engineering parameters, or cancels without changing the selected draft wire/insertion state. Existing command, preview and mutation paths are unchanged.
- Source commit `b66a8ced42cfe46dd4ad691885e5b65ad4551908`. Source/register fetch-back pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining dialog inventory, global shortcut-context reconciliation and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — SLD shortcut collision correction (2026-12-24)
- Static shortcut inventory across the active shell, SLD editor, canonical action catalog, ToolDefinition mapping and SLD canvas router found a direct conflict: SLD Object Snap used `O`, while the live SLD Orthogonal Routing tool also declared `O`. Both were scoped to the SLD editor/canvas hierarchy and could compete when focus was within that hierarchy.
- Retained `O` for Object Snap and changed Orthogonal Routing to `Shift+O` in `ui/tools/tool_definition.py`. Other reviewed SLD tool keys (S/M/H/W/B/N) do not collide with the reviewed grid controls or canonical edit/rotation shortcuts. MainWindow workspace navigation remains Alt+1…Alt+7 WindowShortcut; SLD grid controls remain G/Ctrl+G/O WidgetWithChildrenShortcut.
- Source commit `96d59fde1eebfafa71448d9b1b8a88010a37a3fb`. Source/register fetch-back pending. Dynamic plugin-provided shortcuts and live Qt ambiguity behavior remain unverified. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending the remaining shortcut-provider inventory and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — PT/CVT deletion confirmation accessibility (2026-12-24)
- `ui/panels/voltage_transformer_secondary_circuit_panel.py`: the PT/CVT secondary-circuit deletion confirmation now exposes an accessible dialog name and a detailed description of the exact destructive scope: only the circuit record is removed; carrier, terminal and accessory records are retained; Application inventory validation remains authoritative.
- Individual Yes/No actions now have distinct accessible names/descriptions and StrongFocus, with explicit local Tab order. Default action remains No. Target identity and project/document freshness preflight are unchanged.
- Source commit `dabfcd21d8f571c92144a36beb6bd1ca395ad154`. Source/register fetch-back pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining dialog inventory and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — command palette and Getting Started traversal (2026-12-24)
- `ui/dialogs/command_palette.py`: added an explicit Tab transition from command search to the matching command results list while preserving the dialog's existing Up/Down/Enter/Escape keyboard behavior and initial search focus.
- Getting Started guide action buttons now have an explicit deterministic Tab sequence through New Project → Equipment Browser → Study Cases → Close. Existing action-router dispatch and enablement remain unchanged.
- Source commit `c097cadfcb27c6560d1cf077a3f39a8bdd8aa657`. Fetch-back pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining dialog/control inventory and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — Library workbench accessibility and focus traversal (2026-12-24)
- `ui/editors/library/library_workspace_view.py`: completed accessible names/descriptions and StrongFocus for the library search, section tabs, equipment/model/provider/project inventory tables, corresponding detail lists, project filter/status, and all catalogue action buttons.
- Added explicit per-section focus sequences: Equipment table → details → SLD placement action; Model table → details → create → inspect instances; Provider table → details; Project Equipment filter → inventory → details. The section selector remains directly after search in the top-level Tab sequence.
- Dynamically generated Line/Cable engineering editors now expose field labels and object-specific descriptions, StrongFocus, and deterministic field → clear-inventory checkbox → Apply sequence. Application command ownership and read-model semantics are unchanged.
- Source commit `bce03635893ad5b40e7b416129fbdf0051581726`. Source/register fetch-back pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending the rest of the dynamic control/shortcut inventory and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — Control Inspector dynamic fields and tool palette (2026-12-24)
- `ui/control/control_inspector.py`: dynamic enum/text configuration controls now include selected component identity and Application-command semantics in their accessible descriptions. Their explicit Tab sequence follows generated configuration field order and ends at Apply Configuration.
- `ui/control/control_tool_palette.py`: added a named/described palette surface, accessible category headings, and per-tool accessible names/descriptions including stable tool identity and activation semantics. Tool buttons use StrongFocus and deterministic category/registry order.
- Existing Control tool selection callback, Application command boundary and configuration mutation path are unchanged.
- Source commits `976f43c78b1b7a7899b07cab0035636c97fcea5c` and `379e135fe135f7baac96533058918d9f1169df8a`. Source/register fetch-back pending. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE pending remaining dynamic controls and interactive keyboard-only/screen-reader acceptance.

### SH-10 follow-up — Protection measurement and result-view keyboard access (2026-12-24)
- `ui/protection/protection_measurement_binding_editor.py`: completed accessible description, stable object identity and StrongFocus for the commissioning polarity selector; added explicit accessible identity/description to the read-only commissioned binding-ratio evidence label. Existing visible-workflow Tab sequence and Application command handlers remain unchanged.
- `ui/protection/protection_engineering_panels.py`: enabled StrongFocus on ANSI catalogue, TCC sample and coordination grading tables, plus TCC and coordination chart views. Existing read-only projections remain unchanged.
- Source commits `f2d946b9e1549359501376de3767d7bb1c0a012f` and `6104642ec0de7efc6a31bfd089677e3a55e302c1`. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE; interactive keyboard-only/screen-reader acceptance is not claimed.

### SH-10 follow-up — SLD document tab semantics (2026-12-24)
- `ui/editors/sld/sld_document_tabs.py`: each open document tab now exposes contextual What’s This/help text with document name, stable document ID, dirty marker state and lifecycle-routed activation semantics; tooltip also includes the document ID. Explicit Tab traversal moves from the document tab bar to New SLD Document.
- Existing DocumentManager ownership, activation, close and reorder callbacks are unchanged. Source commit `40bc4fec602d7347b4578b8c3fabd70967c907e6`. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run. SH-10 remains PARTIAL — SOURCE; actual assistive-technology announcement and close-button behavior remain acceptance items.

### SH-10 — Source dialog, dynamic-control and shortcut inventory closeout (2026-12-24)
- Completed the remaining source inventory across the PR's 96 changed `ui/**/*.py` modules and the composition root `main.py`. Identified modal/dialog surfaces: `CommandPaletteDialog`, `GettingStartedDialog`; three SLD insertion dialogs in `ui/canvas/graphics_view.py`; `ProtectionFunctionAuthoringDialog`; PT/CVT secondary-circuit deletion confirmation; SLD document dirty-close confirmation; project-transition Save/Discard/Cancel confirmation. Standard `QFileDialog` project open/save-as/clone/fork and Study export/comparison flows remain native Qt/platform dialogs. Standard informational/error `QMessageBox` surfaces in the composition root, Control surface host and Study Cases panel use standard Qt roles.
- `main.py`: SLD dirty-close and project-transition confirmations now expose explicit accessible dialog names/descriptions, distinct button names/descriptions, StrongFocus and deterministic button traversal. Existing Save default behavior is preserved.
- `ui/workspace/engineering_workspace_tabs.py`: ReportsWorkspaceView now labels/describes live results, Power Flow/Short-Circuit projections, transient runs, archive, comparison and execution catalog controls; applies StrongFocus, explicit page-local Tab sequences, and accessible fallback descriptions to late-bound specialized result widgets. Topology and Map inventory controls now expose accessible identity and descriptions.
- `ui/panels/default_panels.py`: dynamically generated SLD Inspector controls now receive a non-empty context-appropriate accessible description when a specific description is not already supplied; existing accessible-name derivation, StrongFocus and Inspector traversal remain.
- Shortcut source inventory: `ToolDefinition.shortcuts` → `build_action_definitions` → `UIActionRouter.definitions` → `MenuPlugin._populate_tool_menu`; SLD canvas bindings are installed by `GraphicsView.bind_action_router`; SLD editor-local controls reserve G, Ctrl+G and O. `PluginRegistry` has no shortcut-registration API, and the source inventory found no other direct shortcut installer outside MenuPlugin, GraphicsView and SLD editor.
- Corrected the built-in collision between canonical SLD `delete` (Delete key) and the generated `tool.sld.delete` tool shortcut by removing Delete from the generic tool shortcut map; Delete remains owned by the canonical delete command. `MenuPlugin` now rejects duplicate menu shortcuts after modifier/case normalization, scoped by actual WindowShortcut versus SLD WidgetShortcut context. `GraphicsView.bind_action_router` preflights all routed SLD shortcuts, rejects duplicate definitions and rejects collisions with reserved G/Ctrl+G/O canvas controls before replacing existing bindings.
- Source commits: `4c8443673373018335158f67f8d9360c72df3a8f`, `d196d7f9de7a6b00e261c2de1c82cfd577543aac`, `c3a4dd82d830a2353c68b0cf07724328fc8ade10`, `c0d5d4688cbe9b018562bfc856631c979b7e5751`, `13238454cc79261e3555dea6a73dc6bd205128ac`, `65534552bccba237bad35b2e6ccc190532b196f1`, `aafaac90c8772ded6705f6fe7e2e8390ecd5118`, `d06b1d5ab8d5a10666e1b2542688ee5c510ebd04`, `1617dc65e9db9ce4be072370955df62c84dc1ddc`, `41281eb566477228e3cf0596168507813835c971`.
- SH-10 status: **SOURCE COMPLETE — ACCEPTANCE DEFERRED (2026-12-24)**. Keyboard-only journey execution, screen-reader announcement/reading-order verification, focus behavior with native file dialogs, and dynamic third-party plugin acceptance require interactive acceptance and remain unclaimed. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.

### SH-11 — visual hierarchy, spacing, typography and status indicators (2026-12-24)
- Added semantic presentation tokens for caption/body/section/title typography, four spacing increments, standard control height, toolbar control height and panel-header height. Existing StyleManager field-driven token substitution remains the single resolver.
- Updated the shared stylesheet to consume the token scale for global typography, section/page roles, command bars, buttons, inputs, group boxes, dock headers, tabs, table headers and Tool Shelf controls.
- Bound ToolShelf's content/root layout margins and spacing to the active resolved StyleTokens rather than hard-coded spacing.
- Added explicit saved/dirty/inactive presentation states to the persistent project/revision chrome; saved and dirty states use semantic valid/warning colors.
- Added presentation-only project and validation state properties to existing StatusPlugin labels. Project modified/unsaved, saved/ready and no-project states; validation current/ready, warning/changed/stale and invalid/error states are visually distinguished. No second status authority was introduced.
- **Status: PARTIAL — SOURCE CORRECTIONS INTEGRATED; ACCEPTANCE DEFERRED.** The accepted 57-image reference-pack comparison, broader panel-by-panel exception review and interactive GUI acceptance remain open. No third-party branding was copied. No tests/imports/compilation/lint/CI/workflows/startup/runtime/GUI/numerical checks were run.

### REP-01/02/03/04 — Application report catalog and export integration (2026-12-24)
- Selectively integrated the substantive source from Madhuri PR #1998 onto the current #1696 integration branch after #1997. Application builders now publish immutable report snapshots to a session catalog; catalog reads are active-project/activation scoped by default and can include stale prior-activation snapshots only when explicitly requested.
- Added Engineering Reports table and actions for current SLD report generation, selected live/archive Study report generation, single report JSON export and complete four-discipline package JSON export. The table exposes discipline, title, source identity, project, activation, source revision and section status.
- Corrected Reports navigation to open the Engineering Reports catalog, retaining Execution Catalog as a separate tab. Corrected Study report-generation action refresh when the selected Execution Catalog record changes.
- ControlSurfaceHost owns the file dialog and atomic JSON write; Application owns report creation, catalog identity/provenance and package validation. No second catalog, report authority or Core/UI calculation was introduced.
- **Remaining:** automatic UI refresh when Control/Protection reports are generated outside the host callback, durable report retention/archive lineage, advanced catalog filtering/grouping, complete cross-discipline comparisons and functional engineer acceptance. No tests/imports/compilation/lint/CI/workflows/startup/runtime/GUI/numerical checks run.


### Panda SH-12 PR #1973 contribution reconciliation — 2026-12-24
- Reviewed the complete changed-file inventory: Modification_Register.txt; Master CSV/Markdown/metadata; Workbench Remaining Task Register; and two new lifecycle regression-test files.
- No production implementation is contributed by this PR. The canonical #1696 branch already contains the retryable UILifecycle and OwnedTimerRegistry implementations; Panda proposals GF-MASTER-0130/0131 are superseded by canonical GF-MASTER-0132/0133.
- The two test files cover retryable lifecycle close stages and timer stop/retry/identity de-duplication. They are held for the later test tranche under the current source-only instruction; no tests were copied or run.
- Panda register snapshots are not transplanted: they are based on an older canonical base and conflict with later root IDs/findings GF-MASTER-0136..0145. Canonical register counts and obsolete ID-reservation notes have been reconciled selectively. PR #1973 remains open/Draft; no merge or issue closure.
- SH-12 remains partial pending remaining ownership audit and authorized lifecycle acceptance.


## SH-11 remaining shell/editor layout token reconciliation — 2026-12-24

A further static source pass identified remaining non-zero layout constants on active engineering surfaces and aligned them with the existing StyleTokens resolver without changing their effective dimensions:

- `ui/panels/element_list_panel.py`: Element List panel margins now use the shared small-spacing token.
- `ui/editors/sld/sld_document_tabs.py`: document-tab margins and inter-control spacing now use compact/extra-small spacing tokens.
- `ui/editors/common/editor_host.py`: reusable EditorRegionFrame inset now uses the shared extra-small spacing token; the host's intentional zero-margin stack remains unchanged.
- `ui/canvas/canvas_composition.py`: SLD canvas header inset and spacing now use shared medium/dense spacing tokens; zero-margin canvas root and splitter geometry remain unchanged.
- `ui/styling/style_tokens.py`: added compact (2 px) and dense (5 px) semantic spacing values so existing tab/header dimensions are preserved exactly.

These are source-consistency corrections, not claims of visual match. Shell header spacing and other remaining numeric values were not changed where the composition contract or evidence did not justify a change. The 57-image matrix remains a reference inventory, not a pixel-level screen match. SH-11 remains PARTIAL pending individual reference-to-rendered-screen comparison and authorized GUI acceptance.

Source fetch-back only; no tests, imports, compilation, lint, CI/workflows, startup/runtime, GUI or numerical checks were run.


## SH-11 remaining command chrome and control-density token reconciliation — 2026-12-24

A further source pass aligned additional active UI surfaces with the canonical StyleTokens resolver while preserving their current effective dimensions:

- `ui/plugins/shell_plugin.py`: application-header horizontal/vertical insets and spacing use shared header/extra-small spacing tokens.
- `ui/phase_domain/phase_domain_conductor_panel.py`: conductor-inspector vertical inset uses the shared extra-small spacing token.
- `ui/control/control_tool_palette.py`: Control tool buttons use the existing semantic control-height token.
- `ui/plugins/toolbar_plugin.py`: toolbar minimum/maximum heights use new semantic 34 px/42 px tokens.
- `ui/dialogs/command_palette.py`: Command Palette and Getting Started minimum widths use separate semantic 620 px/680 px tokens.
- `ui/styling/style_tokens.py`: added toolbar min/max height and the two dialog minimum-width tokens; existing dimensions remain unchanged.

This completes the identified source-level token migration for these surfaces. It does not prove responsive behavior or visual equivalence. The 57-image archive remains a reference inventory; the three exact duplicate pairs remain excluded from unique-screen counts. SH-11 remains PARTIAL pending actual GridForge screenshot capture, individual reference-to-screen comparison and authorized GUI acceptance.

Source fetch-back only; no tests, imports, compilation, lint, CI/workflows, startup/runtime, GUI or numerical checks were run.


- **SH-11 Control source reconciliation (2026-12-25):** Source-level Control workspace inventory and mapping recorded in `audit/SH11_REFERENCE_SCREEN_MATRIX.md`. Migrated four remaining fixed ControlWorkspace dimensions to canonical StyleTokens (120 px cycle-time input, 100 px scheduler-period input, 190 px execution-report maximum height, 110 px diagnostic-list maximum height), preserving exact defaults and all engineering behavior. Toolbar, palette, Inspector/canvas bounds and scheduler/navigation spacing were already tokenized. **Remaining:** full-resolution per-reference correspondence and actual GUI acceptance; no visual equivalence claimed. Source-only restriction remains in force.


- **SH-11 Protection / Studies / Reports source reconciliation (2026-12-25):** Protection workspace and analytical panels already use canonical tokens for Inspector spacing, canvas/chart dimensions; no additional source geometry changes were justified. Study Case authoring's three 100 px list maxima and 92 px transient-event minimum now use semantic StyleTokens with unchanged defaults. ReportsWorkspaceView is in `ui/workspace/engineering_workspace_tabs.py`; report/results/archive/comparison/catalogue layouts already use shared tokens. See `audit/SH11_REFERENCE_SCREEN_MATRIX.md`. Remaining: individual full-resolution reference correspondence and GUI acceptance; no visual equivalence claimed.


- **SH-11 individual Protection / Studies / Reports reference mapping (2026-12-25):** Full-resolution original archive references individually classified and mapped to GridForge source owners in `audit/SH11_REFERENCE_SCREEN_MATRIX.md`. Protection ordinals 3, 5, 12, 16, 17, 28, 35/36 duplicate, 54; Study/Reports ordinals 7, 9, 21, 27, 31, 45, 46. Explicitly excluded Control/automation logic ordinal 41 from Protection; duplicate pairs counted once. Hybrid SLD + Protection and report-embedded plots retain separate ownership. Remaining: semantic control-by-control source correspondence where reference details are legible; actual rendered comparison remains deferred until PR #1696 is merged and runtime inspection authorized.


- **SH-11 SLD full-resolution classification correction (2026-12-25):** Individually reopened the 10 prior SLD candidates. Corrected the matrix: direct SLD application-screen references are 4, 6, 8, 13 and 46; 26 is a standalone electrical diagram without app shell; 24 is 3D cabinet/panel design; 38 is Protection Logic; 44 and 49 are PLC/function-block editors. Supersedes former mappings of 24/38/44/49 to SLD. See `audit/SH11_REFERENCE_SCREEN_MATRIX.md`. Remaining: detailed semantic source correspondence and eventual GUI acceptance; source-only restriction remains active.


- **SH-11 Control full-resolution reference correction (2026-12-25):** Corrected direct Control reference set to ordinals 1, 11, 14, 44, 49 and 57. Confirmed GridForge LadderView/ControlCanvas/LadderProjection source ownership. Function-block, variables/code-pane and grouped automation/HMI parity remain unproven in current source; they are tracked as source-parity questions, not treated as completed. Reclassified false positives 2, 15, 18, 20, 32, 35/36, 42, 47 and 52 to electrical wiring, Protection, SLD or Short-Circuit families. See `audit/SH11_REFERENCE_SCREEN_MATRIX.md`.


- **SH-11 Studies / Reports full-resolution correction (2026-12-25):** Study reference set corrected to 7, 23, 27, 31, 45; Protection coordination ordinal 43 separated; report artifact ordinal 56 mapped to Short-Circuit report/export. Corrected prior false mappings: 9 electrical installation design, 21 project administration, 46 SLD/device hierarchy. GridForge ReportsWorkspaceView and Study report document builder are source-confirmed; exact PDF/page-layout parity remains open. See `audit/SH11_REFERENCE_SCREEN_MATRIX.md`.


- **SH-12 / GF-MASTER-0149 — Application measurement observer teardown:** corrected source ownership gap. Application.shutdown() releases its exact measurement sample-published callback using the service's conditional unbind operation; replacement owner callbacks are not cleared. Fetch-back verified. Test/runtime acceptance remains deferred. Continue auditing other Application-installed service callbacks and project-scoped references; do not clear externally owned services wholesale.


- **SH-12 / GF-MASTER-0150 — Measurement service callback teardown:** corrected. Composition root retains the exact channel-usage validator and solver-instance authorizer installed in MeasurementChannelService; Application.shutdown conditionally unbinds them. Replacement bindings are preserved. Continue auditing remaining provider/validator references and project-scope cleanup; runtime acceptance remains deferred.


- **SH-12 / GF-MASTER-0151 — Instrumentation and temperature cross-service binding teardown:** corrected. Application shutdown releases exact composition-owned validators/providers from InstrumentationWiringService, TemperatureInstrumentService and MeasurementChannelService. Replacement bindings are preserved; project-transition activation order is unchanged. Continue tracing other retained service references; lifecycle acceptance remains deferred.


### SLD-14/15 — CT orientation and rollback compensation (2026-12-25)
- Integrated the CT endpoint-A/B × existing-P1/P2 orientation resolver into ElectricalInsertionService. CT-to-CT insertion accepts complementary polarity pairs and rejects equal-polarity pairs during preflight; non-CT mappings are unchanged.
- Hardened the SLD insertion inverse to attempt independent replacement-wire, inserted-node and original-connection cleanup operations after any individual BaseException. Original causes are retained in BaseExceptionGroup for CommandManager fail-closed degradation and interruption handling.
- **GF-MASTER-0152:** Regression tests from contributor PR #2009 were deliberately not integrated or run under the tests-later instruction. Source-only fetch-back is required; engineer acceptance, operator-facing artifact discovery/inspection and retention policy, undo/redo and save/reopen remain open.


### SH-12 / GF-MASTER-0153 — CommandManager callback teardown (2026-12-25)
- Application.shutdown now conditionally releases the exact Application-owned pre-commit hook, history-scope provider and recovery snapshot provider from the active CommandManager. Replacement callbacks installed by another composition are preserved.
- CommandManager exposes its configured recovery snapshot provider through a read-only property so teardown can perform an identity/equality-guarded release rather than clearing unknown state.
- Scope is limited to the active manager at shutdown. Handler registry ownership and manager replacement handoff remain separately audited. Source fetch-back only; no tests or runtime checks.


### SLD recovery artifact integrity — 2026-12-25
- Reconciled onto canonical #1696 head `1f9f1f922e08bb10728c3a147a92701a2138a0d3`, retaining seven intervening SH-12 CommandManager callback-ownership commits. In particular, preserved the new `recovery_snapshot_provider` accessor and Application.shutdown's exact-owner conditional unbind; no stale overwrite of that lifecycle work.
- Confirmed #1696 already contains the staged `recover_application()` / `recover_application_shell()` replacement flow. It composes a hidden candidate, restores the canonical saved package, validates project identity, presentation collection, DocumentManager, logical SLD views, canvas projection and workspace context, then publishes the replacement. This contribution does not duplicate that UI composition.
- Added v2 durable recovery artifacts with canonical-JSON SHA-256 for the draft snapshot and full envelope. Application snapshots now carry project ID, canonical project path when available, activation generation, active SLD document ID and draft-network state.
- Added `inspect_recovery_artifact(path)` as a detached read-only inspection API. It validates schema, DEGRADED state, identity metadata and both checksums; v1 artifacts remain inspectable as `LEGACY_UNVERIFIED`. Draft data is never automatically replayed into Core or a replacement Application.
- Added source regressions for project/document scope, v2 digest persistence, snapshot/envelope tampering, v1 legacy classification and no-replay behavior. Tests were authored only and not run.
- Detailed contract: `audit/SLD_RECOVERY_ARTIFACT_CONTRACT.md`.
- **Status: SOURCE COMPLETE — ACCEPTANCE DEFERRED.** Operator-facing artifact discovery/inspection after restart, explicit export/discard, retention/cleanup, filesystem failure acceptance, recovery-shell GUI, undo/redo and save/reopen remain open. No tests/imports/compilation/lint/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-12 / GF-MASTER-0155 — lifecycle callback owner teardown
**Status: SOURCE CORRECTED — ACCEPTANCE DEFERRED.** ProjectLifecycleService now supports owner-scoped project-state, presentation and post-network activation registrations. Application attachment uses one stable owner token; shutdown detaches only that token, preserving constructor callbacks and all other owners. Application shutdown is idempotent and new work is rejected after disposal. Presentation configuration snapshots preserve the unowned base callback rather than capturing the composed owner chain. Source regressions were added but not run. Remaining acceptance: execute callback ordering/rollback and shared-owner replacement cases, verify full Application shutdown under active operations, and confirm project transitions continue for remaining callback owners. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.

### SH-12 — Recovery artifact operator management (2026-12-25)
- **Source implemented:** `RecoveryArtifactStore` provides managed catalog discovery, inspection through the canonical v1/v2 inspector, explicit export, confirmation-gated discard and preview-first retention cleanup.
- Malformed/unreadable artifacts remain visible and are never automatically pruned. Export refuses overwrite and destinations inside the managed recovery directory.
- Added `tests/application/test_recovery_artifact_store.py` and `audit/RECOVERY_ARTIFACT_OPERATOR_MANAGEMENT.md`; exported public service types from `core/application/__init__.py`.
- **Still open:** Application-owned directory composition, recovery-required operator UI, restart discovery, filesystem failure feedback, and operator acceptance. Source regressions are authored but not run. No runtime/GUI/CI checks were performed.


## 2026-12-25 — PR #1696 baseline migration and balance continuation

- Reconciled successor PR #2021 was merged into `main` at `e0c8456168ec28600606a7d069251be73bd42b10`.
- All 339 changed paths from PR #1696 were carried forward: 115 added and 224 modified; no file deletions. The newer seven-commit `main` history was retained, including SH-11/SH-12 audit records and both register histories.
- Original PR #1696 is closed as superseded, not represented as a GitHub merge. Its exact head `1f9f1f922e08bb10728c3a147a92701a2138a0d3` is preserved at `archive/pr-1696-pre-split-2026-12-25`.
- Balance work continues from `balance/engineering-workbench-continuation-2026-12-25`, based on the merged mainline. The remaining backlog is not declared complete; source-only work continues and runtime/GUI/test acceptance remains deferred.
- Integration evidence: PR #2021; merge commit `e0c8456168ec28600606a7d069251be73bd42b10`; staging snapshot `d954632e31ece704f3d04cbd71d5579caef31f3b`.
- Verification boundary: Git tree reconciliation and source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


## 2026-12-25 — Balance continuation PR opened

- Follow-up balance PR: https://github.com/SubhenduMishra29/GridForge/pull/2022 (Draft; base `main`, branch `balance/engineering-workbench-continuation-2026-12-25`).
- The PR carries forward the open work without treating source presence as acceptance. Priority remains common workbench interaction/ergonomics, SLD and Control gaps, Protection/IEC 61850, Studies/transient/Reports, Electrical CAD, Panel Design, Administration, then cross-workbench engineer journeys.
- This opening commit synchronizes migration records only; production implementation is to be advanced in bounded commits on this same PR. The backlog tasks remain open unless separately supported by source and acceptance evidence.


## 2026-12-25 — SH-12 candidate CommandManager ownership rollback correction

- Runtime replacement now snapshots the candidate CommandManager's pre-existing handler registry, pre-commit hook, history-scope provider, recovery snapshot provider and recovery directory before Application composition is installed.
- If later project-state activation setup fails after the candidate was composed, the candidate is restored to its exact prior composition instead of being cleared wholesale. This preserves unrelated candidate-owner handlers/callbacks while releasing Application-installed bindings.
- The lifecycle rollback closure applies the same candidate restoration before restoring the previous manager's captured ownership and Application runtime references.
- ProjectLifecycleService.dispose() also clears the retained rollback exception reference so its traceback cannot keep retired activation frames and their object graphs alive.
- Source-only correction; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending remaining callback/handler ownership review and authorized acceptance.
- Changed paths: core/application/bootstrap.py; core/application/project_lifecycle.py.


## 2026-12-25 — SH-12 exhaustive runtime ownership compensation

- Candidate-manager restoration now attempts every owned composition component independently and records failures instead of stopping after the first failed cleanup operation.
- Failed activation and later lifecycle rollback both restore Application runtime references in a finally path, even when candidate or previous-manager ownership restoration reports an error. Incomplete compensation is surfaced as an explicit RuntimeError with the failed ownership components; it is not silently swallowed.
- This closes the identified candidate cleanup gap for failures after runtime replacement but before activation returns its rollback callback, while preserving the candidate's unrelated pre-existing registry and callback state.
- Source-only inspection and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending full ownership inventory and authorized acceptance.
- Changed path: core/application/bootstrap.py.


## 2026-12-25 — SH-12 owner-aware candidate cleanup refinement

- Candidate rollback no longer restores its entire prior handler registry unconditionally. It removes only SLD/extension handler additions whose exact installed identities are still present, preserving later third-party registrations and replacements.
- Pre-commit, history-scope and recovery callbacks are restored only when the currently installed callback is still the exact Application-owned binding. A newer owner's replacement is left untouched.
- Compensation continues to attempt all independent cleanup operations and restores the previous Application runtime references in a finally path; incomplete cleanup is surfaced explicitly.
- Source-only correction; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending complete ownership inventory and authorized acceptance.
- Changed path: core/application/bootstrap.py.


## 2026-12-25 — SH-12 Application-owned CommandManager handler teardown

- Application now retains exact handler identities for SLD handlers, extension handlers and the initial composition-root handler registry. Runtime replacement refreshes the ownership ledger for the newly composed manager; lifecycle rollback restores the prior ledger together with the prior runtime references.
- Application.shutdown removes only handlers whose current registry values still match the recorded Application-owned identities. Later third-party registrations or replacements remain installed; externally supplied CommandManagers are not wholesale-cleared.
- This closes the source-identified handler-retention path in which bootstrap-created closures and SLD/extension adapters could remain reachable through an externally retained CommandManager after Application shutdown.
- Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending complete lifecycle/handler ownership inventory and authorized acceptance.
- Changed paths: core/application/application.py; core/application/bootstrap.py.


## 2026-12-25 — SH-12 owner-aware previous-manager restoration

- Runtime handoff rollback now restores prior CommandManager handlers only into vacant command types. Later third-party registrations or replacements on the retired manager are preserved.
- Previous pre-commit, history-scope and recovery callbacks are restored only when the corresponding slot remains vacant after handoff. This prevents rollback from overwriting a newer owner installed while the candidate runtime was active.
- Restoration attempts all independent components and returns explicit ownership errors to the caller; Application runtime references and handler-ownership ledgers are restored in the surrounding finally path.
- Source-only correction; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending full ownership inventory and authorized acceptance.
- Changed path: core/application/bootstrap.py.


## 2026-12-25 — SH-12 SLDService Application back-reference release

- Source inspection confirmed SLDService retained a strong _application reference and active presentation document. Added identity-checked detach_application(application), which clears both only when the supplied Application is still the attached owner.
- Application.shutdown now detaches the SLD service's Application/document references even if CommandManager handler-registry teardown raises, while preserving the service if another Application has since taken ownership.
- Combined with exact-identity handler removal, this closes the identified externally-retained SLDService → Application reference path at shutdown.
- Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-12 remains OPEN pending complete callback/reference inventory and authorized acceptance.
- Changed paths: core/application/application.py; core/application/services/sld_service.py.


## 2026-12-25 — SH-12 independent shutdown cleanup failure isolation

- Refactored `Application.shutdown()` so each independent teardown operation is attempted separately: Control cancellation; exact-identity CommandManager handler removal; pre-commit, history-scope and recovery callback detachment; SLDService back-reference release; MeasurementChannel sample/usage/solver/wiring callback detachment; instrumentation validators; temperature measurement-channel provider; StudyService; multi-plugin solver orchestrator; Control scheduler executor; DraftNetwork commit executor; and ProjectLifecycleService disposal.
- A failure in one callback or service teardown no longer skips later independent cleanup operations. Failures are retained with operation labels and surfaced together as a `BaseExceptionGroup` after all cleanup attempts.
- Existing ownership checks remain in force: handlers and callbacks are detached only when the currently installed binding is still owned by this Application. Replacement bindings from other owners are preserved.
- This is a source-level failure-isolation correction, not proof that every external service accepted teardown. SH-12 remains OPEN pending the remaining lifecycle/reference inventory and authorized acceptance.
- Static source fetch-back only. No tests, imports, compilation, lint, CI/workflows, startup, runtime, GUI or numerical checks were run.
- Changed path: `core/application/application.py`.


### SH-12 — Recovery artifact operator composition and retention confirmation correction (2026-12-25)
- Application now owns and exposes `RecoveryArtifactStore` using the exact recovery directory configured on CommandManager; the Help-menu action resolves the service through this Application property.
- Recovery retention deletion is bound to the exact reviewed preview paths and aborts without deleting if the eligible set changes after confirmation. The changed-preview text now renders actual line breaks.
- Catalog, read-only inspection, export, discard confirmation and retention preview/apply controls are source-composed. Recovery artifacts remain diagnostic evidence only and are never replayed into Core.
- **Still open:** source fetch-back of all final commits, filesystem permission/failure handling, concurrent filesystem mutation hardening, restart durability, authorized tests and operator GUI acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


## 2026-12-25 — SH-11 reference aliases and SLD-14/15 source reconciliation

- The 57-image archive contains 54 unique payloads; exact duplicate pairs 29/30, 35/36 and 51/52 are counted once, with 30/36/52 retained as aliases only. The reference matrix records the corrected family assignment; full-resolution rendered-screen comparison and GUI acceptance remain open.
- CT P1/P2 orientation mapping and intermediate-conductor projection are source-present. Integrated insertion lifecycle, rollback, deletion, undo/redo, save/reopen and engineer acceptance remain open.
- SLD-16 primary phase-to-earth remains blocked; SLD-18 is a provider-side contract proposal, not implementation approval.

## 2026-12-25 — SH-13 distributed conductor thermal model

- [ ] Complete engineer acceptance of the source-level distributed conductor thermal model. **PARTIAL — SOURCE:** conductor axial segmentation, segment-specific ambient/solar conditions, axial heat-conduction coupling, transient segment-temperature state, playback/read-model identity and generic dataclass persistence are present. Input validation rejects bool values for physical segment length, initial/segment temperatures, axial conductivity, metallic area, RMS current and integration duration.
- [ ] Complete broader thermal scope and engineering validation: neutral/PE/screen current and heating, parallel-bundle current sharing, transformer thermal models, temperature-to-electrical-network feedback, reference-case comparison, and authorized numerical/runtime/GUI acceptance. These are not claimed implemented by SH-13.
- Verification boundary: source-level review/fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-25 — SH-11 Control Function Block Diagram authoring

- [ ] Complete the FBD engineer journey and ergonomic authoring acceptance. **PARTIAL — SOURCE:** project-owned FBD document/page/node/typed-connection/IEC-variable contracts, reversible Application commands, canonical Control service/read models, compilation into the existing LogicEngine, variable input/output bindings, stale-definition diagnostics and a dedicated FBD tab alongside Ladder are present.
- [ ] Complete remaining FBD authoring and acceptance gaps: drag/drop/direct canvas editing and ergonomic routing; broader IEC port type support beyond the existing BOOL/DINT/REAL Control component signals; durable RETAIN project-package persistence, provenance, load validation and activation restore (in-memory scan-to-scan semantics are source-implemented); save/reopen and undo/redo engineer journeys; diagnostics/navigation and full cross-workbench acceptance.
- Verification boundary: source-level review/fetch-back only. The initial `_json_scalar` reference, Boolean coercions, permissive numeric/schema conversions and unvalidated runtime variable values were corrected before integration. No tests, imports, compilation, lint, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-25 — CAD-01 optional DWG export foundation

- [ ] Complete CAD-01 engineer acceptance and production symbol/export profile. **PARTIAL — SOURCE:** detached SLD and Control read-side snapshots, explicit coordinate-transform provenance, reviewed symbol registry, drawing-plan validation, optional ODA File Converter backend, DWG metadata round-trip verification, no-overwrite atomic publication and multi-drawing journaled workflow are present.
- [ ] Complete the wider Electrical CAD workbench: multi-page drawing authoring/editing, import and revision comparison, production symbol-library governance, Drawing Register transactional acceptance, and integration with Panel Design. This tranche adds operator recovery for schema-v2 export journals: read-only inspection, provenance reconstruction, hash-verified complete/rollback, and explicit idempotent Drawing Register commit/compensation callbacks. Schema-v1 journals remain manual-only; this does not implement a general CAD editor or 3D cabinet/panel design.
- [ ] Verify ODA File Converter installation/licensing and authorized export acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### SH-11 — FBD presentation-layout separation (partial; source-only, 2026-12-25)

- [x] Add a detached, immutable `ControlFBDLayout` value object keyed by document/page/node identity, with finite-coordinate validation and schema-v1 serialization.
- [x] Persist the layout separately at project-package top level; extract legacy FBD node coordinates when loading older packages; validate document and node references on load/save.
- [x] Install the layout inside project activation/rollback; capture a detached layout snapshot during save; project read-model coordinates from the Application-owned layout.
- [x] Add an Application-owned reversible/undoable `SetFBDNodePosition` command; route FBD add/update placement through the project layout, and reconcile node/page removal in the same Application transaction. **IMPLEMENTED — SOURCE ONLY:** displayed coordinates now come from `ControlFBDLayout`; workspace add/update writes neutral Core coordinates. Core x/y remains legacy compatibility pending full consumer/migration audit.
- [ ] Remove `x/y` from Core `FBDNode` only after the UI mutation path and legacy package migration are complete; retain deterministic migration/defaults.
- [ ] Complete save/reopen, old-package migration, full FBD engineer journeys and 57-image rendered reference comparison when runtime/GUI checks are authorized.

Current state is deliberately PARTIAL: the project-owned layout is now the edit/read-projection authority for FBD workspace add/update/remove and has an undoable Application command. Core `FBDNode.x/y` remains only as a legacy package/consumer compatibility field; coordinate removal is deferred until all persistence, clone, recovery and external consumers are reconciled. Direct canvas drag now reports node-position intent to `SetFBDNodePosition` and refreshes the Application read projection after commit; this is source-implemented only. RETAIN/expression semantics, migration/conflict/save-reopen acceptance and 57-image visual acceptance remain open. Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-25 — Sampling/filter and relay RMS conditioning (Issue #843)

- [x] Add typed sampling profile configuration (input sample rate, cutoff, odd FIR tap count, decimation and profile revision).
- [x] Add Blackman-windowed sinc FIR filtering before decimation, uniform-grid validation, warm-up suppression and explicit group-delay timestamps.
- [x] Add sliding RMS windows with integer sample-window validation and overflow-stable accumulation.
- [x] Add project-scoped Application conditioning lifecycle, activation rollback, producer adapters and SLD Inspector profile authoring.
- [x] Persist channel/profile bindings in project.json. The inventory is optional/default-empty for existing schema-12 projects; no schema migration was added because 11-to-12 is already used by engineering-report inventory.
- [ ] Wire conditioned RMS windows into the normal authenticated MeasurementChannel publication and Protection relay snapshot path. The conditioning service intentionally does not mutate channels or manufacture trust.
- [ ] Complete real solver waveform extraction/resampling and deployment DAQ adapters; confirm source clocks, CT/PT scaling and engineering units from explicit producer contracts.
- [ ] Model analog anti-alias front-end/ADC response separately; digital FIR cannot reverse aliasing already introduced before the supplied sample grid.
- [ ] Add undo/redo for engineer-authored sampling-profile changes and complete numerical reference, save/reopen, GUI, hardware and engineer-journey acceptance.

Source corrections before integration: FIR and RMS processors validate whole batches before advancing state; RMS uses scaled sum-of-squares; shared profile revision updates rebuild every affected pipeline; schema type is strict integer. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


## 2026-12-25 — SH-11 FBD RETAIN runtime-scan semantics (partial; source-only)

- [x] Remove blanket compile-time rejection of RETAIN-bound FBD variables while preserving existing graph and function-block contract validation.
- [x] Resolve un-driven input variables by explicit scan input → retained runtime value → authored initial value, with IEC type validation before port projection.
- [x] Capture effective retained inputs and driven outputs in ControlEngine-owned in-memory state without rewriting authored initial values.
- [x] Expose detached retained values and a contract-checked restore API; exclude constant variables and prune incompatible document/variable contracts.
- [x] Preserve the prior in-memory retained map through failed candidate project activation rollback.
- [ ] Add durable typed retained-value persistence with project/document/configuration provenance; validate on load and restore only after candidate Control runtime activation. Clone/fork must not carry state across project identity.
- [ ] Complete save/reopen, concurrent scan/save consistency, full IEC RETAIN behavior, expression-level variable resolution, and all FBD engineer journeys.

**Boundary:** retained state is in-memory only. It is committed after the full scan/interlock decision path; this tranche does not claim durable persistence or SH-11 acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-25 — Transient heterogeneous dynamic-component contract (Issue #1433; partial source integration)

- [x] Add versioned immutable dynamic-component identity, state descriptors, stage context, typed terminal outputs and initialization/equilibrium evidence.
- [x] Add deterministic mixed state layout and classical-machine compatibility adapter.
- [x] Resolve dynamic component terminal outputs only through exact (equipment_id, terminal_role) identity; detached bindings retain project, activation-generation, Bus and topology-revision provenance.
- [x] Extend DAE stage contexts with exact time and algebraic-voltage consistency checks.
- [x] Keep heterogeneous production injection fail-closed: TransientNetworkSolver still supports classical Norton sources only and rejects registered heterogeneous components.
- [ ] Implement typed current/base conversion, coupled algebraic/differential stage iteration, residual/convergence and rollback contracts before enabling heterogeneous network injection.
- [ ] Add production generator, motor and load dispatch, mixed reference cases, archive/provenance and end-to-end transient engineer acceptance.

**Boundary:** this contribution establishes contracts and mixed state/derivative assembly only. It does not implement production heterogeneous electrical network coupling or close Issue #1433. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-25 — Project revision history and detached merge (Issue #835; partial source integration)

- [x] Add immutable project-history records, SHA-256 content identity, explicit parent ancestry and self-contained revision archive in project.json.
- [x] Validate project/history identity, digest, archive head and complete ancestry on load; keep legacy schema-12 projects without history readable.
- [x] Append history revisions on save; reject stale external archive updates using exact archive ancestry comparison.
- [x] Strip revision ancestry when cloning/forking to a new project identity.
- [x] Add detached three-way snapshot comparison with identity-aware Core/SLD collections and explicit BASELINE/INCOMING conflict resolution; no numeric blending or positional merge of unknown arrays.
- [x] Add unique common-ancestor DAG resolution and detached canonical/Core candidate validation.
- [x] Add Application/Lifecycle preview and guarded two-parent activation APIs; reject unsaved active project/workspace state and mark successful in-memory merge dirty until saved.
- [ ] Add guided branch creation and import an incoming package's complete revision DAG with identity/collision validation; then preview cross-package branch tips.
- [x] Add File-menu revision selector, conflict sandbox, explicit Baseline/Incoming decision UI and side-by-side detached read-only SLD comparison/highlighting (source integration only; interactive acceptance deferred).
- [ ] Complete save/close/reopen and interrupted-save acceptance for merge ancestry, plus merge-specific undo/redo, archive compaction/retention and cross-process atomic compare-and-swap.

**Boundary:** the core source APIs and package-history persistence are integrated in this tranche; UI and cross-package incoming-history import are not. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-11 — FBD scoped references and bounded expression authoring (2026-12-25; source-only)

- [x] Integrate stable page/node-scoped variable resolution with instance-local → page → program → global precedence.
- [x] Integrate the immutable typed numeric/BOOL expression AST/compiler/evaluator; identifiers resolve to stable variable IDs and unsupported syntax fails closed.
- [x] Bound authoring/evaluation resource use: 4096 source characters, 512 tokens/evaluated AST nodes and 64 nested expression levels; validate integer values against IEC integer ranges and reject malformed AST shapes/operators.
- [ ] Add persisted expression bindings to the FBD engineering document with schema migration and project save/load provenance.
- [ ] Build driven-variable dependency ordering and cycle diagnostics; integrate expression evaluation through the existing canonical LogicEngine path without introducing a second engine or changing scan/interlock/RETAIN commit semantics.
- [ ] Complete IEC type promotion/overflow semantics, function-block instance-memory/RETAIN semantics, concurrent-editor conflict behavior, save/close/reopen and 57-image rendered acceptance.

**Boundary:** expression parsing/evaluation is a bounded authoring primitive only; it is not connected to FBDNode persistence or LogicEngine scan execution. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-11 — persisted FBD expression bindings (2026-12-25; source-only)

- [x] Add stable expression binding identity, target variable ID, page/node lexical context and source expression.
- [x] Upgrade FBD document schema to v2; migrate schema-v1 documents in memory with an empty expression-binding collection.
- [x] Compile/type-check each binding during document validation; reject unknown references, duplicate expression IDs/targets, constant targets, duplicate output/expression drivers, scope-owner mismatches and result/target IEC type mismatches.
- [x] Persist expression bindings through the existing canonical `ControlConfiguration.fbd_document` serialization path; retain one aggregate owner rather than adding a duplicate project-root FBD key.
- [ ] Wire the aggregate into Application activation, command mutations, undo/redo, save snapshot fencing and rollback.
- [ ] Implement driven-variable dependency ordering/cycle diagnostics and canonical LogicEngine scan execution.
- [ ] Complete actual save/close/reopen, interrupted-save, concurrent-editor and 57-image GUI acceptance.

**Boundary:** schema/persistence model only. Expression bindings are not yet wired into Application command lifecycle or LogicEngine scan execution. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-11 — FBD expression command and dependency-plan foundation (2026-12-25; source-only)

- [x] Add dedicated upsert/remove FBD expression-binding commands and route them through the canonical Control command registry.
- [x] Mutate expressions through the existing FBD aggregate transaction/undo boundary.
- [x] Cascade expression bindings when their owning page/node is removed; reject variable deletion while expressions target or reference it.
- [x] Compile a deterministic expression dependency order using stable variable IDs and reject cycles with an explicit cycle path during document validation.
- [ ] Consume the dependency plan during the canonical LogicEngine scan and publish computed values atomically with the scan/interlock/RETAIN commit.
- [ ] Complete type promotion/overflow, function-block instance memory, concurrent-editor conflicts, save/close/reopen and 57-image rendered acceptance.

**Boundary:** authoring commands and cycle-safe dependency planning are integrated; expression results are not yet evaluated as part of the LogicEngine scan. Source-only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-11 — FBD expression scan integration (2026-12-25; source-only)

- [x] Require expression targets to be bound to FBD function-block input ports and reject function-block output variables as pre-scan expression dependencies.
- [x] Evaluate expression bindings using the bounded deterministic dependency plan; report cyclic dependency paths and missing source values.
- [x] Resolve source values from explicit FBD inputs, project RETAIN state or authored initial values, then type-check each computed target.
- [x] Inject computed values through the existing FBD-to-LogicEngine input mapping; reject external overrides of expression-driven targets.
- [x] Include computed expression values in Control cycle metadata. RETAIN values remain committed only after the complete Control evaluation reaches its existing commit point.
- [ ] Support deliberate same-scan expressions driven by LogicEngine outputs through a staged multi-pass graph executor (not implemented; current boundary rejects this dependency).
- [ ] Complete LogicEngine failure rollback guarantees, save/close/reopen, interrupted-save and concurrent-editor acceptance; actual tests/GUI acceptance remain pending.

**Boundary:** expression bindings drive pre-scan function-block inputs only. Function-block outputs are unavailable as expression sources in the same scan. Source-only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

- Numeric expression assignment permits numeric-to-numeric results only; target IEC range/type validation is applied before scan admission.


### SH-11 — FBD expression pre-scan execution (2026-12-25; source-only)

- [x] Evaluate the deterministic dependency plan in the canonical ControlEngine path before the single LogicEngine scan; inject expression targets into the existing FBD input map and include computed RETAIN values in the existing post-success commit.
- [x] Require expression targets to be bound to function-block inputs; reject references to function-block output variables and reject caller overrides of expression-driven targets.
- [ ] Support expressions that depend on function-block output values within the same scan; current pre-scan design rejects those references.

**Scan-phase boundary:** expression values are computed by ControlConfiguration before the canonical LogicEngine scan, then supplied as ordinary FBD input values. This is not a second logic engine. Function-block output-dependent expressions need a later graph-integrated or phased scan design; they are rejected rather than evaluated against stale values.


### SH-11 — FBD RETAIN project-package persistence (selectively reconciled to current #2022; 2026-12-25)

- [x] Add typed `ControlRuntimeStateSnapshot` with project ID, source activation generation, FBD document ID, canonical Control-configuration digest and explicitly RETAIN-bound variable values.
- [x] Capture Control configuration, signal mapping, separate FBD layout and RETAIN values under one Application execution-lock interval; the existing lifecycle post-write snapshot comparison remains the save-consistency gate.
- [x] Load and validate the optional `control_runtime_state` member; schema-12 projects without it remain compatible. Restore values only after the candidate ControlEngine is configured.
- [x] Drop runtime snapshots during project clone/fork. Activation rollback restores the previous Control configuration and its exact prior RETAIN map.
- [x] Reconcile the ControlEngine RETAIN contract before exposing the detached value snapshot.
- [ ] Complete actual save/close/reopen and interrupted-save acceptance; function-block internal-memory RETAIN; concurrent-editor conflict semantics; and 57-image rendered comparison/GUI acceptance.

**Boundary:** This persists only explicitly bound FBD variable RETAIN values, not generic LogicEngine state, timers or arbitrary function-block instance memory. Source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


## 2026-12-26 — CAD-02 detached drawing-plan revision comparison

- [x] Add immutable deterministic comparison for two existing `DrawingPlan` snapshots, matched only by stable entity identity.
- [x] Report added, removed and modified entities with exact changed fields; report title-block/schema/symbol-profile field changes separately.
- [x] Reject cross-project/source/document/drawing comparisons and coordinate-system/unit mismatches; no geometric tolerance or connectivity inference.
- [ ] Implement approved DWG/DXF import and parser provenance, persistent multi-page drawing authoring/revision lifecycle, Drawing Register Application authority and Panel Design integration.
- **Boundary:** this is a detached plan-to-plan comparison primitive only. It is not a file importer, project persistence feature, CAD editor, merge engine or engineering-topology validator. Source-only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CAD-01/02 — DWG export recovery and drawing-plan revision comparison (2026-12-26)

- [x] Selectively integrated Panda PR #2070 into the #2022 continuation branch. CAD-01 adds schema-v2 recovery journals, read-only inspection, explicit completion/rollback, file provenance, size/hash checks and explicit Drawing Register callbacks.
- [x] CAD-02 adds deterministic comparison of detached DrawingPlan revisions by stable entity identity and rejects cross-project/source/document/drawing or coordinate-frame mismatches.
- [x] Corrected terminal journal replay: COMPLETE and ROLLED_BACK journals are rejected before callbacks or filesystem changes.
- [x] Enforced consistency between journal state, commit/compensation flags and per-drawing publication flags.
- [x] Persisted successful Drawing Register compensation as RECOVERY_REQUIRED before artifact deletion; retry resumes rollback without replaying confirmed compensation.
- [ ] Add/complete focused recovery-state regression coverage and run it only after the source-only restriction is lifted.
- [ ] Complete DWG/DXF import, Application-owned Drawing Register persistence/commands, multi-page CAD lifecycle, panel design and production symbol/ODA acceptance.

**Boundary:** #2063's lexical resolver was not ported: the current #2022 FBD expression implementation already calls FBDDocument.resolve_variable_reference and includes stronger bounded parsing, evaluation validation and dependency planning. #2063's older expression file would overwrite/regress that implementation. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Issue #1203 — CT physical secondary circuit Properties editor (selective #2065 transfer)
- [x] Add a dedicated Application-backed CT S1/S2 physical secondary circuit editor to the existing Properties Inspector.
- [x] Author ordered active CableCore/PanelWire routes, declared circuit state, exact shorting-link accessory/terminal points, and optional four-point test-disconnect arrangement using the existing Core model and Application inventory APIs.
- [x] Bind/unbind the panel's Application event subscription with Properties runtime lifecycle; hide it for non-CT selections and creation drafts.
- [x] Preserve shorting-link and test-disconnect terminal-point choices scoped to their selected accessories; explicitly refresh dependent choices when starting a new circuit.
- [ ] Complete CT schedule/export integration, save/close/reopen and engineer-journey acceptance.

**Boundary:** selective source transfer from PR #2065 only; no duplicate Core model, persistence path or service was added. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or engineering checks were run.


### Issue #1203 — MeasurementChannel signal and physical-carrier authoring (selective #2065 transfer)
- [x] Create SignalDefinition only from one uniquely resolved configured MeasurementChannel with canonical source equipment/terminal identity.
- [x] Preserve exact configured phase and unit; reject unsupported types; allocate SIGNAL tags through the Application project tag policy.
- [x] Bind existing logical signals explicitly to active CableCore/PanelWire records with selected direction; reject duplicates and retired/replaced carriers.
- [ ] Add/complete exact Control and Protection consumer endpoint authoring, revision/removal and atomic cross-workbench reconciliation.
- [ ] Complete multi-hop route commissioning, cross-canvas trace/highlight, schedules/export and save/close/reopen acceptance.

**Boundary:** UI source authoring only was transferred in this slice. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or engineering checks were run.


### Issue #1203 — Control/Protection endpoint lifecycle, physical-route provenance and schedules (selective #1554 transfer)
- [x] Add one shared-transaction command for Control mapping + physical endpoint creation.
- [x] Add Application lifecycle APIs for Control/Protection endpoint revision/removal with exact consumer identity checks.
- [x] Add service-level endpoint revision to an exact active terminal point and active terminal block.
- [x] Materialize ordered physical route evidence with carrier/hop lifecycle validation, accessory scope and parallel-edge ambiguity detection.
- [x] Add CT secondary-circuit and endpoint-reconciliation schedule projections.
- [x] Add deterministic CSV export for all wiring schedules plus a completeness report; stage/publish without overwriting existing files and roll back partial publication on exceptions or interruption.
- [ ] Complete Control and Protection endpoint authoring/revision/removal UI and cross-workbench reconciliation display/navigation.
- [ ] Complete multi-hop route commissioning, export/persistence regression coverage, save/close/reopen and engineer-journey acceptance.

**Boundary:** selective core/Application/schedule/export transfer from #1554. The PR remains open while the remaining Control/Protection UI and provenance surfaces are reconciled. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or engineering checks were run.


### Issue #1203 — Control/Protection endpoint authoring and reconciliation UI (selective #1554 transfer)
- [x] Add explicit Protection RelayInput endpoint authoring with exact ProtectionMeasurementBinding + MeasurementChannel + active physical sink identity; enforce exact signal type, phase and unit.
- [x] Add explicit Control component/input endpoint authoring with canonical Control mapping and physical sink; enforce exact type, phase and unit with no implicit conversion.
- [x] Use one shared transaction for Control mapping + endpoint creation; add Control/Protection sink revision and endpoint removal controls.
- [x] Show endpoint resolution status/diagnostics in Control and Protection Inspectors, including unresolved physical paths.
- [x] Show ordered physical carrier/accessory route and stable hop IDs in read-only provenance output.
- [x] Refresh SLD endpoint authoring selectors after mutations.
- [ ] Wire the shared InstrumentationWiringNavigator from the host composition root into SLD, Control and Protection workspaces; verify reverse navigation and stale-target revalidation.
- [ ] Complete end-to-end route/endpoint lifecycle regression coverage, export acceptance, save/close/reopen and engineer-journey acceptance.

**Boundary:** source integration and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or engineering checks were run.


### Issue #1203 / SLD boundary — remaining selective #1554 source reconciliation
- [x] Preserve SLD connection undo across Draft→Core owner-ID remapping using stable topology signatures and exact terminal-point identity.
- [x] Compare nullable terminal_point_id in Core-to-SLD endpoint association validation.
- [x] Add deterministic terminal accessory schedule projection with explicit continuity/lifecycle states and no inferred conductivity.
- [x] Confirmed current #2022 already contains canonical DraftNetwork value normalization, expanded instrumentation event sections, PT/CVT shunt handler forwarding, CT/PT terminal aliases and terminal_point_id migration support; no duplicate changes needed.
- [ ] Retain and port #1554 regression test additions only after tests are authorized; runtime engineering smoke remains deferred.

**Boundary:** source corrections/fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Dynamics foundation — PR #1694 reconciliation
- [x] Verified all eight PR #1694 production files are byte-identical to current #2022 source; no duplicate port required.
- [x] Closed PR #1694 as already integrated in production source; regression tests remain deferred.
- [ ] Implement production heterogeneous network coupling and terminal current injection using the existing versioned DynamicComponent contract.
- [ ] Adapt useful PR #1628 generator/load model and network-stage work to the canonical versioned contract; do not replace it with the alternate unversioned contract.
- [ ] Complete accepted/rejected-step, study archive, regression and engineer-journey acceptance after authorization.

**Boundary:** source comparison only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Project physical instrumentation — selective PR #1628 source integration
- [x] Add Core physical measurement source/interface/reference/installation records and immutable project inventory aggregate.
- [x] Add transactional ProjectInstrumentationService commands, active project/network fencing, target validation, undo and active-channel transition protection.
- [x] Add physical-source MeasurementChannel provisioning, exact source/interface/installation binding, declared unit/phase/signal-kind validation, producer/timestamp/staleness requirements and source min/max sample validation.
- [x] Integrate Application/bootstrap activation, rollback, channel-provider binding and project save/load/duplicate lifecycle.
- [x] Advance project schema to 13 with explicit schema 12→13 empty-inventory migration; preserve old history digest verification and append migrated data as a new revision on save.
- [ ] Build the physical source/interface/installation authoring UI and read-only project inventory projections/events.
- [ ] Add end-to-end source add/update/remove, MeasurementChannel create/update/delete, persistence and undo/redo regression coverage after tests are authorized.

### Dynamics — PR #1628 reconciliation boundary
- [x] Reject wholesale replacement of the existing versioned #1694 DynamicComponent contract with PR #1628's incompatible unversioned contract.
- [ ] Adapt useful PR #1628 network-stage coupling and generator/load model physics to the canonical versioned contract and DAE solver; preserve typed terminal identity, accepted/rejected-step semantics and project/topology provenance.
- [ ] Complete production heterogeneous network current injection and generator/load study orchestration.
- [ ] Add regression tests and engineering acceptance after authorization.

**Boundary:** source integration and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### MeasurementChannel configured clock-domain integrity
- [x] Preserve immutable configured_timestamp_domain independently of live sample timestamp_domain; reset clears only live sample state.
- [x] Validate each published sample against the configured trusted clock domain and persist the configured domain in channel definitions.
- [ ] Add first-sample-after-activation, reset/recommissioning, and save/close/reopen regression coverage after tests are authorized.


### Mainline reconciliation — 2026-12-26
- Integrated the mainline `SelectionProjectionCoordinator.__init__` syntax correction into this continuation; duplicate keyword-only marker removed.
- Confirmed `terminal_point_id` endpoint projection metadata is already present.
- Retained the continuation's Core measurement-domain instrumentation ownership; `core/application/instrumentation.py` remains a compatibility export to `core.measurement.project_instrumentation` rather than reverting to the older Application-owned implementation on main.
- Retained the continuation's newer owner-aware `Application.shutdown` cleanup implementation; the older mainline nested `try/finally` correction is superseded by this implementation.
### Application shutdown syntax correction (2026-12-25)
- Corrected the malformed nested `try/finally` structure in `Application.shutdown`; solver-orchestrator closure now has a correctly paired `finally`, followed by guaranteed Control scheduler and commit executor teardown.
- Source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control interlock syntax correction — 2026-12-26
- [x] Restore the missing colon in `InterlockResult.__post_init__` in `core/control/interlock.py` on both `main` and the engineering-workbench continuation branch.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Earth-return comparison CSV syntax correction — 2026-12-26
- [x] Replace the two literal `\\n` sequences embedded in the `columns` tuple in `core/application/read_service.py` with actual Python source line breaks on `main` and the engineering-workbench continuation branch.
- [ ] Re-run the user's local application only when explicitly authorized; this source correction is fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control workspace diagnostic method syntax correction — 2026-12-26
- [x] Repair the split `_diagnostic_cycle_is_current` declaration in `ui/control/control_workspace.py` on `main` so the parameter list follows the function name on the definition line.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Library workspace checkbox initialization syntax correction — 2026-12-26
- [x] Restore the `_branch_clear_conductor_system = QCheckBox(...)` constructor block and place accessibility/focus calls after construction on `main` and the engineering-workbench continuation branch.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-27 Qt layout-warning reconciliation
- [x] Trace and correct `QLayout: Attempting to add QLayout ... to QWidget ... which already has a layout` and `QLayout::addChildLayout: layout QFormLayout ... already has a parent`: `ui/editors/library/library_workspace_view.py` constructed `_branch_editor_form` with `_branch_editor` as parent, then created a second `QVBoxLayout(_branch_editor)` and attempted to add the already-parented form. The form is now parentless at construction and is inserted once into the vertical layout. Commit: `84865d1cc1892d61da9a460917bfd4e17f4e4568`.
- [ ] Confirm the Control focus-order correction is carried by the mainline base during reconciliation; the continuation's older `ControlWorkspace` does not contain the offending cross-window focus sequence.
- **Verification:** source-only; runtime warning clearance remains unverified pending the user's authorized local run.

## 2026-12-27 Phase-domain project-scope correction
- [x] Reconcile `ui/phase_domain/phase_domain_conductor_panel.py`: continuation `refresh()` invoked missing `_project_scope_is_current()`, causing the reported AttributeError when the panel was bound/refreshed.
- [x] Add the shared project-scope predicate using `is_project_activation_current()` and make mutation guard delegate to it, keeping read/refresh and write guards on one activation contract. Commit: `9184dc8f37b9d6003a26a6ac6b9d9c86d4173daa`.
- **Verification:** source-only fetch-back; runtime acceptance deferred. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.

## 2026-12-27 mainline source reconciliation — instrumentation ownership
- [x] Confirm CT transient editor initialization ordering is already corrected in the continuation; no duplicate patch required.
- [x] Correct the missing phase-domain refresh scope predicate in the continuation (see `9184dc8f37b9d6003a26a6ac6b9d9c86d4173daa`).
- [x] Compare mainline `core/application/instrumentation.py` against the continuation's `core/measurement/project_instrumentation.py` and `core/application/instrumentation.py` compatibility export. The immutable collection and target validator are the same Core measurement-domain contract; mainline's new Application-layer module duplicates that Core value object. Do not port it wholesale or move Core ownership into Application. Retain the continuation's Core aggregate and Application service boundary pending full consumer audit.
- [ ] Reconcile remaining mainline-only changes in `core/application/application.py`, `bootstrap.py`, `read_service.py`, and validation services by behavior/contract rather than copying files wholesale.

## 2026-12-27 Application/bootstrap reconciliation decision
- [x] Compare mainline and continuation project-save locking and activation fencing. Continuation already has `_execution_lock`, `_commit_state_lock`, in-flight commit/save rejection, revision/activation consistency checks, and additionally supports history-parent revision IDs.
- [x] Preserve continuation's seven-element Control persistence snapshot (configuration, signal mapping, FBD layout and runtime state) and its broader project persistence payload (instrumentation, sampling filters, project history/archive and engineering reports). Mainline's five-element snapshot is narrower and must not overwrite it.
- [x] Preserve continuation's identity-aware CommandManager handoff/rollback. It tracks bootstrap/SLD bindings and restores/releases handlers and callbacks conditionally, retaining newer or third-party replacements. Mainline's simpler whole-registry restore/release is not a safe substitute for the continuation's external-manager ownership contract.
- [x] Decision: no wholesale port of mainline `application.py` or `bootstrap.py`; keep the continuation's richer implementation. Mainline-only lifecycle refinements remain candidate-specific and require separate behavior evidence before porting.
- **Verification:** source-level comparison only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.

## 2026-12-27 — CAD Drawing Register Application composition
- [x] Wire `DrawingRegisterCommandHandlers` through `register_extension_handler_factory` so each candidate CommandManager receives a fresh lifecycle-bound handler.
- [x] Expose `DrawingRegisterApplicationService` through `application.drawing_register_service`, executing mutations via `Application.execute`.
- [x] Pass the lifecycle-owned `drawing_register` snapshot through the bootstrap saver into canonical project persistence.
- [x] Keep `core.cad.drawing_register` as the canonical domain owner; the Application command/service layer coordinates mutations and the DWG plugin remains an exporter.
- [ ] Selectively integrate and reconcile verified DWG publication artifact metadata, recovery journal and idempotent commit/compensation callbacks from Panda PR #2077.
- [ ] Reconcile duplicate #2076 domain/API implementation without introducing a second Drawing Register authority.
- **Verification:** source fetch-back only. Tests in contribution branches were not executed; no imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — CAD-03D verified DWG publication / Drawing Register acceptance
- [x] Integrate `ApplicationDrawingRegisterAdapter` on the canonical `core.cad.drawing_register` contract; verify project identity, activation generation, source revision, source kind/document identity and title-block project provenance before acceptance.
- [x] Require a final regular, non-symlink, non-empty DWG; calculate and compare exact artifact size and SHA-256 evidence before creating a record.
- [x] Commit all records in one reversible `SetDrawingRegisterCommand` through `Application.execute`; make replay idempotent and compensation remove only exact matching records.
- [x] Carry export ID, immutable drawing metadata and artifact integrity through DWG service, staged workflow and recovery journal reconstruction.
- [ ] Add/port regression tests later when test execution and test-scope changes are authorized; contributor tests remain unexecuted and are not claimed as accepted.
- [ ] Implement canonical Drawing Register read projection, semantic event and workspace surface.
- [ ] Implement separately governed drawing approval/issue workflow; DWG export must not grant Approved or As Built status.
- [ ] Complete multi-page drawing authoring and CAD-to-Panel Design integration.
- [ ] Reconcile PR #2076 duplicate Application-layer implementation and PR #2077 remaining unique changes; do not merge either branch wholesale.
- **Verification:** source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.

## 2026-12-27 — SLD first-use PR #1528 selective reconciliation
- [x] Port the missing DraftNetwork terminal-occupancy check into `validate_connection_candidate`; retain existing Core terminal occupancy validation and current import/architecture. Commit: `8cf66e89b9a009fbfc857d54aedd8bc80130512a`.
- [x] Reject wholesale PR #1528 editor-host/SLD-editor replacement: its 104-commit head is 862 commits behind the current continuation and its `EngineeringEditorHost` changes remove newer transactional activation/rollback and style-token behavior already present in #2022.
- [ ] Reconcile remaining genuinely unique SLD route editing, canvas selection and first-use composition improvements individually against current source; do not copy the 25-file PR as a unit.
- **Verification:** source-only; tests and GUI journeys deferred.


## 2026-12-27 — PR #1398 Line/Cable physical conductor configuration (GF-MASTER-0163)
- [x] Keep `core.model.conductor.BranchConductorSystem` as the single canonical physical conductor model; no duplicate applicability/configuration domain was introduced.
- [x] Add Core's complete declared configuration read contract, preserving explicit conductor identity/order, series impedance matrix, optional shunt matrix, length and source reference without synthesizing absent values.
- [x] Extend Application engineering preparation to convert editor mappings into typed Core conductor/thermal values; reject unknown fields and incomplete thermal records through the Core contract; synchronize Cable aggregate length and conductor count from the submitted typed system.
- [x] Project complete physical conductor configuration for both Line and Cable read models and mount the shared structured inventory/thermal/matrix editor in the Properties panel.
- [ ] Reconcile paired endpoint replacement and canonical Bus attachment read projection as a separate transaction/topology tranche.
- [ ] Reconcile equipment-local and network-wide study applicability reporting and Study Cases presentation; keep whole-study readiness under StudyPreparationService.
- [ ] Complete palette-time conductor authoring/catalogue integration, persistence round-trip, undo/redo, runtime Qt and engineer acceptance.
- **Verification:** GitHub source fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/persistence/undo-redo/solver checks.


## 2026-12-27 — PR #1398 Line/Cable study-data applicability (GF-MASTER-0164)
- [x] Add equipment-local Line/Cable diagnostics for scalar power-flow data, 3PH/LL sequence preparation, explicit zero-sequence requirements for ground-involving unbalanced faults, phase-domain physical conductor data, thermal completeness and optional shunt-admittance availability.
- [x] Add deterministic network aggregation with active/total branch counts and equipment-specific findings; keep whole-study readiness explicitly `NOT_ASSESSED`.
- [x] Expose the report through NetworkReadService and the public Application read boundary; add StudyCaseController mapping for Power Flow, 3PH, LL, LG and LLG.
- [x] Display the coverage report in the Study Cases explorer without disabling Run Study or replacing StudyPreparationService validation.
- [ ] Add refresh/event wiring for every equipment/topology mutation and ensure the Study Cases report stays synchronized with project activation.
- [ ] Complete endpoint replacement read projection/command workflow separately; validate all canonical topology/attachment semantics before integrating that tranche.
- [ ] Complete source regressions, numerical reference comparisons and GUI/engineer acceptance when authorized.
- **Verification:** static GitHub fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.


## 2026-12-27 — PR #1398 endpoint replacement — BLOCKED PENDING TOPOLOGY CONTRACT (GF-MASTER-0165)
- [x] Audit contributor implementation against canonical endpoint and topology contracts.
- [x] Identify the unresolved identity boundary: Bus EndpointReference carries `attachment_id`, but `EndpointResolver` resolves to the Bus object and Core `Terminal.attach` stores only that Bus object.
- [x] Identify that the proposed service updates terminal bindings and invalidates topology but does not replace the corresponding canonical Simple Wire ConnectivityStore edges/Bus attachment identities; read-after-write can therefore remain stale.
- [x] Identify that comparing resolved Bus objects by identity can collapse two distinct attachment slots belonging to the same Bus.
- [ ] Redesign paired replacement as one atomic Application transaction over both terminal bindings and canonical Simple Wire topology/attachment identities; preserve one undo/redo unit and optimistic concurrency checks.
- [ ] Add read-after-write projection consistency and rollback/fault-injection regressions when tests are authorized.
- **Decision:** do not port the PR #1398 endpoint replacement code or close its PR on the strength of its current implementation.


## 2026-12-27 — PR #1682 Madhuri startup/phase-domain/exchange reconciliation (GF-MASTER-0166)
- [x] Refresh live PR metadata and changed-file inventory; contribution is 67 commits / 31 files, sourced from Madhuri's fork, based on the continuation snapshot.
- [x] Compare the production changes against current #2022 continuation. Network Exchange and Power Flow exchange source modules are byte-identical; phase-domain network exports and generator incremental solver are byte-identical.
- [x] Confirm cycle-safe immutable read-model freezing, CVT enum alias, command-history scope provider, runtime ownership rollback, DraftNetwork ValidationError compatibility, workspace adapter alias, SymbolBase serialization normalization, CanvasHitTarget identity compatibility, transient telemetry optional channels and playback scene property access are already represented in current continuation.
- [x] Avoid duplicate/older production-code ports; current continuation has additional surrounding Application/read-service/workspace implementation.
- [x] Keep PR-specific tests for later test tranche and do not port contributor workflow changes under the no-CI/workflow-change restriction.
- [ ] Later reconcile the 11 focused regression-test changes against the current source contracts and baseline; attribute reported full-suite failures against a verified baseline.
- [ ] Preserve PR #1682 open until test-source reconciliation and authorized acceptance; do not merge or close it now.
- **Verification:** source comparison and fetch-back only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.


## 2026-12-27 — PR #1628 instrumentation/dynamics reconciliation (GF-MASTER-0167)
- [x] Refresh live PR metadata and file inventory: open Draft; 111 commits, 78 files; fork source branch is 688 commits behind the continuation snapshot.
- [x] Confirm physical measurement source model is byte-identical; project instrumentation service, MeasurementChannel service and persistence migration in #2022 are larger/newer than the contributor snapshots. Preserve the continuation implementation.
- [x] Compare dynamics APIs: contributor `DynamicComponentInputs` / `DynamicTerminalInjection` contract is incompatible with the versioned #2022 `DynamicComponentIdentity`, `DynamicStageContext`, `DynamicTerminalOutput`, `DynamicComponentEvaluation`, `DynamicInitializationResult` and typed `DynamicTerminalIdentity` contract.
- [x] Confirm contributor `component_assembly`, `network_coupling`, generator network-stage adapter and generator/load/motor plugin adapters are not present on continuation and must not be copied without API adaptation.
- [x] Preserve current DAESolver/versioned component contract as the only dynamics composition authority.
- [ ] Adapt generator controller/AVR/GGOV1, motor and load physical models to current DynamicComponent protocol and accepted/rejected-step semantics.
- [ ] Design and implement network-stage algebraic coupling through the canonical DAE/solver interface, preserving project/activation/topology provenance and exact Core terminal identities.
- [ ] Add physical source inventory UI/read projections/events and end-to-end instrumentation journeys in later tranches.
- [ ] Preserve PR #1628 tests for later regression reconciliation; no tests or workflows copied.
- **Verification:** source fetch/contract comparison only. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.


## 2026-12-27 — SH-11 FBD expression and retained-state reconciliation
- [x] Confirm stable scoped FBD variable resolution, expression binding persistence, typed bounded expression parsing/evaluation, deterministic dependency planning and cycle diagnostics are present in the #2022 continuation.
- [x] Correct core/control/fbd_expression.py so STRING and temporal variables are rejected during expression compilation; the evaluator's supported contract is BOOL/numeric IEC types only.
- [x] Reconcile FBD RETAIN status: RETAIN-bound variable values are persisted in the optional project control_runtime_state snapshot and restored after candidate Control runtime configuration; arbitrary function-block instance memory is not persisted.
- [ ] Implement future FBD schema/function-block definition migrations and concurrent-editor revision/conflict semantics.
- [ ] Complete authorized project save/close/reopen, runtime, GUI and FBD engineer-journey acceptance.
- [ ] Complete the SH-11 57-image reference-to-rendered-screen comparison; 57 archive entries contain 54 unique payloads (duplicate aliases 29/30, 35/36, 51/52). Family/source mapping is documented, but per-screen rendered comparison and discrepancy acceptance remain incomplete.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — CAD-03D Drawing Register project persistence reconciliation
- [x] Confirm #2022 already contains the canonical Core CAD DrawingRegister, Application command/handler/service, ProjectLifecycleService ownership and DWG export service/workflow/adapter.
- [x] Correct the missing persistence boundary: LoadedProject decodes the optional project drawing_register; legacy packages default to an empty project-owned register; project identity/schema are validated.
- [x] Add typed/mapping DrawingRegister input to ProjectPersistenceService.save, validate project ownership, serialize the register into project.json and include it in the canonical project-field allow-list/history snapshot.
- [x] Confirm ProjectLifecycleService already supplies the register to the save snapshot and restores it from LoadedProject during activation/rollback.
- [ ] Reconcile and selectively port Panda PR #2077 regression tests after tests are authorized; do not merge its 58-commit-behind branch wholesale.
- [ ] Implement the canonical Drawing Register read projection, semantic event and workspace surface; complete governed approval workflow, multi-page drawing authoring and CAD-to-Panel Design integration.
- [ ] Complete authorized save/close/reopen, DWG publication recovery and GUI acceptance.
- **Verification:** source fetch-back/static contract inspection only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — SH-11 57-image archive reinspection and classification correction
- [x] Re-open original Library archive 57-images.zip; verify 57 entries, 54 unique payloads and exact duplicate pairs 29/30, 35/36 and 51/52 by SHA-256.
- [x] Correct stale/conflicting family assignments: 35/36 Protection TCC; 51/52 short-circuit device-duty output; 22 hybrid SLD/transient stability; 2/41 electrical CAD/wiring; 18 SLD; 39 user administration; 40 3D panel/cabinet; 20 short-circuit fault-location; 42 standalone Protection coordination; 47 Protection TCC.
- [x] Replace the top-level family inventory with six corrected families covering all 54 unique payloads and clarify duplicate aliases in audit/SH11_REFERENCE_SCREEN_MATRIX.md.
- [ ] Map every unique reference to the exact GridForge screen/class and record concrete source-level parity gaps without inferring behavior from contact-sheet scale.
- [ ] Compare each reference against current rendered GridForge screenshots and complete authorized GUI acceptance; family classification is not visual equivalence.
- **Verification:** original archive SHA-256 inventory and contact-sheet/full-resolution image inspection; source matrix fetch-back. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


## 2026-12-27 Qt focus traversal window-boundary correction
- [x] Guard dynamic tab-order sequences in phase-domain conductor, Control Inspector, Protection workspace, SLD Properties Inspector and Library workspace; call `QWidget.setTabOrder` only when `previous.window() is current.window()`.
- [x] Preserve valid intra-window tab links and avoid invalid cross-window links that emit `QWidget::setTabOrder: 'first' and 'second' must be in the same window`.
- [x] Confirm the Library branch-editor `QFormLayout` is already constructed without a parent and attached exactly once to the branch editor's `QVBoxLayout`; no additional layout change was necessary.
- [ ] User-authorized local run required to confirm all three Qt warnings are absent; source fetch-back is not runtime acceptance.
- **Verification:** source-only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — SH-11 duplicate workspace navigation correction
- [x] Identify duplicate navigation composition: `MainWindow.configure_workspace_navigation()` already creates the canonical Engineering Workspaces toolbar, while `ShellPlugin.create_header_widget()` created a second four-entry workspace switcher.
- [x] Remove the duplicate ShellPlugin header switcher and its action dispatch/context synchronization; retain MainWindow as the sole workspace-navigation authority.
- [ ] Audit remaining repeated screen regions and duplicate editor/region ownership across SLD, Control, Protection, Studies/Reports and Libraries; this correction resolves one confirmed duplicate control, not all possible duplicate surfaces.
- [ ] Implement missing reference-specific screen compositions and compare actual GridForge rendered screens against all 54 unique SH-11 images (57 archive entries including 3 exact duplicate aliases).
- **Verification:** source fetch-back only. The reference images are not currently rendered as GridForge screens; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.

## 2026-12-27 — Map workspace construction correction
- [x] Trace the canonical editor host construction: ControlSurfaceHost registers the compatibility MapWorkspaceView during initialization, so its constructor must be safe even before the Map view is activated.
- [x] Initialize the shared presentation style tokens inside MapWorkspaceView.__init__ before applying token-based layout margins and spacing; the prior constructor referenced an undefined local `tokens`.
- [ ] Confirm startup and Map activation locally after the user authorizes runtime/GUI verification.
- **Verification:** source update and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — Control Explorer composition and selection integration
- [x] Confirm main.py requires ControlWorkspace.editor_explorer when composing the canonical ControlEditor, but the ControlWorkspace interface did not expose that property; this prevented the composition root from completing.
- [x] Instantiate the existing Application-read-model-backed ControlExplorer as the canonical Explorer region; expose it through editor_explorer rather than substituting a placeholder widget.
- [x] Refresh/clear the Explorer with Control read-model lifecycle and route Explorer rung/component selection through LadderInteraction's existing selection validation and Inspector callbacks.
- [x] Mirror canvas and canonical SelectionManager component/rung selection back into the Explorer without recursive selection dispatch.
- [ ] Verify startup, project activation, Ladder/FBD switching and Explorer-to-canvas/Inspector journeys locally when runtime/GUI checks are authorized.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — Control selection binding lifecycle contract
- [x] Reconcile ControlWorkspace constructor and lifecycle API with main.py composition: composition passes `auto_bind_selection=False` and subsequently calls `bind_selection_manager()`; the workspace previously accepted neither contract.
- [x] Add validated, backward-compatible `auto_bind_selection` constructor option (default enabled), idempotent `bind_selection_manager()`, and guarded disposal of the acquired selection subscription.
- [ ] Verify composition-root startup, subscription acquisition/rollback and workspace disposal locally when runtime/GUI verification is authorized.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — Protection and Study composition-root reconciliation
- [x] Confirm `ProtectionWorkspace` accepts the composition root's `auto_subscribe=False` contract and exposes `subscribe()` as an idempotent observer-acquisition boundary.
- [x] Confirm Protection Explorer, Inspector, diagnostics and status widgets are exposed and injected into the required canonical editor regions; no missing `editor_*` interface was found.
- [x] Confirm `ControlSurfaceHost` creates one canonical `ReportsWorkspaceView` and binds it to `StudyToolRuntime`; the composition root separately binds `StudyCaseController`, Study Case selection and the shared Study Cases panel.
- [ ] Continue SLD region replacement/ownership audit, then perform authorized startup and rendered workspace acceptance; this audit does not establish visual parity or runtime correctness.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. No code edit was justified in Protection/Study composition.


## 2026-12-27 — SLD editor region composition and ownership audit
- [x] Confirm the host creates one canonical `SLDEditor`; its ToolShelf is created once by `ControlSurfaceHost`, and its canvas is the supplied canonical SLD surface.
- [x] Confirm the composition root injects one tabbed Explorer (Project/Equipment/Elements/Layers), Properties Inspector and Messages projection into the SLD Explorer/Sidebar/Diagnostics regions.
- [x] Confirm `EditorRegionFrame.set_widget()` detaches the previous layout item before mounting the replacement widget; no duplicate region layout or parallel panel instance was identified in this path.
- [x] Confirm SLD Status is an editor-owned dynamic projection refreshed from canvas snap/grid/terminal/selection state, not an unpopulated placeholder; the SLD workspace region IDs/preferences match the realized editor region map and splitter IDs.
- [ ] Continue SLD functional-journey and SH-11 reference-to-rendered-screen discrepancy work; source composition review does not establish visual parity or interactive acceptance.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. No SLD composition code edit was justified in this pass.


## 2026-12-27 — SLD CT insertion functional-gap trace
- [x] Trace the canonical insertion path from `ElectricalInsertionTool` through `InsertEquipmentIntoConnectionCommand`, `ElectricalInsertionService`, transactional terminal mutation and the replacement Simple Wire relationships.
- [x] Confirm route hit-testing records the exact route segment index and the preview splits the selected polyline at that segment; Application validates the same segment against the captured SLD route geometry.
- [x] Confirm the Core topology snapshot keeps CT P1/P2 attachment components distinct and rejects a CT whose primary terminals resolve into the same connected component; CT primary paths may resolve through an intermediate component without a Bus.
- [ ] **SLD-13 remains open for CT-specific journey acceptance:** generic first/middle/last geometry support is present, but CT-specific preview/commit polarity, terminal-anchor, feeder continuity and stacked cases are not proven as a complete journey.
- [ ] **New SLD-16 — CT polarity-aware preview:** the commit path may reverse the inserted CT terminal mapping when either selected endpoint is an existing CT P1/P2 terminal (`_resolve_ct_insertion_terminal_mapping`), while `ElectricalInsertionTool._show_preview()` still uses the canonical contract mapping. This can make the preview label/lead orientation disagree with the committed P1/P2 assignment. Correct by sharing an Application-owned preview-resolution contract with commit; do not duplicate topology authority in UI or infer equipment type from graphics.
- [ ] **SLD-14 remains open:** `InstrumentPrimaryPath` retains connected endpoint components and Bus attachment identity, but does not expose ordered intermediate conductor/series-node identity or per-edge lineage. Do not treat a connected-component tuple as an ordered conductor path.
- [ ] **SLD-15 remains open:** deterministic adjacency/lineage and insertion-order semantics for multiple CTs on one feeder are not established by the current per-wire replacement IDs alone.
- [ ] Next implementation: add an Application-owned immutable insertion preview resolution (endpoint identities, effective terminal mapping, and target instrument polarity) consumed by both preview and commit; then define the Core intermediate-series-node contract before enabling broader stacked instrumentation.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. No code was changed in this pass.


## 2026-12-27 — User-directed SLD insertion sequence: SLD-16 preview resolution
- [x] Add the Application-owned `resolve_electrical_insertion_preview()` facade. The UI receives only the resolved terminal-role pair; it does not inspect Core equipment or derive CT polarity.
- [x] Extract `ElectricalInsertionService.resolve_preview()` as the shared endpoint-aware resolution contract. Both the interactive preview and transactional insertion execution call this same resolver against the canonical Core Simple Wire endpoints.
- [x] Permit only the CT P1/P2 permutation produced by the Application resolver; non-CT terminal mappings remain constrained to their insertion contract.
- [x] Handle stale/unsupported/polarity-conflicting resolution as a rejected preview/gesture rather than allowing an unhandled Qt dispatch exception.
- [ ] Add focused regression coverage for CT endpoint permutations and preview/commit mapping equality; tests are not run under the current verification restriction.
- [ ] Verify the live CT preview and committed symbol/lead orientation, including stacked CT polarity permutations, after runtime/GUI checks are authorized.
- [ ] Continue in the requested order: SLD-14 explicit intermediate series-node/conductor identity and terminal incidence; SLD-15 deterministic multi-CT feeder lineage and insertion ordering; SLD-13 complete CT first/middle/last journeys.
- **Verification:** production source updated and fetched back exactly. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — SLD-14 Core series-node contract reconciliation
- [x] Reconcile the earlier open-item wording against the current Core source. `build_phase_domain_conductor_network()` already materializes each in-service CT primary as two explicit `EQUIPMENT_TERMINAL` nodes (P1/P2), one deterministic `INTERMEDIATE_CONDUCTOR` node, one stable conductor identity, and two separately identified `CONTINUITY` incidences (P1→series node and series node→P2).
- [x] Confirm the graph validator requires exactly two active continuity incidences at each intermediate conductor node and rejects invalid incidence kinds/role mismatches; this node is not an unrestricted junction.
- [x] Confirm three-CT ordered-incidence source coverage exists in `tests/core/network/test_phase_domain_ct_primary_projection.py`.
- [ ] Keep the distinction explicit: `InstrumentPrimaryPath` is a topology attachment-component summary and intentionally does not claim an ordered conductor route. SLD-14's local CT series-node identity/incidence contract exists in the phase-domain graph; whole-feeder ordering belongs to SLD-15 and must not be inferred from the unordered attachment components.
- [ ] Add/execute regressions for identity stability across topology rebuild, project save/reopen and repeated insertion; current tests are source only and not executed.
- **Disposition:** no duplicate Core node model or redundant fields were added. The required local intermediate-node/conductor identity and terminal incidences already exist. SLD-14 remains source-present / acceptance-deferred, not globally closed.
- **Verification:** source inspection and exact fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — SLD-15 deterministic feeder lineage boundary
- [x] Confirm `SLDService._resolve_insertion_lineage()` validates unique ordered connection ancestry, root identity, depth and immediate-parent agreement.
- [x] Confirm the insertion projection propagates root/lineage/depth/parent metadata to the inserted SLD equipment node and both replacement wire companions.
- [x] Confirm source acceptance covers a three-CT chain, expected Core/SLD replacement-wire identities, three undo/redo steps and save/reopen preservation.
- [ ] **Remaining SLD-15 gap:** this is deterministic *insertion ancestry*, not yet an authoritative physical feeder order. Connection-ID ancestry alone cannot prove which CT is electrically upstream/downstream when insertions occur on opposite branches, when the selected wire is reversed, or when multiple feeder paths share a root. Do not label chronological insertion order as electrical order.
- [ ] Define a Core/topology-derived ordered feeder path with explicit direction, terminal incidence and branch/cycle rejection; map each CT P1/P2 onto that path and persist only stable provenance references, not a UI-generated sequence.
- [ ] Verify lineage and physical ordering remain consistent through 3+ CT insertion, opposite-side insertion, endpoint reversal, rollback, undo/redo and save/reopen. Tests remain unexecuted.
- **Verification:** source inspection only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — SLD-15 Core feeder-order contract
- [x] Add a Core TopologySnapshot.resolve_ct_feeder_sequence(root_endpoint) resolver that derives CT order by matching exact canonical primary-terminal attachment components.
- [x] Require an explicit topology endpoint as the feeder-root anchor; P1/P2 role alone and insertion chronology do not establish upstream direction.
- [x] Return ordered CT steps with entry/exit terminal roles, exact component references, and project/activation/topology-revision provenance.
- [x] Fail closed for missing/ambiguous root anchors, branching conductor components, and cycles/repeated CTs.
- [ ] Add source regression coverage for reversed endpoint representation, first/middle/last insertions, multi-CT chains, branch ambiguity, cycles, and root-anchor stability; tests are deferred under the current restriction.
- [ ] Wire the explicit root-anchor selection into the Application/SLD engineer workflow and persist/reconcile feeder-root provenance across insertion, undo/redo and save/reopen.
- [ ] Verify live CT first/middle/last journeys and rendered SLD lineage when runtime/GUI checks are authorized.
- **Verification:** Core source change and fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SLD-15 remains open for Application/SLD workflow integration and acceptance.
- [x] Expose the Core sequence through an Application facade that requires an active project, valid/current topology and matching project/activation/topology provenance; the UI receives the detached Core sequence only.

## 2026-12-27 — SLD-15 explicit feeder-root persistence
- [x] Add `SetSLDCTFeederRootCommand` to author or clear a feeder-specific root endpoint using a canonical `TopologyEndpointReference` mapping.
- [x] Persist the root registry (`ct_feeder_roots`) in SLD document metadata and mutate it through `SLDService` inside the Application transaction with an identity-checked inverse for undo/rollback.
- [x] Expose controller methods to set/read the root and resolve the ordered CT sequence through the Application facade; root selection remains an explicit engineer/controller input, never inferred from P1/P2 or insertion ancestry.
- [ ] Connect an actual SLD terminal/bus selection interaction to `set_ct_feeder_root`, including clear/reassign behavior and operator feedback.
- [ ] Add tests for command validation, persistence/reopen, undo/redo, stale root rejection, and multiple feeder IDs; tests remain deferred under the current restriction.
- [ ] Verify complete CT first/middle/last journeys and rendered sequence presentation when runtime/GUI checks are authorized.
- **Verification:** source fetch-back only; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.


## 2026-12-27 — SLD-15 SelectTool feeder-root endpoint picking
- [x] Add an explicit SelectTool arm operation scoped to a named feeder and the active SLD document; the next canvas click is reserved for root selection rather than ordinary selection/drag.
- [x] Reuse the existing typed canvas hit and exact snap resolver for committed equipment terminals and committed Bus attachments. Convert only canonical Core EndpointReference values into TopologyEndpointReference; draft and presentation-only endpoints fail closed.
- [x] Persist through SLDController.set_ct_feeder_root(), hence the existing Application command/history boundary; provide explicit clear operation, Escape cancellation, document-switch cancellation and operator status feedback.
- [ ] Bind the arm/clear operations to the SLD Inspector or feeder-management surface so the engineer can choose a feeder identity and invoke the operation without a programmatic tool call.
- [ ] Add tests for terminal/Bus selection, ambiguous/draft/stale hits, document switching, Escape, clear/reassign, undo/redo and save/reopen; tests remain deferred.
- [ ] Resolve and display the ordered CT sequence after root assignment, and complete first/middle/last insertion journeys.
- **Verification:** SelectTool source updated and fetched back. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks; visual acceptance remains open.


## 2026-12-27 — SLD-15 Inspector feeder authoring and ordered-sequence review
- [x] Extend the canonical Properties Inspector SLD runtime binding to receive the existing Canvas ToolManager; no duplicate tool or selection authority is created.
- [x] Add an editable feeder identity selector, explicit root endpoint display, Pick Root on SLD, Clear Root and Resolve CT Order actions to the SLD Inspector.
- [x] Activate the canonical Select tool before arming the one-click root pick. The pick is limited to an exact committed equipment-terminal hit or committed Bus hit resolved by the existing exact snap path; equipment-body, draft and presentation-only hits are rejected.
- [x] Display the Core-derived ordered CT equipment IDs and each step's entry/exit P1/P2 terminal roles with topology revision.
- [x] Correct the SelectTool mutation boundary to call the bound canonical SLDController obtained from UI Controller.get_sld_controller(); do not call SLDController methods on the UI Controller itself.
- [ ] Validate root identity against the active Core topology after topology changes and present a clear stale-root/reassignment workflow; sequence resolution currently fails closed if the anchor is no longer valid.
- [ ] Add source regressions and execute tests/GUI acceptance for Inspector binding, feeder selection, exact endpoint picking, clearing/reassignment, order rendering, undo/redo and save/reopen. Tests/runtime remain deferred.
- [ ] Continue CT first/middle/last insertion journeys and re-resolve the feeder sequence after each insertion/history transition.
- **Verification:** production source and registers fetched back. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.


## 2026-12-27 — SLD-13 CT insertion journey coverage reconciliation
- [x] Confirm the canonical insertion tool supports committed Simple Wire segment targeting and uses the Application-owned shared preview/commit terminal mapping.
- [x] Confirm source regression test_three_ct_stacked_insertion_preserves_series_identity_and_project_undo_redo constructs a three-CT primary chain through successive replacement leads, checks active Core/SLD replacement-wire identities and insertion lineage, then checks three undo/redo steps and project save/reopen preservation.
- [x] Confirm route-geometry source regressions independently parameterize first, middle and last segments and preserve untouched route prefix/suffix during splitting.
- [ ] Combined SLD-13 gap: the existing three-CT lifecycle journey does not exercise root-anchored CTFeederSequence resolution after each first/middle/last insertion, nor prove route-position × endpoint-orientation × CT-polarity combinations in one integrated journey. Do not equate insertion ancestry with physical feeder order.
- [ ] Extend the later authorized regression tranche to compose these existing source contracts: assign explicit root, insert CT at first/middle/last feeder positions, resolve/review physical CT order after each mutation, and verify rollback/undo/redo/save/reopen plus rendered route continuity.
- Verification: source inspection only. Tests were not edited or executed under the current restriction; no imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks.

## 2026-12-27 — SH-11 Control/Protection/Study composition-path recheck

- [x] Trace the full composition-root order for Control, Protection and Study before the window is shown.
- [x] Confirm Control's existing Explorer injection, Inspector injection, Status injection and required-region validation in main.py.
- [x] Confirm Protection's existing Explorer, Inspector, diagnostics and Status injection plus required-region validation in main.py.
- [x] Confirm Study Cases Explorer and StudyInspectorWidget injection plus required-region validation in main.py.
- [x] Remove redundant constructor-level injection introduced during the first visual pass; preserve set_region_widgets() as the single canonical region injection path.
- [x] Correct the real Control rendering defect: keep the Diagnostics region hidden when no Control diagnostics widget exists, even when generic editor defaults or stale saved visibility preferences request visibility.
- [ ] Compare each mapped Control and Protection reference against actual rendered GridForge windows; validate proportions, toolbar hierarchy, table/chart readability, density and interactions.
- [ ] Complete individual-image comparisons for SLD, Studies/Transient/Reports and Library; establish actual implementation scope for Project Administration (21), User/Role Administration (39), Electrical CAD (2) and 3D Panel Design (24, 32, 40).
- [ ] Complete authorized GUI acceptance for the full 54-unique-image set. No GUI/runtime acceptance is claimed.
- **Verification:** exact GitHub source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — SH-11 Libraries navigation de-duplication

- [x] Trace LibraryEditor and LibraryWorkspaceView navigation ownership.
- [x] Confirm both layers exposed the same four visible destinations (Equipment Library, Model Library, Simulation Providers, Project Equipment).
- [x] Keep LibraryEditor Explorer as the single visible navigation surface and hide the embedded QTabWidget tab bar while preserving its page stack and activate_tab() routing.
- [ ] Compare Library screen density, catalogue table/detail proportions, search/filter controls and project equipment interactions against archive ordinal 10.
- [ ] Implement and compare project lifecycle administration (ordinal 21) and user/role administration (ordinal 39) as separate workflows; current Library navigation is not evidence those admin surfaces exist.
- **Verification:** exact source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — SH-11 Reports navigation destination correction

- [x] Preserve one canonical Study editor and one owner for Study Cases and immutable result projections.
- [x] Correct the Reports alias so selecting the separate Reports shell destination refreshes the Study result view and focuses the existing unified live/archive execution catalog.
- [x] Reuse ReportsWorkspaceView.focus_execution_catalog() through the existing ControlSurfaceHost.focus_reports_catalog() path; no duplicate Reports editor or result owner created.
- [ ] Compare Studies, Transient, Execution Archive, Detailed Results, Comparison and Reports pages individually against archive ordinals 7, 20, 22, 23, 27, 29, 31, 45, 48, 51 and 56.
- [ ] Complete rendered chart, table, plot, event timeline and report-catalog fidelity review and authorized GUI acceptance.
- **Verification:** exact source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks.

## 2026-12-27 — SH-11 Control/FBD authoring layout correction

- [x] Replace the over-wide always-visible FBD block-authoring row with task-grouped Blocks and Connections tabs.
- [x] Separate block creation and selected-block editing into distinct rows.
- [x] Preserve a primary canvas/Variables inspector split and add an independent vertical splitter for authoring controls.
- [x] Align FBD layout margins and spacing with canonical StyleTokens.
- [x] Preserve existing widgets, Application commands, read-model projection and signal connections.
- [ ] Compare the FBD screen against each mapped original at full resolution; verify proportions, narrow-window behavior, clipping, focus order and interaction in an authorized GUI session.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 SLD header hierarchy correction

- [x] Separate SLD identity and acquisition settings from canvas/panel action controls.
- [x] Add semantic Canvas and Panels group labels and canonical token-based styling.
- [x] Preserve original widgets, object names, shortcuts, callbacks, accessibility descriptions and keyboard tab order.
- [ ] Compare the SLD header against the mapped reference images at wide and narrow supported window widths; verify clipping, alignment, tab navigation and visible state feedback.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 responsive SLD region allocation

- [x] Replace fixed side-dock default widths with a deterministic resolver based on actual editor width.
- [x] Preserve minimum Tool Shelf, Explorer and Inspector widths and reserve at least 420 px for the drawing canvas.
- [x] Retain explicit workspace dimensions and remembered engineer-adjusted splitter sizes as higher-priority settings.
- [ ] Verify rendered proportions at supported window sizes, plus splitter drag, hide/restore and persistence, against the original SLD reference images.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 Tool Shelf adaptive density

- [x] Adapt compact symbol-first vs. full-name presentation to actual dock width (176 px breakpoint).
- [x] Preserve canonical definitions, search, router dispatch, active-tool state and accessibility metadata.
- [ ] Compare narrow/expanded shelf rendering and long-label behavior against SH-11 references in the GUI.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 Explorer hierarchy readability

- [x] Establish deterministic engineering-oriented equipment group ordering.
- [x] Show equipment counts on hierarchy group labels.
- [x] Sort equipment rows by display name and stable equipment ID.
- [x] Expose display name, equipment type and Core equipment ID in equipment row tooltips.
- [ ] Compare Explorer expansion, row density, selection highlighting and tooltip rendering against SH-11 references in the GUI.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 responsive Inspector form layout

- [x] Top-align the dynamic engineering form and consistently align field labels.
- [x] Allow non-fixed editor fields to consume available Inspector width.
- [x] Wrap long label/control rows and apply shared spacing tokens.
- [x] Preserve Application-projected parameter grouping, units, editability and command/validation boundaries.
- [ ] Compare narrow/wide Inspector behavior, long labels and validation rendering against SH-11 references in the GUI.
- **Verification:** source fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 Inspector integrity hierarchy

- [x] Promote terminal-connection and measurement/protection association labels to full-width semantic section headings.
- [x] Give connection-integrity and association-integrity summaries full-width wrapped validation feedback.
- [x] Preserve diagnostic details, severity roles, selection/navigation and Application/Core authority.
- [ ] Verify the hierarchy and diagnostic legibility against SH-11 references at narrow and wide Inspector widths in the GUI.
- **Verification:** source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 Messages diagnostic readability

- [x] Wrap long diagnostic rows and support variable-height content.
- [x] Add alternating row backgrounds and tokenized row spacing.
- [x] Expose severity and affected-object identity in accessible row descriptions.
- [x] Preserve filters, source ownership, bounded history and project-activation navigation provenance.
- [ ] Verify contrast, row density, wrapping and selection behavior against SH-11 reference images in the GUI.
- **Verification:** source fetch-back only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. SH-11 remains PARTIAL.

## 2026-12-27 — SH-11 Messages navigation context

- [x] Add a selection-aware context line for severity, source, affected object and diagnostic code.
- [x] Explain disabled navigation when current target provenance is incomplete.
- [x] Report successful SLD and routed Control/Protection navigation in the existing feedback surface.
- [x] Preserve shared router authority and existing stale-target rejection behavior.
- [ ] Verify responsive layout, focus order, and success/failure feedback visibility against SH-11 references in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Messages filter hierarchy

- [x] Separate severity/stream from the source selector into a two-level filter layout.
- [x] Allocate more width to stream than severity and give source a full-width row.
- [x] Preserve filter semantics, data models, callbacks and keyboard tab order.
- [ ] Verify narrow/wide panel breakpoints, selector text visibility and rendered proportions against SH-11 references in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Messages diagnostic scan hierarchy

- [x] Display severity, source and affected-object identity as a structured row header.
- [x] Retain original message text as the row body and accessible text.
- [x] Map severity foreground to canonical presentation-state color tokens.
- [x] Preserve filter metadata, navigation provenance and shared router authority.
- [ ] Verify color contrast, line wrapping, selection and dense-list readability against SH-11 reference images in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Messages severity summary

- [x] Extend the result-count surface with matching Critical, Error and Warning totals.
- [x] Calculate severity totals after the complete active search, severity, stream and source filters.
- [x] Preserve canonical severity roles, filter semantics, source ownership and diagnostic routing.
- [ ] Verify summary legibility, wrapping and narrow-panel behavior against SH-11 references in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Control/FBD canvas visual hierarchy

- [x] Separate block instance identity from function-block type/definition status in a semantic node-header band.
- [x] Enable graphical node selection without changing Application-owned model state or command ownership.
- [x] Replace direct diagonal connection chords with orthogonal three-segment presentation routes.
- [x] Preserve Control CONNECTED styling, endpoint identities, read-model projection and Application-bound drag commits.
- [ ] Verify selection feedback, port-label spacing, long names, route overlap, contrast and viewport behavior against SH-11 references in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Control/FBD parallel connection routing

- [x] Allocate separate visual lanes to multiple connections between the same pair of function blocks.
- [x] Alternate lane offsets around the route midpoint to reduce coincident orthogonal segments.
- [x] Preserve canonical endpoint/port identity, connection read model, topology and Application ownership.
- [ ] Review unrelated-net crossings, fan-in/fan-out, feedback routes, short block spacing and dense diagrams against SH-11 GUI references.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

## 2026-12-27 — SH-11 Control/FBD routing architecture correction

- [x] Replace fixed midpoint-only FBD routes with the existing rectilinear ConnectionRouter.
- [x] Avoid non-endpoint function-block bounds during route search.
- [x] Include previously rendered signal nets as route constraints with explicit port endpoint identities.
- [x] Keep a route visibly represented and expose a blocked-route tooltip when no collision-free path exists.
- [ ] Engineer-grade fan-out/fan-in presentation, junction/bus conventions, automatic block placement and dense-diagram acceptance.
- [ ] Compare SLD and Control drawing journeys against all 57 SH-11 reference entries; current source review is not a substitute for inspecting the image pack and GUI.
- **Verification:** source fetch-back only; no runtime or GUI acceptance claimed.

## 2026-12-27 — SH-11 SLD drawing workflow tranche

- [x] Reduce minor-grid visual interference by rendering subordinate grid points while preserving major grid lines and unchanged snapping geometry.
- [x] Make automatic committed SLD route ordering deterministic by connection identity.
- [x] Preserve canonical endpoint identities in existing-route constraints so legitimate shared terminal endpoints can be distinguished from unrelated crossings.
- [x] Match committed route clearance to viewport-scaled Simple Wire authoring clearance.
- [ ] Engineer-grade equipment alignment guides and feeder layout assistance.
- [ ] Verify Bus–Breaker–Bus construction, CT/PT/CVT insertion at first/middle/last feeder positions, endpoint reconnection, bus attachment and multi-branch junction presentation.
- [ ] Review route labels, crowded corridors, route edit behavior and visual density against the actual SH-11 reference pack in the GUI.
- **Verification:** source fetch-back only; GUI acceptance remains pending.

- [x] Restrict committed SLD route constraints to earlier connections in the current stable ordering, excluding stale later-route geometry from the previous projection.


| SH-11 / SLD | Equipment placement alignment | PARTIAL | SnapSystem now aligns grid/free placement to visible Bus/equipment symbol centrelines and edges; object/terminal snaps remain authoritative. | Add viewport-independent tolerance and alignment guide feedback; implement feeder spacing/collision-aware layout; compare against the 57 references and obtain GUI acceptance. | Source fetch-back only; no runtime or GUI verification. |


### 2026-12-27 — Startup blocker: malformed conductor annotation
- User-reported `py main.py` traceback identified a parse-time `SyntaxError` in `core/model/conductor.py` at `PhysicalConductor.distributed_thermal_profile`.
- Corrected the annotation to `DistributedConductorThermalProfile | None`; the module already enables postponed annotations, and `__post_init__` retains its local import and runtime type validation.
- Exact branch fetch-back confirms the corrected line and no remaining backslash-escaped quote sequences in this file.
- Status: source correction committed; user-side startup rerun is required to expose/confirm any subsequent blocker. Assistant did not run imports, compilation, tests, CI/workflows, startup or runtime.


### 2026-12-27 — Project lifecycle startup blocker: truncated merge activation call
- User-reported startup traceback identified an unclosed `_activate_candidate(` call in `core/application/project_lifecycle.py` within `ProjectLifecycleService.activate_merge_candidate()`.
- Restored the complete call using the loaded context, loaded project, loaded network, resolved presentation and typed presentation collection; the method returns the activation result directly.
- Reviewed the PR #2022 changed-file patch set (176 files, including 152 Python files) for obvious truncation signatures and escaped-quote patterns. The two escaped-string matches were valid `\n` and `\x00` validation literals; no other obvious truncated call was flagged by this narrow heuristic.
- Status: correction committed and source fetch-back pending/required; this review is not equivalent to parsing or compiling the full Python tree. No tests, imports, compilation, CI/workflows, startup, runtime or GUI checks were run. User-side `py main.py` rerun remains required.


### Startup syntax correction — instrumentation wiring endpoint resolver (2026-12-27)
- Fixed the malformed return annotation on `_active_carrier_segments` in `core/application/instrumentation_wiring_endpoint_resolver.py`.
- The reported parser error at line 150 was caused by a missing outer `tuple[` in the return type.
- Awaiting user startup rerun; no compilation/import/runtime verification performed.


### Startup syntax correction — bootstrap runtime rollback (2026-12-27)
- Fixed both invalid orphaned `finally:` clauses in `core/application/bootstrap.py` by pairing rollback compensation with explicit `try/finally` blocks.
- The finalization restores the previous command manager, read/validation/protection services, control runtime references, and extension/bootstrap/SLD handler bindings regardless of rollback compensation outcome.
- Source commit: `817863c702eee03d94e33c9dcfdd1004ea9921bd`.
- Syntax/startup acceptance remains pending; no parser, import, test, runtime, or GUI checks were executed.
## 2026-12-27 — CAD-03E/G Drawing Manager GUI and governed export action

- [x] Reconcile the Drawing Register workspace contribution onto the latest canonical continuation base without wholesale-merging the stale PR #2078 branch.
- [x] Expose the Application-owned Drawing Register read model and semantic change event through the existing Application event path.
- [x] Keep Approved / As Built status assignment, mutation and removal outside generic reversible Drawing Register commands.
- [x] Add the project-scoped Drawing Manager dialog with search, provenance inspection, exact source-document navigation and Application-command-backed non-governed record removal.
- [x] Add Libraries navigation and the canonical Tools → General → CAD Export → Drawing Manager action.
- [x] Add a project-linked export metadata form with separate SLD/Control drawing identity, revision, sheet, scale and symbol convention inputs.
- [x] Bind the configured DWG workflow to ApplicationDrawingRegisterAdapter commit and exact compensation callbacks; do not treat export as approval.
- [x] Fail closed: New DWG Export remains disabled when no host workflow is injected; only Preliminary / For Review statuses can be requested.
- [ ] Inject and validate the production DWGExportWorkflow, ODA executable/backend, reviewed CAD SymbolRegistry and approved SLD/Control projection builders.
- [ ] Execute regression tests, Qt interaction journeys, export publication/compensation/recovery, persistence round-trip and engineer GUI acceptance in an authorized environment.
- [ ] Implement authenticated reviewer identity/authorization, revision-bound append-only approval evidence, governed rework/re-issue, multi-page CAD authoring/import and CAD-to-Panel Design integration.
- **Verification:** source fetch-back/static inspection only. Tests are present but unexecuted; no imports, compilation, CI/workflows, startup, runtime, GUI, ODA, persistence or numerical checks are claimed.

## 2026-12-27 — CAD-01 DWG foundation regression restoration and snapshot adapter correction

- [x] Restore the 18 focused DWG regression modules from Madhuri PR #19 under the current canonical tests tree.
- [x] Correct ApplicationDrawingSnapshotAdapter so it does not require a project_id field absent from NetworkReadModel; retain Application lifecycle project identity, revision and activation-generation fences.
- [x] Update atomic publication tests for the current exclusive no-overwrite behavior.
- [x] Update Control snapshot tests to supply explicit fingerprint-reviewed ControlCoordinateTransform mappings.
- [ ] Execute restored DWG foundation tests and the new Application Drawing Register / UI tests in an authorized verification environment.
- [ ] Validate actual ODA publication, round-trip integrity, failure recovery, Application commit/compensation and project persistence.
- **Verification:** source fetch-back/static inspection only; no tests, imports, compilation, CI/workflows, startup, runtime, GUI, ODA or persistence checks were run.


### Startup syntax correction — instrumentation wiring endpoint resolver (2026-12-27)
- Fixed the malformed return annotation on `_active_carrier_segments` in `core/application/instrumentation_wiring_endpoint_resolver.py`.
- The reported parser error at line 150 was caused by a missing outer `tuple[` in the return type.
- Awaiting user startup rerun; no compilation/import/runtime verification performed.


### Startup syntax correction — bootstrap runtime rollback (2026-12-27)
- Fixed both invalid orphaned `finally:` clauses in `core/application/bootstrap.py` by pairing rollback compensation with explicit `try/finally` blocks.
- The finalization restores the previous command manager, read/validation/protection services, control runtime references, and extension/bootstrap/SLD handler bindings regardless of rollback compensation outcome.
- Source commit: `817863c702eee03d94e33c9dcfdd1004ea9921bd`.
- Syntax/startup acceptance remains pending; no parser, import, test, runtime, or GUI checks were executed.


### Control action-binding update command restoration — 2026-12-27
- Restored the missing immutable `UpdateControlActionBinding` command and `UPDATE_CONTROL_ACTION_BINDING` command type in `core/application/commands/control_commands.py`.
- Restored Application dispatch and handler delegation in `core/application/control_command_handlers.py`, plus the validated transactional `ControlService.update_action_binding()` implementation in `core/application/services/control_service.py`.
- The service enforces an allowlist of mutable fields, strict value validation, stable binding identity, source component incarnation identity, interlock ownership, configuration validation and undo registration. Rejected configuration updates restore the prior binding collection.
- This addresses the import failure raised by `ControlInspector` and reconnects the complete edit path rather than adding a UI-only import shim.
- Source commits: `cd4eee0e4f4021d80f3f325f3b1c471135b4e783`, `ca23b30091daa14c18fa4a237c6194b13d0552c8`, `b54a9aee1f3a4dd14e4e851dd69a1b6f75484a7b`.
- No parser/import/test/startup/runtime/GUI checks were run; user-side startup rerun is required.


### Protection engineering panels accessibility syntax correction — 2026-12-27
- Fixed five malformed `_accessible(...)` calls in `ui/protection/protection_engineering_panels.py`. Each call now passes a distinct accessible name and description string, preserving the existing accessibility helper contract.
- Corrected the ANSI function catalogue, TCC chart, TCC sample table, coordination grading table and coordination operating-point plot.
- Reconciled the intended calls against the canonical source in repository history; no UI behavior or Protection engineering logic was changed.
- Source commit: `afdd4e2bc2c9087004f067553dc9fc2b81e21fa0`.
- Syntax/startup acceptance remains pending; no parser, import, test, runtime or GUI checks were executed.

### Protection engineering panels accessibility syntax correction — 2026-12-26
- [x] Repair five malformed `_accessible(...)` calls in `ui/protection/protection_engineering_panels.py` by separating accessible names from descriptions.
- [x] Add the missing local `_accessible` helper to set accessible name, description and focus policy for Protection panel widgets.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Application bootstrap Protection verifier wiring correction — 2026-12-26
- [x] Remove the unsupported `protection_runtime_disposition_verifier` keyword from `MeasurementChannelService(...)` construction in `core/application/bootstrap.py`.
- [x] Preserve the verifier's actual Protection runtime disposition validation and authorization path in `create_application`; do not transfer Protection authorization ownership into the measurement lifecycle service.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-26 — CT transient factory initialization order
- Corrected `core/application/bootstrap.py`: initialize `CTTransientModelManager` and `active_ct_transient_scope` before registering the `ct_transient_models` extension-handler factory.
- Keep `CTTransientModelApplicationService` composition after those dependencies exist, so the factory cannot capture an unbound free variable during `create_application()`.
- Source-only correction; no imports, compilation, tests, CI, startup, runtime, GUI, or numerical checks. Runtime acceptance remains pending.


### 2026-12-26 — Control toolbar Qt import
- Fixed `ui/control/control_toolbar.py`: imported `Qt` from the centralized `ui.core.qt` abstraction because toolbar action/history buttons use `Qt.FocusPolicy.StrongFocus`.
- Source-only correction. No imports, compilation, tests, CI, startup, runtime, GUI, or numerical checks; runtime acceptance remains pending.


### 2026-12-26 — Protection measurement binding editor import
- Fixed `ui/protection/protection_measurement_binding_editor.py`: imported `QScrollArea` from `ui.core.qt`, matching its use in the editor constructor.
- The reported `QWidget::setTabOrder` same-window warning is a separate UI focus-order issue and remains to be traced; it is not explained by the missing import.
- Source-only correction; no imports, compilation, tests, CI, startup, runtime, GUI, or numerical checks. Runtime acceptance remains pending.


### 2026-12-26 — Map workspace style-token initialization
- [x] Resolve `tokens = resolve_style_tokens()` inside `MapWorkspaceView.__init__` before using spacing tokens for its layout margins and spacing.
- [ ] Trace and correct the separate `QWidget::setTabOrder` same-window warning.
- [ ] Trace and correct the `QLayout` already-has-a-layout / `QFormLayout` already-has-a-parent warnings; do not assume they share the Map workspace cause.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-26 — Plugin lifecycle cleanup-state ownership
- [x] Remove `PluginState.cleanup_pending` checks from `PluginRegistry.initialize()` and `PluginRegistry.unregister()`; `PluginState` does not define that field.
- [x] Keep failed-initialization cleanup ownership in `PluginManager._cleanup_pending`, where transaction rejection and compensation retry already reside.
- [ ] Recheck the CanvasPlugin context-unavailable and PanelsPlugin-not-initialized projection failures after plugin initialization is restored; current trace indicates these were triggered during exception cleanup and are not yet independently accepted as fixed.
- [ ] Trace the separate Qt tab-order and nested-layout/QFormLayout-parent warnings.
- [ ] Re-run the user's local application only when explicitly authorized; this correction is source-level and fetch-back confirmed, not runtime-accepted.
- Static source fetch-back only. No imports, compilation, tests, CI/workflows, startup, runtime, GUI or numerical checks were run.

## 2026-12-27 Qt layout-warning reconciliation
- [x] Trace `QWidget::setTabOrder` in `ui/control/control_workspace.py`: the local focus sequence included the unparented Inspector before composition mounted it in a separate EditorRegionFrame.
- [x] Correct the workspace-local sequence by leaving Inspector focus ordering to the composed workbench and guarding local pairs against cross-window registration. Commit: `af540cd152b7e1eef04f1a2ac23036941a8d35b4`.
- [ ] Trace and correct `QLayout: Attempting to add QLayout ... to QWidget ... which already has a layout` at its exact constructor/composition owner.
- [ ] Trace and correct `QLayout::addChildLayout: layout QFormLayout ... already has a parent` at its exact owner; do not infer that it is the same defect as the preceding warning.
- **Verification:** source-only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks. Runtime warning clearance remains unverified.

- [x] Trace and correct `QLayout: Attempting to add QLayout ... to QWidget ... which already has a layout` and `QLayout::addChildLayout: layout QFormLayout ... already has a parent`: `ui/editors/library/library_workspace_view.py` constructed `_branch_editor_form` with `_branch_editor` as parent, then created a second `QVBoxLayout(_branch_editor)` and attempted to add the already-parented form. The form is now parentless at construction and is inserted once into the vertical layout. Commit: `4aedd718eca36a23b7589fc93b69c732db2f71ec`.
- **Verification:** source-only; runtime warning clearance remains unverified pending the user's authorized local run.

### CTL Ladder insertion command-path restoration — 2026-12-27
- [x] Restored the missing `InsertLadderRung` command and `INSERT_LADDER_RUNG = "control.insert_rung"` discriminator required by `ui/control/control_workspace.py`.
- [x] Reconnected the command through `ControlCommandHandlers` and `ControlApplicationService.insert_rung`; insertion validates identity, enabled flag and zero-based order, preserves existing order if repositioning fails, and records one transactional undo.
- [ ] Local startup/import verification remains pending. Source-only correction; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### Control feedback configuration restoration — 2026-12-27
- [x] Restored `ControlFeedbackBinding` and `ControlConfiguration.feedback_bindings` in `core/control/configuration.py`, preserving the current FBD configuration model.
- [x] Added validation for canonical IDs, expected scalar state, numeric tolerance, unique feedback action IDs, and references to configured action bindings.
- [x] Added optional serialization/deserialization for feedback bindings so older Control packages without the field remain readable.
- [ ] Local startup/import and Control readback journey verification remain pending; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.
