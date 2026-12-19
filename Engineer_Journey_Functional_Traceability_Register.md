
[2026-12-17 correction — SLD-BRANCH-CREATE-01 identity reconciliation] Fetch-back comparison against the existing `reconcile_committed_branch_replacement` and `audit_branch_presentation` contract showed that the canonical branch equipment node ID is `sld-branch-{id}`, not `sld-core-{id}`. Direct creation now uses `sld-branch-{id}`; deterministic FROM/TO IDs and LINE/CABLE lead kinds remain aligned with replacement and paired-branch audit. Creation and application-delete regression fixtures were updated to assert the same identity. Earlier SLD-BRANCH-CREATE-01 wording that named `sld-core-{id}` is superseded by this correction.
### SLD-BRANCH-CREATE-01 — Direct Line/Cable creation lifecycle (2026-12-17)
- Direct Core Line/Cable creation now projects the branch as equipment, not as a single connection edge: canonical `sld-core-{id}` symbol plus FROM and TO lead connections carrying explicit branch terminal roles and the Core branch ID. The two leads are created in the same originating Application transaction, so undo/redo shares one history entry. Unconnected or partially connected branch equipment may still be placed with explicit coordinates; no endpoint is guessed and no leads are fabricated. Source-only regressions added for Line/Cable, lead endpoint identity, and undo/redo. Tests were not run.

### PROTECTION-CSV-EVIDENCE-01 — Scenario outcomes and measurement provenance (2026-12-17)
- Consolidated #1834/#1835: CSV retains each Protection fault scenario, including zero-sample/zero-decision outcomes; emits measurement samples, relay decisions, diagnostics and independently addressable provenance fields. Handles both plain mapping samples and archive-tagged dataclass fields. Regressions added for empty evidence, populated samples, decisions and provenance. Tests not run.

### PROTECTION-EXPORT-PARITY-01 — Live/archive dataclass representation (2026-12-17)
- Live export now tags dataclasses with the same qualified type identity and `fields` envelope used by archive decoding. Added source-only complex-phasor Protection measurement sample parity and type-identity coverage. No tests run; external export-consumer compatibility remains an acceptance item.

### ARCHIVE-INTEGRITY-01 — Non-regular Study Result archive entries (2026-12-17)
- Integrity verification now reports JSON-named symbolic links and non-regular paths as invalid records, increments the scanned count, and refuses to follow/decode them. Added source-only symlink regression coverage confirming valid records remain visible and archive status becomes partial. Tests were not run.

# GridForge V2 — Engineer Journey Functional Traceability Register

Scope: PR #1696 — SLD Engineering Workbench only.
Baseline: Additional Implementation Specification supplied 2026-12-11 and the 58-entry ZIP package (57 visual references plus folder entry).
Authoritative repository: `SubhenduMishra29/GridForge`.
Working branch: `ui-rebuild/engineering-workbench-foundation`.

## Status vocabulary

- **Code present — unverified**: implementation exists in the branch; behavior has not been demonstrated by a test run or interactive GUI acceptance.
- **Regression authored — unverified**: a targeted regression exists but has not been executed.
- **Open**: implementation or acceptance evidence is still required.
- **Out of scope for #1696**: follow-on discipline work must remain in a separate PR.

No row is accepted solely because a widget, panel, symbol or screen is visible.

## SLD engineer journey

| ID | Engineer action / requirement | Authoritative path / evidence target | Current status | Acceptance evidence required |
|---|---|---|---|---|
| SLD-01 | Open project and enter SLD workspace | Project/document lifecycle; SLD document activation | Existing Core/Application save/open regressions CI-verified; reconnect-after-save/close/reopen journey regression newly authored, not executed; GUI session unverified | Open/new/save/reopen GUI journey with stable document and connection identities |
| SLD-02 | See navigation, project/revision/save state and contextual commands | Application shell and workspace composition | Open | Visual and interaction comparison against reference pack |
| SLD-03 | Search and select canonical electrical tools | ToolDefinition, ToolShelf, UIActionRouter | Code present — unverified | Search by name/category/ID, empty state, clear, selected state, activation |
| SLD-04 | Navigate equipment hierarchy and synchronize selection | ProjectPanelWidget, Explorer tree, shared SelectionManager, SelectionProjectionCoordinator | Added Qt source regression for Explorer tree → canonical SelectionManager → Application read model → Inspector, and reverse canonical-selection projection; not executed; live GUI unverified | Select from Explorer and Canvas; verify the same Core identity, Inspector target and scroll/selection synchronization |
| SLD-05 | Resize and show/hide Tool Shelf, Explorer, Canvas and Inspector independently | SLDEditor four-region splitter | Deterministic splitter sizing regression CI-verified; interactive GUI unverified | Live pointer-drag, visibility combinations and canvas dominance across window sizes |
| SLD-06 | Place equipment as an engineering draft | Tool/controller, DraftNetwork, Application command lifecycle | Code present — unverified | Drag/drop and click placement; verify draft identity and Core commit boundary |
| SLD-07 | Rotate and scale symbols without moving electrical terminals incorrectly | SelectTool atomic group transforms, GraphicsView single-symbol rotation, SetSLDNodeTransformsCommand, terminal-anchor projection | Single/group rotation, scale and terminal-anchor regressions CI-verified | Live keyboard/toolbar interaction, actual terminal snapping, undo/redo and full visual acceptance |
| SLD-08 | Connect and reconnect using actual terminal/Bus-attachment identities | EndpointReference, TopologyEndpointReference, topology commands, SLDController, WireTool and SelectTool exact-hit SnapSystem resolution | Committed source/target reconnect regressions preserve opposite endpoint, connection identity and authored route through undo/redo; reconnect save/reopen regression authored, not executed; live canvas interaction unverified | Execute terminal/attachment hit matrix, same-equipment rejection, B-B-B, committed Bus-to-terminal/Bus-to-Bus reconnect, inspect route and live snapping |
| SLD-09 | Construct bus-breaker-bus and bus-bus arrangements | SimpleWireConnection, EndpointReference, ConnectivityResolver and TopologyManager switching-boundary projection | Core closed/open Bus-Breaker-Bus topology regression CI-verified; Bus-Bus lifecycle tests retained | Execute full GUI workflow for Bus-Breaker-Bus and Bus-Bus; verify preview, endpoint identity and rendered routes |
| SLD-10 | Insert breaker/transformer/CT into first, middle and last route segments | ElectricalInsertionService, SLDService route split and transformed terminal anchors | Route split, terminal-anchor and insertion contract regressions CI-verified; GUI insertion unverified | Execute first/middle/last insertion in live SLD and verify route identity/geometry |
| SLD-11 | Insert PT/CVT as shunt instrumentation | Insertion contracts, shunt command path and explicit primary conductor roles | PT/CVT shunt command/service/contract regressions CI-verified; GUI unverified | Verify primary shunt endpoints, secondary identity and retry/error feedback in live SLD |
| SLD-12 | Preserve source/target connectivity and object identity during failed insertion | CommandManager shared transaction and SLD pre-commit reconciliation | Partial insertion rollback and stale-anchor regressions CI-verified; full history/UI rollback unverified | Verify Core + SLD snapshots, command history and selection after failed live insertion |
| SLD-13 | Undo/redo placement, connection, insertion, connected-equipment deletion and property changes | CommandManager, SLDService inverse journal, dependency-closed DeleteSelectionBatchCommand and projection refresh | Connected-Bus deletion source regression now exercises explicit incident-wire removal and one project-scoped undo/redo operation; authored, not executed | Run complete live delete/undo/redo journey and verify Core, SLD, Inspector, selection and route identities |
| SLD-14 | Inspect selected equipment identity, ratings, terminal inventory and connectivity | Application read models → SelectionProjectionCoordinator → PropertiesPanelWidget | Existing Inspector projection/parameter source regressions retained; new Explorer-to-Inspector shared-selection journey authored, not executed; panel GUI unverified | Selection matrix across buses, transformers, breakers, CT/PT, cables, machines and loads; confirm Inspector refresh and stale-target rejection |
| SLD-15 | Edit permitted engineering parameters through immutable commands | EngineeringParameterEditor → Application.execute | Code present — unverified | Valid/invalid edits, Core validation, command history and read-model refresh |
| SLD-16 | Inspect measurement/protection associations and validation diagnostics | Measurement/Protection read services, CT/PT/CVT/Relay lifecycle, ProtectionRuntime composition and Inspector projections | Existing association projection regressions retained; typed CT/PT/CVT/Relay deletion now advances the correct freshness domain and transactionally recomposes Protection runtime; source regression authored, not executed | Execute instrument/relay association projection and deletion/undo/redo tests; verify GUI rendering, navigation, active channel freshness and stale-reference behavior |
| SLD-17 | Route invalid-operation feedback to affected equipment or connection | Controller targeted diagnostic signal, Application ValidationProjection, Messages panel and canonical SelectionManager/diagnostic locator | Partial code — unverified: SLD audit, WireTool and series insertion paths target canonical identities; PT/CVT shunt diagnostics now focus exact Bus attachment and equipment-terminal anchors before selecting their owning nodes. Ambiguous/missing anchors fail closed. Focused regressions authored, not executed. | Execute diagnostic locator, ValidationProjection, WireTool and insertion regressions; verify exact anchor focus, active-document scope, stale target handling and live Qt click-through |
| SLD-18 | Save and reopen without model drift or duplicate presentation records | Project package serializer and SLD persistence lifecycle | Existing package save/reopen, transformed anchors, draft generation and layer membership regressions CI-verified; reconnect-after-save/close/reopen identity and route regression authored, not executed; GUI switching unverified | Before/after canonical Core and SLD identity snapshots after reconnect, delete and undo/redo |
| SLD-19 | Inspect connection route, ownership and terminal endpoint geometry | SLD model, route projection and persisted endpoint-anchor geometry | Route split, transformed anchor and stale-geometry regressions CI-verified; rendered GUI route inspection unverified | First/middle/last segment, orthogonal/manual/direct routes and transformed anchors in live SLD |
| SLD-20 | Visual quality and usability match functional composition of references | Uploaded 57-image reference pack | Open | Side-by-side review at representative window sizes; no third-party branding |

## Current implementation evidence in PR #1696

The branch contains the four-region SLD editor foundation, canonical searchable ToolShelf, Application-backed selection projection, engineering parameter inspector and specialized CT/PT/transformer inspector surfaces. It also contains focused insertion geometry and rollback regressions. These are source-level observations only. No targeted tests, Qt runtime, interactive visual acceptance or CI have been run in this work session.

### Explicit verification blockers

1. Execute the newly authored Application-level Core + SLD insertion rollback regression and correct any fixture/API mismatches it exposes.
2. Complete the interactive contextual inspector matrix, including ratings, terminal inventory, connectivity, measurement/protection references and validation navigation.
3. Verify all four splitter regions independently in the live Qt application.
4. Execute terminal-aware placement, snapping, rotation, bus-breaker-bus and CT/PT insertion workflows.
5. Verify undo/redo and save/reopen using canonical identity snapshots.
6. Compare the running application against the reference pack and record visual findings.
7. Run targeted application/UI tests and relevant CI only when authorized; until then report them as not run.

## Common Engineering Workbench design-system boundary

PR #1696 may extract or stabilize reusable SLD-origin components only where they are genuinely shared and do not introduce competing authorities: region/splitter behavior, ToolShelf presentation, explorer shell, inspector shell, contextual toolbar surface, diagnostics panel, selection/validation indicators and command-search presentation.

The following remain authoritative and must not be duplicated: ControlSurfaceHost, ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager, equipment Core identities, symbol/tool registries, measurement identities and Application command lifecycle.

## Follow-on discipline work — separate PRs, not part of #1696

| Follow-on | Focused scope | Required boundary |
|---|---|---|
| Control Engineering Workbench | Control document schema, signal identity/channel bindings, ladder/FBD/C&I canvases, logic validation and SLD references | Reuse authoritative equipment and measurement identities; no duplicate equipment model |
| Protection Engineering Workbench | Relay settings, CT/PT associations, protection zones, TCC coordination, trip-path visualization | Protection execution remains in Application/Core services; UI is a projection |
| Study Management Workbench | Study cases/scenarios, solver provider contract/registry, orchestration, plots, tables, duty summaries and reports | Every result carries project/model revision, case/scenario, provider, input configuration, status and provenance |
| Shared workbench design-system follow-up | Promote proven SLD shell components for other disciplines | Extract after SLD acceptance; no speculative parallel shell or premature Control/Protection/Studies implementation |

## Release decision

PR #1696 remains **Draft**. No issue is closed by this register. The SLD workbench is not accepted and commercial readiness is not claimed until the required functional and visual evidence is recorded.


### SLD-16 association projection update — 2026-12-11

- Code present: selected CT/PT/CVT equipment now projects its matching
  Application MeasurementChannel configuration and Protection measurement
  bindings by canonical equipment/instrument identity.
- Code present: selected Relay projects configured Protection functions and
  physical measurement-to-relay-input bindings from Application read APIs.
- Regression authored — unverified: tests cover instrument filtering and Relay
  function/input binding projection.
- Not accepted: execute the tests; verify Inspector rendering and navigation;
  test missing/stale channel and binding references. No tests or Qt GUI were run.


### SLD-16 association integrity correction — 2026-12-11

- Inspector association projections now include canonical source endpoint identity, instrument ratio, result quantity and channel/source identity where available.
- CT/PT/CVT binding projections classify a missing channel and a channel whose source equipment differs from the configured instrument.
- Relay binding projections cross-check referenced protection function identity and measurement channel availability.
- The Properties Inspector renders association integrity diagnostics instead of relying on an apparently populated binding row.
- Added regression coverage for valid associations, missing channels and cross-wired channel sources.
- Status: code and regression authored; execution and Qt visual acceptance remain pending. No CI run and no issue closed.

- Additional Relay regression: a binding to a removed/non-configured protection function is classified as `missing_protection_function`; unavailable read registries are distinguished from confirmed missing records.

### SLD-17 — Explicit terminal reconnect semantics — 2026-12-11

- `ConnectTerminalCommand` now rejects an occupied terminal when the requested endpoint differs from its current endpoint.
- The rejection is structured as `TERMINAL_ALREADY_CONNECTED`; the operation directs callers to `ReconnectTerminalCommand`.
- `ReconnectTerminalCommand` retains the intentional endpoint replacement path, with transaction compensation preserving the previous endpoint on rollback.
- Added focused regressions for occupied-terminal connect rejection, explicit reconnect success/rollback, and topology-invalidation compensation.
- Status: source/test authored and fetched back; tests not executed, no CI, no GUI acceptance.
### SLD-18 — Shared Bus attachment connectivity lifecycle — 2026-12-11

- Added Core Network regression coverage proving that one Bus attachment can index multiple independent Bus-to-Bus Simple Wire relationships.
- Added reversed-endpoint duplicate rejection coverage; the pre-existing relationship must remain intact.
- Added independent removal coverage; deleting one relationship must preserve the other incidence and the rebuilt Bus adjacency.
- Added Network serialization/deserialization coverage for multiple relationships sharing one Bus attachment, followed by connectivity validation and topology reconstruction.
- Existing Core implementation already supports multi-valued Bus attachment incidence, duplicate undirected-pair rejection, independent de-indexing, and Bus-to-Bus projection during topology rebuild. This change adds focused regression coverage rather than duplicating those authorities.
- Application draft preflight only applies single-occupancy checks to equipment terminals; Bus attachments remain multi-connection vertices.
- Status: regression source authored and fetched back. Tests not executed; no CI or live SLD GUI acceptance.
### SLD-19 — Standard equipment insertion contract matrix — 2026-12-11

- Reconciled the canonical Application insertion service, UI insertion tool, and declarative insertion contracts before extending the workflow.
- Confirmed standard series insertion contracts for Breaker (from/to), Disconnector (from/to), Transformer (FROM/TO), and CT primary (P1/P2).
- Confirmed PT (primary_a/primary_b) and CVT (H1/H2) are SHUNT_PRIMARY and are rejected by the series-wire insertion command; they use the explicit two-primary-attachment workflow instead.
- Added parameterized contract matrix tests, canonical creation-command dispatch tests for all supported series equipment families, and an explicit CT secondary isolation assertion.
- Existing Application service already owns atomic replacement of one Simple Wire with two leads, canonical terminal connection commands, Core validation, and insertion result metadata for SLD reconciliation. Existing-equipment drag path reuses Core identity and rejects equipment already connected.
- Status: tests authored and fetched back; not executed. UI runtime/visual acceptance, end-to-end insertion on real Bus-Breaker-Bus and Bus-Transformer-Bus projects remain pending.
### SLD-19 follow-up — PT/CVT shunt interaction lifecycle

- Added a Qt-tool regression for the complete PT shunt authoring gesture:
  place the instrument symbol, select the first explicit canonical endpoint,
  select a second distinct endpoint, and commit exactly one
  AttachVoltageInstrumentShuntCommand. The test asserts endpoint identity,
  phase/conductor mapping, placement, active layer, selection handoff and
  interaction-state cleanup. It exercises the UI gesture boundary only; the
  Application/Core transaction and rendered SLD companion still require
  executed integration and live GUI acceptance.
- Status: test source committed and fetched back; not executed. No CI or live
  Qt acceptance. PR #1696 remains Draft.


### SLD-19 follow-up — PT/CVT Application-to-SLD projection transaction

- Added Application/SLD lifecycle regression coverage for the PT shunt projection boundary.
- The successful path asserts one instrument symbol and exactly two primary lead projections, each retaining its own Core connection identity, endpoint node association and active SLD layer.
- The failure path injects an error before the second lead is created and verifies transaction rollback removes the first lead and the instrument symbol without leaving partial presentation state.
- This directly exercises Application pre-commit reconciliation with the real SLDService and Transaction. It does not execute the Core shunt-attachment service, prove persisted save/reopen, or establish undo/redo and live Qt acceptance.
- Status: test source authored and fetched back; tests not executed, no CI, no GUI acceptance. PR #1696 remains Draft.


### SLD-19 follow-up — PT/CVT projection contract validation

- Hardened the Application pre-commit projection boundary: a shunt result must identify a PT/CVT, exactly two distinct primary terminal roles, and exactly two leads.
- Each lead must carry distinct non-empty SLD and Core connection identities and exactly one terminal endpoint belonging to the new instrument; the two projected terminal roles must match the canonical insertion contract.
- Added a regression for incomplete one-lead metadata, proving rejection occurs before an SLD symbol or lead is created. The successful and injected second-lead failure cases remain covered by the companion lifecycle test.
- Verification boundary: source and test files fetched back from GitHub. Tests not executed; no CI, save/reopen, undo/redo, or live Qt acceptance.


### SLD-19 follow-up — End-to-end PT command transaction

- Added a command-level Application regression that uses the registered PT/CVT insertion handler and the real Core child-command handlers, Core Network connectivity store, SLDService, and shared CommandManager transaction.
- The success path asserts canonical PT registration, both primary terminal attachments, both Core Simple Wire identities, both corresponding SLD lead projections, and then verifies Application undo/redo removes and reconstructs the Core and SLD state together.
- The failure path injects an error while projecting the second SLD lead after the Core PT and both primary connections have been created; it asserts that the command transaction removes the PT, both Core connections, the partial SLD lead, and the SLD symbol.
- The test supplies an explicit phase-domain snapshot with distinct A/B Bus attachment conductor nodes; it does not infer conductor roles.
- Verification boundary: test source fetched back from GitHub. Tests not executed; no CI or live GUI acceptance.


### SLD-19 follow-up — PT and CVT Application/Core/SLD transaction matrix

- Expanded the command-level Application regression from PT-only to a PT/CVT matrix.
- PT uses the canonical primary_a/primary_b terminal roles; CVT uses H1/H2. Both are exercised through the registered Application shunt command, actual Core equipment and Simple Wire child commands, Core connectivity validation, and SLD projection.
- Both equipment families cover successful creation, undo, redo, and injected failure during the second SLD lead projection with transaction rollback assertions.
- CVT nameplate data is explicit (primary/secondary voltage, frequency, polarity); the two primary conductor roles remain explicitly mapped to A/B Bus conductor nodes.
- Verification boundary: test source updated and fetched back from GitHub. Tests not executed; no CI or live GUI acceptance. CVT secondary measurement wiring is not asserted by this primary-only shunt lifecycle test.


### SLD-19 follow-up — CVT secondary measurement isolation

- Added a Core MeasurementProvisioning regression using a real four-terminal CVT model.
- The test verifies H1/H2 are the primary terminals and X1/X2 are the secondary pair; all four begin electrically unattached.
- A voltage MeasurementChannel is provisioned from the canonical X1/X2 pair without attaching either terminal to primary Network topology. The CVT primary terminal H1 is rejected as a measurement-channel source.
- Extended the Application/Core/SLD CVT shunt lifecycle regression to assert X1/X2 remain unattached while H1/H2 are attached through the two primary shunt leads.
- This establishes the domain boundary: primary shunt attachments are electrical topology; secondary X1/X2 are measurement interfaces provisioned as a logical channel. It does not yet cover a complete physical secondary wiring circuit, instrumentation inventory, acquisition, or live sample validation.
- Verification boundary: source/test files fetched back from GitHub. Tests not executed; no CI or live GUI acceptance.



### SLD-19 follow-up — Canonical PT/CVT secondary circuit phase identity

- Audited the existing physical instrumentation wiring model, Application
  inventory validation, MeasurementChannel binding, and PT/CVT circuit editor.
  The branch already contains a typed physical secondary-circuit aggregate,
  carrier routes, terminal blocks/points, fuse and earth accessories,
  persistence, Application mutation, and channel-to-circuit validation.
- Corrected the remaining phase identity inconsistency: a circuit phase is now
  normalized to uppercase at the Core domain boundary. This prevents lowercase
  and uppercase spellings of the same phase from being treated as distinct
  inventory identities while MeasurementChannel matching is case-insensitive.
- Added focused domain regressions for lowercase/whitespace normalization and
  blank phase rejection.
- Verification boundary: implementation and test source fetched back from
  GitHub. Tests not executed; no CI or live Qt acceptance.



### SLD-19 follow-up — PT/CVT editor stale-inventory fail-closed behavior

- Hardened the physical secondary-circuit Inspector panel when the canonical
  Application inventory read fails or no PT/CVT target is selected.
- The panel now disables circuit creation when there is no authoritative
  inventory, clears stale carrier/terminal/accessory choices, clears the
  previous circuit selector, and prevents a previously selected circuit from
  appearing editable after an inventory failure.
- A successful inventory refresh re-enables the create/update action.
- This is a source-level UI state correction. No dedicated Qt interaction
  regression was added in this increment; tests, Qt runtime and GUI acceptance
  remain unverified.



### SLD-19 follow-up — PT/CVT secondary route separation and physical-path Inspector

- The route editor now rejects adding a carrier already assigned to the
  opposite secondary conductor route. Save-time validation independently
  rejects any A/B carrier intersection before constructing the circuit record.
- Existing circuit summaries now resolve each ordered carrier ID against the
  authoritative wiring inventory and display the carrier's physical terminal
  path (designation and terminal-point identity) instead of only listing IDs.
  Missing carrier/path data is rendered explicitly as unavailable rather than
  silently presented as a complete path.
- This is an Inspector-level path projection; the canonical route and its
  continuity/fuse/earth validation remain in the Core inventory aggregate.
- Verification boundary: source fetched back from GitHub. No dedicated Qt
  regression was available or added in this increment; tests and live GUI
  acceptance remain unverified.


### SLD-19 follow-up — PT/CVT individual route editing

- Replaced the previous append/remove-last-only route gesture with an ordered
  route member selector and explicit Move up, Move down, and Remove selected
  operations for each A/B conductor.
- Reordering changes only the selected carrier's position; it does not
  recreate inventory objects or alter the canonical wiring model until the
  engineer commits the circuit through the Application service.
- The serialized ordered route field remains read-only and is synchronized
  from the member selector, preventing direct text edits from bypassing
  registered-carrier selection.
- Updated route labels to describe physical ordered routes rather than
  comma-separated IDs.
- Verification: source fetched back. No dedicated Qt regression was added;
  automated tests and live GUI interaction remain unverified.


### SLD-19 follow-up — Live PT/CVT route-continuity pre-check

- Added an Inspector continuity status for each A/B secondary conductor route.
  It resolves the selected ordered carrier sequence against the active wiring
  inventory, checks that the first carrier contains the exact PT secondary or
  CVT X1/X2 source terminal, checks that the final carrier contains the
  selected destination terminal point, and verifies exact shared terminal
  identity between each adjacent carrier pair.
- Missing/inactive carriers, incomplete terminal paths, missing source or
  destination bindings, disconnected transitions and ambiguous shared
  transitions are reported inline while editing.
- Circuit save now rejects either route when this pre-check reports an issue.
  The check is a UI authoring guard; Core/Application inventory validation
  remains authoritative for record, terminal, accessory, fuse and earth rules.
- Verification boundary: source fetched back. No dedicated Qt regression,
  automated test execution or live GUI acceptance performed.


### SLD-19 follow-up — PT/CVT fuse, earth and terminal-block Inspector detail

- Existing PT/CVT circuit cards now resolve the selected fuse and earth
  accessories against the authoritative instrumentation inventory.
- The display includes accessory tag, kind, live declared state, associated
  terminal-block tag/panel/location, selected terminal-point designations,
  and whether the selected terminal pair is an explicitly declared
  conductive bridge.
- Missing accessories, terminal points or terminal blocks are visibly
  identified as unavailable. Accessory-kind mismatches and undeclared
  conductive pairs are displayed as discrepancies, not treated as valid.
- The Inspector remains read-only for this topology; accessory state changes
  continue through the existing Application inventory lifecycle.
- Verification boundary: source fetched back. No Qt regression, automated
  test execution or live GUI acceptance performed.


### SLD-19 follow-up — PT/CVT live secondary-circuit schematic projection

- Added a dedicated read-only Qt schematic widget to the PT/CVT secondary
  circuit Inspector. It projects the currently selected circuit from the
  same authoritative InstrumentationWiringInventory snapshot used by the
  editor; it does not create a second editable topology model.
- Displays the A/B instrument-secondary source roles, ordered carrier IDs,
  destination terminal-block/terminal-number references, selected fused leg,
  fuse accessory and its input/output terminal points, plus the single-point
  earth accessory and secondary-to-PE terminal points.
- Route connectivity color is conservative and state-dependent: green only
  for IN_SERVICE with CLOSED fuse and earth links; amber for ISOLATED with
  OPEN fuse and CLOSED earth; all other or unavailable combinations are red.
- The fuse marker is associated visually with the declared fused leg. The
  earth path is shown as a separate secondary-to-PE branch; no physical
  carrier position is invented where the domain record does not define one.
- Selection changes reproject the schematic. Empty selection and failed or
  absent inventory clear stale schematic data.
- Verification boundary: source fetched back. No Qt rendering regression,
  automated test execution or live GUI acceptance performed.


### SLD-19 follow-up — Selectable PT/CVT secondary schematic inspection

- Carrier symbols and fuse/earth accessory symbols in the PT/CVT secondary
  schematic are now selectable by mouse. Selection is visualized with an
  outline and updates a dedicated read-only detail area below the schematic.
- Carrier inspection resolves the actual Core cable-core or panel-wire
  record, lifecycle, conductor role, ordered terminal path, equipment/role/
  terminal-point identities and associated physical connection-hop records.
- Accessory inspection resolves its kind/state, terminal-block tag/panel/
  location, declared terminal points, declared conductive pairs and active
  conductive pairs. No inferred electrical continuity is presented.
- Selection is cleared when the schematic is rebound to another circuit or
  inventory snapshot. The interaction is inspection-only; mutations remain
  in the controlled Application lifecycle.
- Verification boundary: source fetched back. No Qt mouse-event regression,
  automated test execution or live GUI acceptance performed.


### PT/CVT secondary terminal-to-terminal trace inspection
- Added selectable source and destination terminal hit regions to the PT/CVT secondary schematic. Selection resolves canonical terminal identity `(equipment_id, terminal_role, terminal_point_id)` and displays the corresponding A/B route trace.
- Selecting a carrier now displays the ordered route from the PT/CVT winding terminal through each carrier's terminal path, with each physical connection hop matched by carrier ID and unordered canonical endpoint identities.
- The trace reports missing carrier records, incomplete terminal paths, disconnected carrier boundaries, missing/ambiguous hop records, non-active hop lifecycle states, and declared destination mismatches. It never infers connectivity from display tags or canvas positions.
- Read-only inspection only; authoring and topology mutation remain in the Application workflow.
- Static fetch-back only. No tests, Qt event simulation, or live GUI acceptance have been run.


### PT/CVT fuse interruption and protective-earth branch trace
- Extended A/B route inspection to resolve the configured fuse accessory by canonical accessory ID and validate FUSE_LINK kind, declared input/output terminal points and explicit conductive pair.
- The fused leg now reports which route carriers expose the configured fuse input/output terminal points. The schematic marks those actual carrier endpoints as FUSE IN / FUSE OUT rather than treating the fuse as an arbitrary conductor break.
- An OPEN fuse is reported as an intentional accessory interruption, distinct from missing/broken carrier or hop records. CLOSED requires both carrier-side point associations; UNKNOWN/REMOVED and invalid accessory references fail closed.
- Protective earth is reported as a separate secondary-to-PE branch, never appended to the A/B measurement return path. EARTH_LINK kind, terminal-point membership, declared conductive pair and accessory state are checked; OPEN PE is separately identified as loss of protective-earth continuity.
- Read-only inspection only. Static fetch-back performed; automated tests and live Qt acceptance not run.

### SLD-19 — PT/CVT secondary structural diagnostic projection

- The PT/CVT secondary schematic now derives a structural diagnostic summary from both canonical A/B terminal traces and the authoritative accessory inventory rather than coloring the route from the manually selected circuit state alone.
- Summary states distinguish INVALID_ACCESSORY, BROKEN_CONDUCTOR, INCOMPLETE_ROUTE, MISSING_PE, OPEN_FUSE, ISOLATED, HEALTHY and UNKNOWN. The displayed summary retains simultaneous findings; precedence only selects the headline state.
- HEALTHY requires IN_SERVICE, CLOSED fuse and earth accessories, and zero discrepancies on both terminal traces. OPEN fuse is reported as an intentional interruption, not a broken conductor. The projection is explicitly structural and does not claim measured continuity or live current flow.
- Corrected a paint-time ordering defect by resolving the fused leg before carrier rendering; removed duplicated trace-discrepancy output.
- Verification: source fetched back from the PR branch and static anchor checks confirmed. No automated tests, Qt runtime, visual acceptance or CI executed.


### SLD-19 — PT/CVT diagnostic classification regression coverage

- Extracted the structural diagnostic precedence into a deterministic classifier that accepts the declared circuit state, fuse state, earth-link state and both terminal trace results.
- Added regression cases for healthy-only-when-both-routes-are-clean, intentional open fuse versus broken conductor, disconnected boundary, incomplete destination, open protective earth, isolated circuit with simultaneous open-fuse finding, invalid/removed accessory with simultaneous findings, and unavailable inventory state.
- The classifier retains all simultaneous findings and selects one headline using documented precedence. These are source-level regression tests; they have not been executed.


### SLD-19 — PT/CVT exact physical-hop Inspector navigation

- Added one selectable Inspector row for each unique physical connection hop belonging to the selected A/B carrier routes.
- Selecting a hop resolves its exact canonical hop ID and carrier ID, displays lifecycle state and both endpoint equipment/terminal/terminal-point identities, and includes the containing A/B route trace.
- Hop rows are generated from authoritative inventory records, deduplicated by hop identity, and included in the schematic's calculated minimum height. They do not infer or create connectivity.
- Verification: source fetched back and static source checks only. No Qt mouse-event test, visual runtime or live GUI acceptance executed.


### SLD-19 — PT/CVT diagnostic finding navigation and schematic interaction regressions

- Diagnostic findings are now rendered as selectable schematic rows and resolve to canonical source records: fuse/earth accessory, physical connection hop, carrier, or circuit record. The Inspector selection detail shows the exact selected record; no topology mutation is performed.
- Added Qt interaction regression coverage for exact physical-hop selection and detail publication, clearing stale hit regions/selection when a new circuit or empty inventory is projected. A further regression verifies OPEN_FUSE and MISSING_PE findings resolve to their exact fuse and earth accessory identities.
- Exposed QMouseEvent through the UI Qt compatibility boundary for consistent event testing.
- Verification: branch source and test files fetched back; static checks only. Qt interaction tests have not been executed; GUI rendering and runtime acceptance remain unverified.

### SLD-19 — PT/CVT wiring-event Inspector invalidation

- Replaced the anonymous wiring-event callback with an explicit handler. On each canonical InstrumentationWiringChanged event, the schematic immediately clears its selected identity and hit regions, updates the Inspector to a refreshing state, then reloads the authoritative inventory and selected circuit.
- Circuit projection replacement and unavailable-inventory handling share the same clear_selection lifecycle, preventing a removed hop/accessory or old circuit identity from surviving a refresh.
- Added event-driven panel regressions for accessory removal, circuit removal, and verifying stale hop selection is invalidated before refresh begins.
- Verification: fetched source and tests back and performed static content checks. Qt tests have not been executed; no CI or live GUI acceptance performed.



### SLD-19 — PT/CVT Inspector project-generation and undo/redo invalidation

- PT/CVT Inspector wiring events are now scoped to the active Application project ID and activation generation. Execute, undo and redo refreshes are accepted only for that exact active scope; stale prior-generation events are ignored.
- ProjectLoaded and ProjectClosed are explicit projection boundaries: activation clears previous-project selection/hit targets before loading the new inventory; close clears the selected equipment target and all project-scoped records.
- Added an explicit panel dispose lifecycle that unsubscribes wiring, project-load and project-close handlers and releases retained project references.
- Added regressions for undo/redo inventory refresh, stale-generation event rejection, project activation reset and project close cleanup.
- Verification: source/test fetch-back and static checks only. Tests, Qt runtime and GUI acceptance have not been executed.


### SLD-19 — Complete instrumentation inventory event scope

- Reconciled InstrumentationWiringChanged validation and Application event publication against the full InstrumentationWiringInventory schema. Events now identify endpoint bindings, CT secondary circuits and PT/CVT secondary circuits in addition to cables, cores, panel wires, signals, hops, terminal blocks, points and accessories.
- Added a regression that constructs one event covering every canonical inventory collection. This prevents PT/CVT Inspector refresh from silently missing changes to its own authoritative circuit collection.
- Verification: source and test fetch-back only; automated tests have not been executed.


### SLD-19 — Failed project activation and rollback recovery

- Added the Application semantic event ProjectTransitionFailed. The transition coordinator publishes it after restoring revision bookkeeping and inspecting the lifecycle's committed rollback state. Notification failure is isolated so it cannot replace the original activation exception.
- The event reports the restored project ID, activation generation, lifecycle state, rollback completeness and failure type.
- PT/CVT Inspector subscribes to this event. A verified ACTIVE rollback reloads the previous project's authoritative inventory and clears transient selection. ROLLBACK_FAILED or identity mismatch clears the target and disables inspection rather than presenting stale records.
- Added UI regressions for complete rollback restoration, incomplete rollback fail-closed behavior, mismatched generation and event metadata, plus Application coordinator tests for restored-scope publication, rollback failure metadata and preservation of the original exception when event transport fails.
- Tests not executed; no CI, Qt runtime or GUI acceptance performed.


### SLD-19 follow-up — Project activation equipment identity isolation

- ProjectLoaded now clears the PT/CVT target as well as the prior inventory, schematic selection and hit regions. A matching equipment ID in the newly opened project is not treated as the same selected engineering object.
- The panel waits for a fresh canonical SelectionProjection before binding the new project's PT/CVT target. A regression covers project switching where the new project reuses the same equipment ID.
- Corrected the Application transition-failure test fixture to initialize the existing _project_lifecycle authority rather than assigning through the read-only project_lifecycle property.
- Status: source and regression authored and fetched back; tests not executed. No Qt runtime, GUI acceptance or CI run.


### INST / SLD-19 — PT/CVT validation ownership correction

- Core InstrumentationWiringInventory now produces structured PT/CVT secondary-circuit diagnostics for missing, ambiguous and inactive physical-hop evidence, open fuse state, open protective-earth bond and declared isolation.
- The Application InstrumentationWiringReadModel carries those findings with the active project ID and activation generation. InstrumentationWiringService rejects candidate inventory mutations that contain ERROR-level PT/CVT physical-hop or PE findings.
- The PT/CVT panel no longer classifies route continuity/accessory validity from UI-generated trace strings and no longer blocks Save using its own route-continuity algorithm. It renders the Core diagnostic status/findings and uses Core finding target identities for navigation.
- Route detail is now a read-only projection of carrier paths, physical-hop records and accessory references. The UI does not infer whether the circuit is electrically valid.
- Added six Core diagnostic regressions and four Inspector read-model regressions. Existing PT/CVT schematic interaction suite now contains 16 test functions.
- Status: implementation and regression source fetched back; all tests remain unexecuted. No Qt runtime, visual acceptance or CI run. Project/revision-level unified diagnostics beyond the instrumentation read-model scope remain open.


### INST-PTCVT — Core diagnostic read model and UI projection boundary

- Core now emits structured PT/CVT diagnostics for physical-hop completeness/ambiguity/lifecycle, fuse-open state, PE-open state and circuit isolation. Application read models carry these findings with project ID and activation generation.
- InstrumentationWiringService rejects mutation candidates with ERROR-level physical-hop or PE findings. Existing inventory construction continues to own carrier path, fuse bridging, accessory identity and service-state invariants.
- PT/CVT schematic renders source carrier paths, hop records and accessory references without independently classifying validity. The Inspector status and navigation targets come from Core diagnostics.
- Added six Core diagnostic regressions and four Inspector projection regressions. Authored, not executed.


### SLD architecture — Application-owned presentation value types

- Removed the direct Application-to-UI dependency for SLD endpoint identity
  and presentation-layer configuration. SLDEndpointKind, SLDEndpoint and
  SLDPresentationLayer now live in the UI-neutral
  core.application.sld_presentation_types module.
- SLDService consumes the Application-owned types. ui.sld.sld_model imports
  and re-exports the exact same class objects to preserve existing UI imports;
  no duplicate value-type definitions or electrical-topology authority were
  introduced.
- Added an AST regression guarding against UI imports from the Application
  service and neutral type module. Authored and fetched back; not executed.
- Static fetch-back confirms the new module and corrected imports. Automated
  tests, Qt runtime, visual acceptance and CI remain pending.


### SLD-LAYER-LOCK — Locked-layer editing contract
- Locked presentation layers now reject mutation of existing content as well as insertion: node position, group transform, symbol presentation, node properties and connection route edits are guarded in Application before mutation.
- Batch position commands apply the same check per member. Failed attempts leave the serialized SLD document and command-history depth unchanged.
- Focused regression authored for position, property and route edits; not executed. Runtime/GUI acceptance and CI remain pending.


### SLD-LAYER-ANNOTATION — Annotation-block lock enforcement
- Annotation-block collection replacement now enforces layer locks by stable block ID. Add, remove, content edit and layer reassignment require the affected source/destination layers to be unlocked.
- Unchanged blocks on locked layers can remain in a replacement payload, permitting edits to unrelated unlocked-layer annotations.
- Regression authored for locked-layer update/removal rejection and no-mutation/history invariants; not executed. Runtime/GUI acceptance and CI remain pending.


### SLD-LAYER-VISIBILITY — Hidden-layer selection lifecycle
- Renderer reconciliation now clears canonical transient selection for committed equipment, committed connections and draft wires when their owning layer is hidden. Selection clearing is domain-aware for draft connections and preserves unrelated selections.
- Hidden-layer content remains in the SLD document and projection; visibility changes do not delete equipment, topology, or presentation records.
- Added a Qt-offscreen regression for a selected committed node becoming hidden. Authored, not executed; GUI and runtime acceptance remain pending.


### SLD-LAYER-LOCK-INDICATOR — Lock badge opacity isolation
- Locked-layer indicators use `ItemIgnoresParentOpacity` so reduced layer opacity does not fade the lock cue. Parent-child visibility remains intact, so hiding the owning layer hides its badge.
- The badge remains non-selectable and non-movable. A Qt-offscreen regression covers effective opacity, hidden-parent behavior and interaction flags; authored, not executed. GUI acceptance remains pending.


### SLD-LAYER-HIGHLIGHT — Instrumentation route highlight opacity isolation
- Instrumentation route highlighting now uses a separate child path overlay copied from the route's selected visual pen and exact local path. The overlay ignores parent opacity so an active route remains legible when its owning layer is faded; the original route retains its layer opacity.
- The overlay remains a child of the route and therefore inherits layer visibility. It accepts no mouse input and is neither selectable nor movable; hit-testing and engineering geometry remain on the canonical route item.
- Clearing the transient highlight removes the overlay and restores the route's normal visual state.
- Added a Qt-offscreen regression for opacity, visibility and interaction flags. Authored, not executed; GUI acceptance remains pending.


### SLD-LAYER-SELECTION-OUTLINE — Equipment and bus selection opacity isolation
- Selection restoration and live SelectionManager change notifications now project selected equipment and bus state into a transient child outline that ignores parent opacity. The outline follows the equipment's local hit shape or the bus's existing span/end geometry; it does not modify the original item, Core equipment, terminal anchors, or electrical topology.
- The outline remains non-interactive, inherits parent visibility and is removed on deselection. SelectionManager remains the semantic selection authority.
- Added a Qt-offscreen regression for faded-layer opacity, visibility inheritance, interaction flags and deselection cleanup. Authored, not executed; GUI acceptance remains pending.


## Required acceptance identifier reconciliation — 2026-12-11

The requested acceptance identifier families were absent from the earlier version of this register. The rows below restore every identifier without inventing criterion-level titles that were not present in the source register. “Criterion-level mapping pending” is an explicit gap, not an implementation claim. All rows remain Open until each identifier is mapped to its exact acceptance statement and backed by executed evidence. “Code present” and “regression authored” elsewhere in this register do not change these statuses.

| ID | Requirement allocation | Authoritative source to inspect | Required evidence | Actual status | Ownership |
|---|---|---|---|---|---|
| EJ-01 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-02 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-03 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-04 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-05 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-06 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-07 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-08 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-09 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-10 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-11 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-12 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-13 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-14 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-15 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-16 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-17 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-18 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-19 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-20 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-21 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-22 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-23 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-24 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| EJ-25 | Engineer Journey; criterion-level mapping pending | Application project/document lifecycle, canonical commands, Core engineering state and SLD workflow | New/open, placement-to-connectivity, edit/undo/redo, save/reopen, and identity-preservation evidence | **Open — not accepted** | PR #1696 — SLD journey; cross-discipline steps remain separately owned |
| WB-COMP-01 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-02 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-03 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-04 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-05 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-06 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-07 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-08 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-09 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-10 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-11 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-12 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-13 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-14 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| WB-COMP-15 | Shared Workbench composition; criterion-level mapping pending | WorkspaceManager, WorkspaceDefinition/Layout, WorkspaceRealizer, EngineeringEditorHost, ControlSurfaceHost and Region composition | Independent region resize/visibility/restore, host mounting, state persistence and selection/navigation evidence | **Open — not accepted** | PR #1696 establishes SLD host contracts; shared extraction follows SLD acceptance |
| SLD-WB-01 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-02 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-03 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-04 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-05 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-06 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-07 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-08 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-09 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-10 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-11 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-12 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-13 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-14 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-15 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-16 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| SLD-WB-17 | SLD Workbench; criterion-level mapping pending | ToolDefinition, UIActionRouter, CanvasComposition, SLDController, DocumentManager and SLD Application/Core services | Executed SLD editor, tool, canvas, connection, insertion, persistence and diagnostic workflows | **Open — not accepted** | PR #1696 |
| INS-01 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-02 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-03 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-04 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-05 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-06 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-07 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-08 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-09 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-10 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-11 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-12 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-13 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-14 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-15 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-16 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-17 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-18 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-19 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| INS-20 | Engineering Inspector; criterion-level mapping pending | SelectionProjectionCoordinator, Application read models, PropertiesPanelWidget and immutable update commands | Equipment selection matrix, ratings/terminals/connectivity/associations, valid/invalid edits, cancel, undo/redo and refresh | **Open — not accepted** | PR #1696 |
| DIAG-01 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-02 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-03 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-04 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-05 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-06 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-07 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-08 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-09 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-10 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-11 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-12 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-13 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-14 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-15 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-16 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-17 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-18 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-19 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-20 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-21 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| DIAG-22 | Engineering Diagnostics; criterion-level mapping pending | Core validators, Application diagnostic/event/read-model services and Messages navigation | Stable code/severity/evidence/target identity, exact navigation, stale-state invalidation and failure-path tests | **Open — not accepted** | PR #1696 |
| CTRL-01 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-02 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-03 | Control Workbench — Ladder authoring and navigation | `InsertLadderRung` Application command/service; `ControlWorkspace` Insert Before, drag reorder preview/commit, stale-safe rung removal and NavigationController zoom/fit; `ControlCanvas` dynamic rail extent; `LadderInteraction` component/rung/connection selection and component removal | Insert/reorder commits cross Application exactly once; preview is transient UI state; selecting a rung clears stale component selection; rung removal revalidates current project identity; component removal dispatches immutable `RemoveControlComponent`; project selection remains canonical; geometry derives from projected read model | **In progress — source regressions authored for selection/removal; execution and engineer-journey acceptance pending** | Madhuri CTL-03 follow-up targeting PR #1696 |
| CTRL-04 | Control palette-to-canvas component authoring | Canonical Core `CONTROL_COMPONENT_CAPABILITIES`; Application `AddControlComponent`; `ControlToolRegistry`; `LadderInteraction`; `ControlCanvas` component projection | NO/NC, coil/set/reset, TON/TOF/TP, SR/RS latch, logic gates, interlock and undervoltage comparator author through the canonical Application path; committed and transient canvas projections retain exact component variant identity | **In progress — source implementation and regression coverage authored; execution/engineer acceptance pending** | Madhuri CTL-04 contribution selectively integrated into PR #1696 |
| CTRL-05 | Capability-driven Control component Configuration Inspector | Core `ControlComponentCapability.configuration_contract()` and editor metadata; UI `ControlInspector` builds typed enum/number/integer fields; immutable `UpdateControlComponent` Application command | All canonical Control component descriptors expose editable fields where configuration exists; fixed contact identity and fixed-type components remain read-only; timer mode/preset, latch priority, interlock condition count and undervoltage pickup/unit are validated and submitted through Application; rejected changes preserve prior projection | **In progress — implementation and regression coverage authored; tests/engineer acceptance pending** | Madhuri CTL-05 contribution targeting PR #1696 |
| CTRL-06 | Control signal authoring and disconnection | Core LogicEngine owns typed endpoint validation, single-input occupancy, cycle detection and connection-derived dependencies; Application connect/disconnect commands preserve undo semantics; LadderInteraction revalidates current component/port/type identity before connect | Boolean-to-Boolean and numeric int/float pairs only; unknown types and Boolean/numeric coercion rejected; duplicate connect is an undo-safe no-op; disconnect undo restores exact connection without deleting independent explicit dependencies; stale component/port/type snapshots cancel gesture | **Implementation slice integrated — acceptance open**; complete component-family matrix, interactive connect/disconnect, component replacement identity policy, undo/redo and save/reopen remain pending | PR #1696 — canonical implementation; CTL-06 source regressions authored, not run |
| CTRL-07 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-08 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-09 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-10 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-11 | Control scheduler and operator cancellation | ControlWorkspace timer/Future polling, Application-owned single-worker executor, ControlCycleService, ControlEngine, LogicEngine, queued UIUpdateBoundary, StatusPlugin and ProtectionWorkspace event bridges | Start/Pause/Resume/Stop/Execute Cycle controls; scheduled and manual cycles run off the UI thread; Pause/Stop are non-blocking; cooperative cancellation rolls back before evaluation commit and prevents partial-cycle dispatch; post-commit dispatch completes atomically | **IMPLEMENTED—UNACCEPTED — component calls cannot be pre-empted; live runtime/GUI acceptance remains open** | PR #1696 |
| CTRL-12 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-13 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-14 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-15 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-16 | Control Workbench; criterion-level mapping pending | Future Control document/schema, signal and I/O identity, bindings, logic validation and execution services | Separate Control acceptance suite; SLD association visibility is not acceptance | **Open — not accepted** | PR #1696 — integrated workbench target |
| CTRL-17 | Control diagnostic target resolution | Application Control read model, canonical action bindings, ControlSignalMapping and project activation identity | Exact Control/component/interlock/input/source identity; explicit resolved/missing/partial/ambiguous outcomes; stale or foreign project identities fail closed | **Implemented — acceptance pending; runtime unverified** | PR #1696 |
| CTRL-18 | Control diagnostic navigation | ControlWorkspace structured diagnostics, Application resolver and canonical SelectionManager control.component domain | Only one exact current-project component may be selected; missing/partial/ambiguous/stale targets do not change selection | **Implemented — acceptance pending; GUI/runtime unverified** | PR #1696 |
| CTRL-19 | Control execution report and operator navigation | ControlCycleResult, structured diagnostics, ControlSignalMapping and ControlWorkspace | Read-only outcome report plus exact navigation to responsible component with matched input/source evidence; no inferred or cross-project target | **Implemented — acceptance pending; runtime/GUI unverified** | PR #1696 |
| CTRL-20 | Control project persistence and save/reopen | ProjectPersistenceService, ControlConfiguration.to_dict/from_dict, ControlSignalMapping.to_dict/from_dict and Application bootstrap activation/save snapshot | Project-owned program/rungs/components/configuration/connections/action bindings/interlocks/feedback and typed signal mapping round-trip with project/generation fencing | **Implemented — acceptance pending; save/reopen unverified** | PR #1696 |
| PROT-UI-01 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-02 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-03 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-04 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-05 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-06 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-07 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-08 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-09 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-10 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-11 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-12 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-13 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-14 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-15 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-16 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-17 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-18 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-19 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| PROT-UI-20 | Protection Workbench; criterion-level mapping pending | Future Protection scheme/zone/relay/element model, measurement bindings, settings, coordination and trip-path services | Separate Protection acceptance suite; Inspector association visibility is not acceptance | **Open — not accepted** | Separate Protection PR — deferred |
| STUDY-01 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-02 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-03 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-04 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-05 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-06 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-07 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-08 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-09 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-10 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-11 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-12 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-13 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-14 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-15 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-16 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-17 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-18 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-19 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-20 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-21 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-22 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-23 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-24 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| STUDY-25 | Studies Workbench; criterion-level mapping pending | Future versioned Study Cases, solver/provider contracts, immutable requests/results and provenance | Separate Studies acceptance suite including stale/partial/failed/cancelled states and report evidence | **Open — not accepted** | Separate Studies PR — deferred |
| TR-01 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-02 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-03 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-04 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-05 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-06 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-07 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-08 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-09 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-10 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-11 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| TR-12 | Transformer equipment study; criterion-level mapping pending | Transformer Core model, Application parameter/update services, Inspector projection and study interfaces | Transformer selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-01 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-02 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-03 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-04 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-05 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-06 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-07 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-08 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-09 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-10 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-11 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-12 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-13 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-14 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-15 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-16 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-17 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-18 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-19 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-20 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-21 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-22 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-23 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-24 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-25 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-26 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-27 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-28 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-29 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-30 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-31 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| MOT-32 | Motor equipment study; criterion-level mapping pending | Motor Core model, Application parameter/update services, Inspector projection and study interfaces | Motor selection, nameplate/rating validation, terminals, connections, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-01 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-02 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-03 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-04 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-05 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-06 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-07 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-08 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-09 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-10 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-11 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-12 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-13 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-14 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-15 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-16 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-17 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-18 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-19 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-20 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-21 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-22 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-23 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-24 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-25 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-26 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-27 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-28 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-29 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| CL-30 | Cable and Line equipment study; criterion-level mapping pending | Cable/Line Core models, Application services, Inspector projection and network connection contracts | Cable/line selection, ratings, terminals, route/connectivity, edits and applicable study evidence | **Open — not accepted** | PR #1696 only for SLD Inspector/connection scope; study scope deferred to Studies PR |
| BUS-01 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-02 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-03 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-04 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-05 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-06 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-07 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-08 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-09 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-10 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-11 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-12 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-13 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-14 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-15 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-16 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-17 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-18 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-19 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-20 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-21 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-22 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-23 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-24 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-25 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-26 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-27 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| BUS-28 | Busbar and substation equipment study; criterion-level mapping pending | Bus Core model, Bus attachment identity, Network topology and SLD projection | Bus attachment multi-connectivity, bus-bus/bus-breaker arrangements, ratings and persistence evidence | **Open — not accepted** | PR #1696 for SLD topology; broader substation studies deferred |
| INST-01 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-02 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-03 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-04 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-05 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-06 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-07 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-08 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-09 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-10 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-11 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-12 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-13 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-14 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-15 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-16 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-17 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-18 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-19 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-20 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-21 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-22 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-23 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-24 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-25 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-26 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-27 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-28 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-29 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |
| INST-30 | Instrumentation; criterion-level mapping pending | CT/PT/CVT Core models, InstrumentationWiringInventory/Service, MeasurementChannel read APIs and Protection binding contracts | Primary topology, secondary physical wiring, carrier/hop/accessory continuity, channel provenance, binding integrity and stale invalidation | **Open — not accepted** | PR #1696 for SLD-facing instrumentation boundary; Control/Protection consumers remain follow-on |


## 2026-12-11 implementation evidence update — SLD lifecycle and diagnostics

| Functional area | Implemented behavior | Owning authority | Verification status |
|---|---|---|---|
| SLD realization teardown | Renderer removal tolerates an absent transient selection-outline registry while continuing selection, snap and scene cleanup. The normal renderer constructor still initializes the registry. | UI SLDCanvasRenderSystem | Code committed; automated verification pending current CI. |
| Locked-layer enforcement | Existing node, connection and annotation edits are rejected before mutation when their owning layer is locked. | Application SLDService | Structured diagnostic correction committed; current PR-head CI running. |
| Locked-layer diagnostics | Rejections expose stable code `SLD_LAYER_LOCKED` and identify the layer plus affected node/connection/annotation and command where available. | Application SLDService → CommandManager → UI | Code committed; focused test execution and GUI acceptance pending. |

These changes do not establish complete SLD acceptance. Terminal-aware placement, insertion/reconnection, CT/PT/CVT association workflows, project save/reopen identity preservation and interactive GUI acceptance remain separate verification gates. No Control, Protection or Studies completion is claimed.


## Execution evidence snapshot — 2026-12-11 (code head 768157e6cd6b8b39df2a3a27630aaf890bd4aa27)

- GitHub Actions startup verification: source integrity/syntax passed; actual Qt application startup passed; runtime engineering smoke passed; `tests/startup/test_startup_lifecycle.py`: 3 passed; relevant regression suite: 50 passed.
- Full suite command: `python -m pytest -q` — 2,063 passed, 88 failed, 32 skipped, 1 warning. The same workflow on the main baseline (76539da18a5ad4098e88ebd2893e50825fe2e279) had 1,934 passed, 95 failed, 32 skipped. Failure-node comparison: zero PR-only failing tests; seven baseline failures are absent on this PR head. The 88 remaining failures are baseline failures and remain open; they are not marked accepted here.
- Solver/provider contract workflow: compileall passed and its focused suite passed (50 tests).
- SLD command lifecycle, Inspector Apply lifecycle, selection projection, PT/CVT secondary diagnostics/schematic and terminal marker cleanup regressions passed on this code head; no manual interactive GUI acceptance was performed.
- Status rule: this evidence snapshot does not close any of the 296 restored acceptance IDs. Their criterion-level mapping remains pending, and each row remains Open until exact criterion-to-evidence mapping and required GUI/project-lifecycle verification are completed.


## Latest execution evidence snapshot — 2026-12-11 (code head 56bbb388bf317df863b1e09ef94e15cb776f3a96)

- The compact-workbench regression now runs at 1024×768, 1280×800 and 1920×1080. The SLD layout and Tool Shelf search tests are included explicitly in the CI relevant-regression command.
- Startup tests: 3 passed. Relevant regression suite: 54 passed, including SLD project persistence/lifecycle, SLD editor layout, Tool Shelf search, transient stability and related project lifecycle checks.
- Full suite: `python -m pytest -q` — 2,063 passed, 88 failed, 32 skipped, 1 warning. Main baseline: 1,934 passed, 95 failed, 32 skipped. Failed-node set comparison: no PR-only failing tests; seven failures from main are absent on this PR head.
- The startup workflow remains red solely because the full suite retains those 88 inherited baseline failures. The DraftNetwork-to-Core commit-boundary workflow and solver/provider contract workflow passed.
- This evidence is headless CI evidence, not interactive GUI acceptance. Manual splitter dragging/restoration, actual project save-close-reopen and the complete engineering journey remain unverified. All 296 acceptance IDs remain Open pending criterion-level mapping and the required evidence per row.

### SLD-08 terminal hit identity disambiguation — 2026-12-14

- Code present — unverified: overlapping terminal-hit resolution now distinguishes terminal_id and draft equipment type as part of the canonical hit identity. Conflicting endpoint identities remain separate candidates and are rejected as ambiguous rather than being collapsed by equipment/role alone.
- Duplicate visual projections of the same complete endpoint identity still collapse to one hit.
- SLD-08 remains Open pending the full supported-equipment terminal hit/snap matrix, topology command integration and interactive GUI acceptance. No tests, CI, Qt runtime or GUI verification were run.
- Follow-up implementation: the ambiguity result factory uses the same complete endpoint identity tuple as hit collection, so distinct terminal IDs/draft equipment families cannot be collapsed after ambiguity is detected. Static fetch-back only; no tests or GUI verification.
- SLD endpoint acquisition follow-up: committed Bus attachment snapping now excludes effectively hidden Bus presentations and rejects duplicate candidates for an explicitly selected attachment identity. Bus-body nearest-attachment selection retains its equal-distance ambiguity guard. Static fetch-back only; no tests or GUI verification.


## Final SLD workbench study reconciliation — 2026-12-14

**Reconciliation baseline:** PR #1696 branch `ui-rebuild/engineering-workbench-foundation`; `main` base SHA `76539da18a5ad4098e88ebd2893e50825fe2e279`. The branch comparison before this register update reported 416 commits ahead and 0 behind, with 54 changed paths. The unsolicited workflow delta was restored to the exact `main` version on this branch.

### Requirement disposition

| Study area | Disposition | Evidence found | Remaining acceptance |
|---|---|---|---|
| A. Workbench composition | **Implemented but unverified** | Four-column body splitter; nested contextual-settings/canvas and Inspector/overlay splitters; user-size capture and restoration; maximize/restore visibility state; compact layout regression source. | Execute Qt layout tests; drag every splitter independently; verify hide/restore and maximize/restore at compact and normal sizes; visually accept Inspector overlay and responsive behavior. |
| B. Tool Shelf | **Partially implemented** | Canonical `ToolDefinition` filtering by editor; `UIActionRouter`-scoped dispatch; active/enabled state refresh; empty state and clear behavior; search now matches every token in any order across display name, ID, category, description, shortcuts and capabilities. New regression source covers token order, shortcut/capability discovery, editor scope and fail-closed routing. | Execute tests; verify keyboard traversal/focus and activation in Qt; verify explicit category/equipment filter interaction if required beyond metadata search. No parallel registry introduced. |
| C. Equipment engineering journey | **Partially implemented** | Existing SLD controller/draft/command path; insertion service and immutable command contracts; route split and terminal-anchor validation; insertion rollback regressions; terminal hit identity and Bus attachment ambiguity corrections. | Placement/rotation/mirroring matrix; transformed anchors; terminal snap matrix; real Bus-Breaker-Bus and Bus-Transformer-Bus; CT/PT and transformer insertion; reconnect UI; invalid-operation feedback; executed transaction rollback and identity checks. |
| D. Engineering Inspector | **Partially implemented** | Application-backed SelectionProjectionCoordinator; selected equipment/read-model projection; parameter editor command path; terminal/connectivity relationship integrity; measurement/protection association projection and stale-reference invalidation source. | Execute selection/edit/undo-redo tests; verify ratings and all supported equipment families in Qt; verify association presentation, diagnostics navigation, validation feedback and stale identity invalidation interactively. |
| E. Document lifecycle | **Partially implemented** | SLD document tabs bind to the existing DocumentManager lifecycle; project transition and projection invalidation paths are present in source. | Execute save/close/reopen and project-switch journeys; compare canonical Core equipment, terminal, connection and SLD presentation identities; verify dirty-state prompts and undo/redo consistency. |

### Architecture disposition

- **No architectural violation confirmed in the inspected composition and Tool Shelf paths.** The canonical ToolDefinition/UIActionRouter, CanvasComposition/SLDController, Application read-model/command path and DocumentManager remain the visible authorities.
- This is a bounded source inspection, not a complete architecture proof. No duplicate engineering authority was identified in the inspected files; full changed-path review and runtime evidence remain required.
- No requirement is classified as architecturally incorrect on the available evidence. The workflow delta was an out-of-scope repository change and has been reverted.
- The PR still combines SLD workbench, insertion/topology, instrumentation secondary-circuit and Inspector projection changes. Separate ownership/review boundaries remain a reviewability gap; do not wholesale reset valid implementation.

### Execution and acceptance evidence

- Local checkout attempt: `git clone --filter=blob:none --no-checkout https://github.com/SubhenduMishra29/GridForge.git /tmp/GridForge` — **not completed**; environment DNS failed with `Could not resolve host: github.com`. Consequently no local pytest, import, compile, Qt runtime or GUI command was executed in this session.
- Tool Shelf token-search and routing regressions were added to the branch, but are **authored, not executed**.
- The workflow delta was restored from `main`; no CI workflow was added or modified by this correction.
- Current-head check-runs for `b2b947299fb9d46b79d89da9dd0de5bd927c2e93`: `startup`, `draft-commit-boundary` and `solver-provider-contract` are all **in progress** with no conclusion yet. No current-head CI result is marked passed or failed.
- Interactive Qt acceptance: **not performed**.
- Visual comparison against the 57-image reference pack: **not performed in this session**.
- Save/reopen and project-switch identity acceptance: **not performed**.

**Release decision:** PR #1696 remains Draft. No SLD journey requirement is accepted solely from source presence or authored tests. Do not merge or close related issues until current-head targeted regressions, CI, interactive Qt acceptance and identity-preservation evidence are recorded.


## Follow-up reconciliation — splitter regression coverage and CI head tracking (2026-12-14)

- The current SLD editor source already contains the splitter-size capture/restore helpers and saved user-size state contributed by the splitter restoration work. Before this follow-up, the active PR #1696 layout test file did not contain the independent-handle or manual-width restoration regressions from draft PR #1698.
- Integrated those two Qt regression cases directly into PR #1696. Coverage now exercises all three outer horizontal handles, both nested vertical handles, and restoration of manually adjusted outer widths after Explorer hide/show. These tests are authored, not executed.
- The Tool Shelf search implementation and its token-order, shortcut/capability, editor-scope and canonical-router regressions from draft PR #1699 are already present on the active PR #1696 branch. PR #1699's patch is therefore superseded by the active branch content; close it as superseded rather than merge a stale-base duplicate.
- PR #1698's source behavior was already present on PR #1696; its missing regression coverage has now been integrated. Close #1698 as superseded after confirming the new test commit is on the active branch. Do not merge either contribution PR.
- CI result boundary: the previous observed head 889ef44799be84541566578e4db66720c69396d2 had draft-commit-boundary and solver-provider-contract pass, while the startup workflow remained in progress. The new splitter regression commit advances the head, so those earlier check results do not establish the status of the new head. Query checks for the latest head before making a current CI statement.
- Local test execution and interactive Qt acceptance remain unavailable in this session. No test pass is claimed for the newly added layout regressions.


## Follow-up status — latest PR #1696 reconciliation (2026-12-14)

- Latest compared branch state: 422 commits ahead of main, 0 behind; 54 changed paths. The workflow path .github/workflows/targeted-remediation.yml is absent from the PR diff.
- Added splitter-handle and manual-width restoration regression cases to tests/ui/editors/test_sld_editor_layout.py on the active PR branch. They cover all three outer horizontal splitter handles, both nested vertical handles, and preservation of user-adjusted panel widths after Explorer hide/show. They are authored, not executed.
- Closed draft PR #1698 as superseded: its splitter implementation was already present in #1696 and its missing regression cases are now integrated directly into #1696.
- Closed draft PR #1699 as superseded: its Tool Shelf metadata search and routing regressions are already integrated into #1696. Neither contribution PR was merged.
- Latest branch head at this status update: 871d14216b45bd55477f77ac50b3d4c5e714b679. The startup, DraftNetwork-to-Core commit-boundary, and solver/provider-contract jobs were in progress at observation. No result is inferred from earlier heads.
- Local Qt/Application/Core tests and interactive GUI acceptance remain unperformed. Keep PR #1696 Draft.


## CI failure reconciliation and engineering-path test corrections — 2026-12-14

### Observed GitHub Actions result on head 6db632140aaadc682608fe83b03eaa0ab8a66c8a

The GridForge startup workflow completed the following successfully: dependency installation, source integrity/syntax, actual application startup, runtime engineering workflow smoke, targeted startup regressions, and the workflow's relevant regression-test step. Its final full-suite step failed: **90 failed, 2,073 passed, 32 skipped, 1 warning**.

The solver/provider contract workflow passed on that head. These results apply only to that exact SHA, not subsequent commits.

Failure attribution from the full-suite log:
- Two failures were in newly added `tests/ui/editors/test_sld_editor_layout.py` splitter-handle cases. The test used `QSplitter.moveSplitter()` with a handle-local coordinate as though it were splitter-local. Replaced it with a real QtTest mouse drag against the handle. The new interaction regression is authored but must be rerun on the next head.
- Two failures were in `tests/core/application/test_draft_wire_reconnect.py` success/duplicate-pair cases. Those fixtures used Core-scoped Junction endpoints but passed `network=None`, contradicting the reconnect handler's explicit requirement for the active Core Network. Updated those fixtures to pass the existing Core-network fixture. This is a test-fixture correction; the production guard remains intact.
- The remaining 86 full-suite failures are distributed across analysis, instrumentation/temperature models, persistence migrations, protection catalog, measurement generation, motor catalog and lifecycle/projection tests. They are outside the focused SLD workbench ownership boundary and are not changed as part of this correction. They remain visible blockers to the repository-wide full-suite acceptance criterion and require separate ownership/triage before merge.

### Latest corrective commits
- `352d850a9932b71cf9bce17ad4e4d7f12d89103e`: replace ineffective splitter coordinate movement with a real QtTest handle drag.
- `b75459d807c495e196762bd14a64c62fa23efcb6`: provide active Core Network fixtures to the two reconnect success/duplicate-pair tests.

No local test was run in this session. Current-head CI was queued/in progress when recorded; rerun/inspect the full suite and confirm both corrected test groups before changing their status to verified.


### Attribution correction — repository-wide failures are not yet proven unrelated

The 86 failures other than the four focused SLD/reconnect test failures have **not** been proven to be pre-existing or unrelated to this PR. They span analysis, instrumentation/temperature, persistence, protection, measurement generation, motor catalog and lifecycle/projection. Several of those domains overlap files and behavior changed in this PR (especially instrumentation wiring, PT/CVT, measurement association and projection). Do not classify these 86 as baseline failures until a comparison run on the exact base SHA `76539da18a5ad4098e88ebd2893e50825fe2e279` or equivalent per-test base-vs-PR evidence is obtained. They remain unresolved CI failures.


### Splitter regression implementation clarification — 2026-12-14

The initial QtTest pointer-drag correction did not change the two outer splitter sizes in the head `83e3db5c83084f046d1552ba48a9845a69c7294e` run; those two assertions still failed. Replaced that fragile offscreen pointer simulation with deterministic `QSplitter.setSizes()` contract coverage: each splitter handle is required to exist, one adjacent pane is expanded while its neighbor contracts, and all non-adjacent panes must retain their sizes. Added a minimum-size precondition so the contracted pane cannot collapse. This verifies independent splitter sizing at the Qt API/layout level; actual pointer dragging remains an explicit interactive GUI acceptance item and is not claimed tested.


### Latest CI evidence and splitter regression correction — 2026-12-14

**Head tested:** `a155e5c3a7af05b0da936fe4d913df2f61c57331` (PR merge ref resolved to `f253ffc26a47138d14bcb990cdf474b9ea7b5992`).

- Solver/provider contract: **passed**.
- Startup workflow: source integrity/syntax, application startup, runtime engineering smoke, targeted startup regressions, relevant regression tests and DraftNetwork-to-Core commit-boundary: **passed**.
- Full suite: **failed — 89 failed, 2,074 passed, 32 skipped, 1 warning**.
- Draft-wire reconnect fixture failures are absent from this run after supplying the active Core Network to the fixtures.
- Three splitter test cases remain failing: body handles 1 and 2 and center vertical handle 1. They were attempting to resize adjacent panes already clamped at their minimum sizes. Commit `9b250fe7cedca494a3031e8444f024b13c41b4f1` changes the test setup to seed feasible, non-minimum sizes before applying the sizing operation. This correction is pending a fresh CI result.
- The prior exact base comparison on older head `83e3db5c83084f046d1552ba48a9845a69c7294e` showed 95 failures on base and 88 on that PR head (86 common, 9 base-only, 2 PR-only splitter failures). That historical comparison is not a substitute for re-running the latest head, and it does not resolve the current 89 failures.

**Acceptance disposition:** splitter resizing remains **implemented/unverified**; deterministic Qt sizing test currently failing on the previous head; actual pointer-drag acceptance not performed. Full-suite gate remains **failed**. No local Qt/Application/Core test execution, live GUI acceptance, save/reopen identity acceptance or reference-pack visual comparison was performed. Keep PR #1696 Draft.


### Splitter regression verification and full-suite failure-set comparison — 2026-12-14

**Tested code head:** `9b250fe7cedca494a3031e8444f024b13c41b4f1`.

- The corrected splitter test setup passed the CI relevant-regression step and is absent from the full-suite failure list. The two outer splitter failures seen on the preceding head are resolved. This verifies deterministic Qt splitter sizing assertions; it does not verify actual pointer dragging in a live desktop session.
- Draft-wire reconnect failures remain absent.
- Startup, syntax/source integrity, actual application startup, runtime engineering smoke, targeted startup regressions, relevant regressions, DraftNetwork-to-Core commit-boundary and solver/provider contract all passed.
- Full suite: **86 failed, 2,077 passed, 32 skipped, 1 warning**.
- Exact failed-test identifier comparison with the earlier PR head `83e3db5c83084f046d1552ba48a9845a69c7294e`: earlier PR 88 failures; current 86; 86 common; two earlier splitter failures removed; zero new failures. The prior exact base comparison established that the same 86 common failures were present on base, while nine base-only failures were already absent on the earlier PR head. Those nine remain absent on this run.

**Updated disposition:** SLD splitter deterministic sizing regression = **implemented and CI-verified**. Actual pointer drag, hide/restore under live GUI interaction, maximize/restore visual behavior and responsive layout acceptance remain **unverified**. Repository full-suite gate still reports 86 failures, but the current failure identifiers match the previously established base-common set; no new failures are present in this comparison. Other SLD engineer-journey requirements (placement, rotation, terminal snapping, B-B-B, CT/PT insertion/reconnect, Inspector command/undo refresh, save/reopen identity and reference-pack visual comparison) remain open pending explicit targeted/GUI evidence. Keep PR #1696 Draft.


### SLD-05 status correction — 2026-12-14

The corrected deterministic splitter sizing regression passed the CI relevant-regression step and the full-suite run on code head `9b250fe7cedca494a3031e8444f024b13c41b4f1`. The two earlier splitter failures no longer appear in the suite. SLD-05 is therefore **implemented with deterministic Qt sizing regression CI-verified**, while live pointer dragging, hide/restore combinations and visual dominance remain unverified until interactive GUI acceptance.


### SLD-07 implementation follow-up — 2026-12-14

- Added group-transform regression coverage for rotation about the selection pivot, persisted symbol-angle changes, scale of symbol geometry and relative node positions, source-presentation immutability, and rejection of incomplete selections.
- Hardened `SelectTool._commit_group_transform` to reject non-finite rotation, scale and translation inputs before command construction, and reject an overflowed/non-finite resulting symbol scale.
- Added parametrized regression cases for NaN and positive/negative infinity in rotation, scale and translation inputs.
- Code and regression files are committed on the PR branch. CI is running; do not mark SLD-07 verified until the new test module passes. Terminal-anchor matrix tests already exist separately; full interactive snapping and undo/redo remain open.


### SLD-07 CI verification — 2026-12-14

**Tested code head:** `98e2ce9bcbe63ed9bb31d53cdfff3c387813ef9d`.

- The full suite executed the new `tests/ui/test_select_tool_transform.py` cases successfully. Group rotation, group scale, incomplete-selection rejection and six parametrized non-finite-input cases pass.
- Startup workflow source/syntax, actual application startup, runtime engineering smoke, targeted startup regressions and relevant regression tests passed. DraftNetwork-to-Core commit-boundary passed. Solver/provider contract passed.
- Full suite: **86 failed, 2,086 passed, 32 skipped, 1 warning**.
- Exact failed-test identifier comparison with the preceding verified head `9b250fe7cedca494a3031e8444f024b13c41b4f1`: 86 failures on each; all 86 identical; zero failures removed and zero new failures. The nine added tests increased the passing count from 2,077 to 2,086.

**Disposition:** group rotation/scale command-construction and finite-input validation are **CI-verified**. The separate terminal-anchor transform matrix tests remain in `tests/application/test_sld_endpoint_geometry.py`. Live single-symbol rotation, pointer-driven group transform, actual endpoint snapping after rotation/scale, undo/redo and visual acceptance remain open. Do not claim the entire SLD-07 journey accepted.


### SLD-07 single-symbol rotation integration regression added — 2026-12-14

- Added Qt-offscreen GraphicsView regressions for clockwise and counter-clockwise rotation of a committed SLD symbol through the SLDController presentation update path.
- Assertions cover stable node coordinates, immutable source presentation, persisted normalized rotation, and terminal-anchor coordinates derived from the persisted presentation transform.
- This complements the already CI-verified group transform command tests and the renderer-independent terminal-anchor matrix tests.
- The new GraphicsView regression is committed but awaiting its current-head CI result. Do not mark single-symbol rotation integration verified until that run completes. Actual key/toolbar GUI input, live snapping, undo/redo and visual acceptance remain open.


### SLD-08 WireTool terminal-hit fail-closed correction — 2026-12-14

- Corrected `WireTool._snap`: once the pointer adapter reports an explicit `CanvasHitKind.TERMINAL`, only the canonical equipment-terminal, draft-equipment-terminal and draft-Bus-attachment resolvers are accepted. Terminal-block, terminal-point and unknown terminal kinds now return no snap rather than falling through to nearest-object snapping.
- This prevents a click on a non-electrical instrumentation terminal from silently acquiring a nearby breaker terminal or Bus attachment by proximity.
- Added regression cases for terminal-block, terminal-point and unsupported terminal hits; they assert generic nearest snapping is never invoked. Added a positive equipment-terminal case asserting exact equipment/role/terminal identity and tolerance are passed to the exact resolver.
- Code and tests are committed. CI is pending; no end-to-end Bus-Breaker-Bus or live GUI connection workflow is claimed.


### SLD-07 / SLD-08 regression verification — 2026-12-14

**Tested code head:** `a5cbfdf0468e9d3af4b3f77d4f77b779d8be38f9`.

- GraphicsView committed-symbol clockwise/counter-clockwise rotation regressions passed. They verify Application-backed SLDController presentation updates, stable node position, immutable source presentation and transformed terminal-anchor coordinates.
- Group rotation/scale tests passed, including endpoint anchor coordinates after the persisted symbol transform. Six NaN/infinity transform-input cases passed.
- WireTool exact equipment-terminal resolver dispatch passed. Terminal-block, terminal-point and unsupported explicit terminal hits all failed closed without invoking generic nearest snapping.
- Startup/source integrity, actual application startup, runtime smoke, targeted startup regressions, relevant regression tests, DraftNetwork-to-Core boundary and solver/provider contract passed.
- Full suite: **86 failed, 2,092 passed, 32 skipped, 1 warning**. Exact failed-test identifier comparison with prior code head `98e2ce9bcbe63ed9bb31d53cdfff3c387813ef9d`: 86/86 identical; zero new failures. Six additional new UI regressions passed.

**Disposition:** SLD-07 single/group transform command and terminal-anchor regressions = **CI-verified**. SLD-08 WireTool exact-identity/fail-closed regression = **CI-verified**. Live keyboard/toolbar use, live terminal snapping, B-B-B workflow, undo/redo and visual acceptance remain open. The full repository suite still reports the same 86 base-common failures; do not describe the full suite as passing.


### SLD-09 Bus-Breaker-Bus Core topology regression added — 2026-12-14

- Added a Core Network regression that attaches Bus A to the Breaker FROM terminal and the Breaker TO terminal to Bus B through two canonical Simple Wire connections.
- The parameterized case verifies that a closed in-service Breaker contributes Bus A ↔ Bus B adjacency, while an open Breaker preserves both terminal connections but does not conduct between the Buses.
- The existing Bus-Bus shared attachment lifecycle tests remain in place. This new test verifies Core switching topology only; it does not yet verify the full UI wire-authoring path, preview, snap identity, rollback or rendered SLD geometry.
- Test commit: `d4acfbffe4cc722fafba48f6a2add756df4883ae`; CI pending.


### SLD-09 B-B-B regression assertion correction — 2026-12-14

The first CI execution reached the new B-B-B test and both closed/open Bus-adjacency assertions passed. The test then failed on an incorrect assertion that Simple Wire should set `Breaker.from_terminal.is_connected` / `to_terminal.is_connected`. That would violate the V2 architecture: Simple Wire incidence is owned by Network.connectivity and does not mutate the physical `Terminal.endpoint` field. The test now asserts each breaker terminal has one canonical Simple Wire incidence in the connectivity store instead. Correction commit: `b9cfeb7bbc573c5f8173e0751085ad9b671555a3`; fresh CI pending.


### SLD-09 Core Bus-Breaker-Bus topology verification — 2026-12-14

**Tested code head:** `b9cfeb7bbc573c5f8173e0751085ad9b671555a3`.

- Closed Breaker case passed: Bus A and Bus B appear as mutual neighbors in `Network.rebuild_topology()` after canonical Bus-attachment ↔ Breaker-terminal Simple Wire connections.
- Open Breaker case passed: both terminal Simple Wire incidences remain registered, but Bus A and Bus B are not electrically adjacent.
- The test verifies Network-owned connectivity incidence rather than `Terminal.endpoint`, preserving the architectural distinction between Simple Wire relationships and direct physical terminal attachment.
- Existing Bus-Bus shared attachment lifecycle and persistence tests remain passing.
- Startup/source integrity, application startup, runtime smoke, targeted startup regressions, relevant regression tests, DraftNetwork-to-Core boundary and solver/provider contract passed.
- Full suite: **86 failed, 2,094 passed, 32 skipped, 1 warning**. Exact failure IDs are unchanged from prior verified code head `a5cbfdf0468e9d3af4b3f77d4f77b779d8be38f9`: 86/86 common, no new failures; the two new B-B-B parameter cases passed.

**Disposition:** Core B-B-B closed/open topology = **CI-verified**. Full UI wire authoring, terminal preview/snap, rollback, SLD route rendering and live GUI acceptance remain open. Do not mark SLD-09 end-to-end accepted.


### SLD-10 / SLD-11 / SLD-12 / SLD-19 regression verification — 2026-12-14

**Tested code head:** `b9cfeb7bbc573c5f8173e0751085ad9b671555a3`.

The full CI suite executed the following existing regression groups without failures:
- `tests/application/test_sld_endpoint_geometry.py`: first/middle/last route splitting, transformed terminal anchors, stale endpoint snapshot rejection, fail-closed resolver behavior and rollback after partial second-wire creation.
- `tests/application/test_electrical_insertion_contract.py`: CT series contract, PT/CVT shunt-only contracts, explicit primary arrangement/roles, switching insertion validation and canonical command family coverage.

These tests are CI-verified, but they do not replace live GUI insertion/preview, route rendering, source/target identity inspection, diagnostics navigation, or undo/redo acceptance. The corresponding engineer-journey rows now distinguish test-level verification from full workflow acceptance.


### Lifecycle, selection, Inspector read-model and undo/redo regression reconciliation — 2026-12-14

**Tested code head:** `b9cfeb7bbc573c5f8173e0751085ad9b671555a3`.

The full suite executed these regression modules without failures:
- `tests/core/application/test_project_lifecycle_r3.py`: SLD save/open restores the document and reopens clean; failed presentation serialization does not mark the project clean.
- `tests/core/persistence/test_project_persistence_sld.py`: SLD document geometry/connections, Core identity and rebuilt topology, symbol transforms/terminal identity/routes, draft rotation/generation, and layer membership package round trips.
- `tests/application/test_sld_command_lifecycle.py`: Application history, undo/redo presentation events, atomic group-transform undo/redo, rollback, stale-member rejection and atomic selection/insertion commands.
- `tests/ui/test_selection_projection.py`: canonical selection identity, terminal/attachment inspection, engineering parameters, measurement/protection associations and projection refresh.
- `tests/startup/test_startup_lifecycle.py`: composition root startup and shutdown lifecycle.

These results verify service/read-model/command/persistence regression behavior. They do not prove interactive Explorer/Inspector synchronization, live DocumentManager switching, visual panel layout, or end-to-end user undo/redo sequences. Corresponding rows have been updated to preserve this distinction.


### SLD-17 — persistent engineering feedback bridge — 2026-12-14

- Added `Controller.status_message_reported` as a typed presentation signal. `show_status_message()` now normalizes non-empty messages, emits the signal, and continues forwarding to the canonical StatusPlugin.
- Connected the signal in the composition root to append tool feedback to the persistent Messages / Events panel, so WireTool and ElectricalInsertionTool rejection messages are not limited to transient status presentation.
- This is a UI-only feedback projection; it does not mutate Core/Application state or invent a second diagnostic authority.
- Remaining: attach canonical target identity to each actionable failure, select/focus the affected equipment or connection from the diagnostic row, and verify invalid topology/stale route/missing-anchor/persistence-gate journeys.
- Source and traceability update only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — identity-bearing insertion diagnostics — 2026-12-14

- Added Controller.show_targeted_diagnostic() and targeted_diagnostic_reported so an actionable UI diagnostic carries the canonical selection identity and domain without creating another domain diagnostic authority.
- ElectricalInsertionTool now reports failed insertion, blocked persistence/commit preflight, and unsuccessful command results against the original connection_id.
- MessagesPanelWidget retains targeted diagnostics across normal panel refreshes. Selecting a diagnostic row applies SelectionManager.select_single(identity, domain="connection") and invokes the existing canonical SLD diagnostic locator to center/focus the matching presentation item.
- Composition root binds the Messages panel to the existing SelectionManager and diagnostic locator. No second selection manager or Core-side UI dependency was introduced.
- Scope remains partial: WireTool topology/preflight and command rejection feedback now carries the snapped target node identity into the same diagnostic navigation path. Terminal-level diagnostics, stale-document activation checks and complete failure-path coverage remain open.
- Source and traceability update only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — Simple Wire rejection diagnostics — 2026-12-14

- WireTool now routes same-equipment terminal rejection, draft preflight rejection, obstacle-aware route failure, Application exceptions and unsuccessful connection-command results through Controller.show_targeted_diagnostic() when the snapped target exposes a stable object_id or draft_id.
- Targeted rows use the existing node selection domain and MessagesPanelWidget navigation path; the diagnostic selects and focuses the snapped equipment presentation rather than creating a new selection mechanism.
- When no stable snapped identity exists, feedback safely falls back to the existing persistent status-message path. Mouse-move preview feedback is not emitted as persistent diagnostics, avoiding per-frame diagnostic spam.
- This does not claim terminal-marker selection or a connection identity for a rejected, uncreated wire. Terminal-level targeting, stale-document activation handling and remaining failure-path coverage remain open.
- Source and traceability update only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — canonical terminal-targeted WireTool diagnostics — 2026-12-14

- Extended WireTool's identity-bearing rejection feedback to prefer the exact terminal selected by the engineer when the snap result exposes a terminal.
- Committed equipment terminal targets use the renderer's canonical selection identity `(equipment_id, terminal_role)` in SelectionManager's `terminal` domain.
- Draft equipment terminal targets use the established `(draft_id, "DRAFT_TERMINAL", terminal_role)` identity in the same domain. These identities match the selectable EquipmentTerminalMarkerItem and DraftEndpointMarkerItem presentation items and the existing SelectionProjectionCoordinator draft-terminal read-model path.
- Bus attachments and non-terminal snaps retain their appropriate equipment-node fallback; no synthetic terminal identity is generated. Terminal markers remain presentation identities and are not promoted into Core EndpointReference or equipment terminal_id.
- Source and traceability update only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — fail-closed stale diagnostic navigation — 2026-12-14

- MessagesPanelWidget now resolves the diagnostic target against the active SLD scene before changing SelectionManager state.
- If the identity belongs to a closed, replaced or otherwise inactive document and cannot be resolved in the active scene, navigation reports that the target is no longer visible and returns without selecting the stale identity.
- Valid targets are centered/focused first and then selected through the canonical SelectionManager terminal/node/connection domain.
- This is an active-scene guard at the UI navigation boundary; it does not claim cross-document diagnostic routing or persistent document-qualified diagnostic identity.
- Source and traceability update only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — terminal Inspector connectivity detail — 2026-12-14

- Committed equipment-terminal Inspector now exposes connectivity-reference status, canonical endpoint ID, inventory endpoint ID and all observed connectivity endpoint IDs separately, so a mismatch or unavailable reference is not presented as a normal attached endpoint.
- The Inspector lists each Simple Wire touching the selected committed terminal, including connection ID/kind, peer endpoint label and integrity state; projection-level connection diagnostics are shown as explicit integrity issues.
- Draft terminal projection now derives matching draft Simple Wire relationships from the Application DraftNetwork snapshot. It displays peer equipment/terminal, Bus attachment or Core Junction references, connection count and connected/unconnected draft state without fabricating a Core terminal ID.
- Draft and committed terminal identity remain distinct. Draft relationships are explicitly marked draft/uncommitted, not passed off as validated Core connectivity.
- Source and register fetch-back only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.


### SLD-17 — terminal Inspector reconnect entry point — 2026-12-14

- Draft terminal connection rows now provide a per-connection Reconnect action.
- The action activates the existing SLD Select Tool and displays the exact selected connection ID plus the supported interaction sequence: select the named Simple Wire, press R, choose source (S) or target (T), snap the replacement endpoint, and commit by click. Escape cancels.
- This is an Inspector entry point into the existing SelectTool reconnect workflow; it does not bypass endpoint snapping, DraftNetwork validation, project/document generation fencing or the Application reconnect command.
- The existing reconnect implementation preserves the opposite endpoint and route and refreshes the SLD presentation after commit.
- Fetch-back only. No tests, imports, CI, workflows, Qt runtime or GUI checks were run, per instruction.

## SLD-17 — Inspector-to-canvas draft-wire selection — 2026-12-14

The terminal Inspector reconnect action now activates the canonical Select Tool, resolves the exact draft Simple Wire by its DraftNetwork connection identity in the active SLD scene, constructs the reconnect hit from the connection item's own route geometry, selects it in the connection domain, and centers the active SLD view on it. The existing R → S/T → endpoint snap/commit flow remains authoritative. The action fails closed when the wire is absent, stale, not a Simple Wire, or on a locked layer. No Core equipment/topology mutation is performed by selection.

## SLD-17 — Inspector direct reconnect arming — 2026-12-14

The terminal Inspector Reconnect action now selects/focuses the identified draft Simple Wire and invokes SelectTool.arm_selected_draft_wire_reconnect(). The method validates the current DraftNetwork record, project identity, document identity and activation generation before arming reconnect mode. The engineer proceeds directly to S (source) or T (target) endpoint choice, then endpoint snapping and commit; R is no longer an extra step from this Inspector entry point. Existing keyboard R behavior remains available. Escape cancels. No Core topology is changed until the existing reconnect commit path executes.


## SLD-17 — reconnect endpoint preview states — 2026-12-14

The SelectTool reconnect interaction now uses PreviewLayer.show_connection_preview when available. Choosing S or T marks the original endpoint being replaced; pointer movement renders a dashed candidate route with distinct valid-target, no-target, ambiguous-terminal, and invalid-target markers/tooltips. The preview remains presentation-only and is cleared by the existing reconnect lifecycle; no Core topology is changed before the Application reconnect command commits. The older polyline preview adapter remains a compatibility fallback.


## SLD-17 — reconnect session invalidation on stale context — 2026-12-14

SelectTool now revalidates the selected DraftNetwork connection identity, project ID, activation generation and active SLD document ID before reconnect pointer movement, endpoint choice and pointer commit. If any component changes or the connection disappears, it clears only its owned transient preview and reconnect state, reports cancellation and requires selecting the current wire again. This prevents a stale endpoint preview or reconnect target from surviving a project/document transition into a later pointer gesture; no Core topology is changed by invalidation.


## SLD-17 — unified reconnect activation validation — 2026-12-14

Keyboard `R` activation and the Terminal Inspector reconnect action now share `SelectTool._arm_draft_wire_reconnect`. The shared entry point enforces the same layer-lock, DraftNetwork connection identity, project ID, activation generation and active document ID checks, then initializes one consistent reconnect session. The Inspector-facing method is now a thin adapter; duplicate activation validation has been removed from the keyboard handler. Stale-session checks during subsequent interactions remain in place.


## SLD-17 — reconnect commit read-back and refresh recovery — 2026-12-14

After `ReconnectDraftConnectionCommand` reports success, SelectTool now reads the active DraftNetwork snapshot back and verifies the exact resulting source/target endpoint pair before attempting SLD presentation refresh. The opposite endpoint is checked for preservation. A failed presentation refresh is retried once because it is a read/projection operation; if both attempts fail, the status explicitly states that the reconnect is committed and verified and instructs the engineer not to repeat the mutation. If post-acceptance read-back fails or disagrees, the UI reports commit confirmation failure—not command rejection—and clears the reconnect session to prevent duplicate submission. No tests, imports, CI, workflows or GUI checks were run per instruction.


### SLD rendering diagnostics — canonical target navigation — 2026-12-14

- Rendering failures that identify a canonical SLD connection or equipment identity now enter the existing targeted-diagnostic path instead of appearing only as unlinked Messages rows.
- Connection failures target the connection identity; equipment/draft-symbol failures target the equipment/draft identity. Failures without a stable target remain ordinary Messages entries; no synthetic identity is created.
- The existing Messages navigation path resolves the target against the active scene before changing selection, then centers the viewport and refreshes the Application-backed Inspector through the canonical selection projection.
- Verification boundary: source change committed and fetched back only. No tests, imports, Qt runtime or live GUI checks were run. Target resolution and Inspector refresh remain unverified interactively.


### SLD connection diagnostic target identity correction — 2026-12-14

- Corrected the diagnostic target contract for failed connection realization. A connection diagnostic now carries the canonical source endpoint owner identity (draft endpoint object ID, or committed equipment/Bus ID) separately from its connection/presentation ID.
- The composition root routes the diagnostic to that endpoint owner through the existing targeted Messages navigation. This avoids attempting to select a removed wire graphics item or confusing the draft render key ("draft:<id>") with the draft connection's semantic selection identity (raw connection ID).
- Connection identity remains available for diagnosis; endpoint-owner identity is used only for safe scene navigation. If no stable endpoint owner exists, the failure remains a plain message.
- Source-only fetch-back verification; tests, imports, Qt runtime and GUI checks were not run. Interactive target selection and Inspector refresh remain unverified.


### SLD wire authoring — source-endpoint document binding — 2026-12-14

- WireTool now captures the active SLD document identity when the engineer acquires the first electrical endpoint, rather than waiting until the second endpoint preflight.
- The existing preflight document-generation guard therefore rejects a document switch between source and target acquisition instead of silently evaluating a source identity from one SLD against the currently active SLD.
- Starting a wire without an active SLD document is rejected before preview state is created. The Application command remains authoritative for endpoint/topology validation and commit.
- Fetch-back/source verification only. No tests, imports, CI, Qt runtime or GUI checks were run; cross-document interaction remains unverified.


### SLD DraftNetwork activation ownership guard — 2026-12-14

- Corrected `DraftSLDProjection.activate_document()` so the requested document must exactly match `Application.presentation.document_id` before it can become the active canvas projection.
- Previously, `project(document_id=...)` correctly avoided publishing a non-active document, but `activate_document()` unconditionally assigned the returned snapshot to `_snapshot`, bypassing that ownership guard. A stale or out-of-order activation call could therefore replace the visible canvas with another document's DraftNetwork.
- Activation now fails closed before changing the active snapshot when the Application has no active SLD document or the requested identity differs. The Application presentation remains authoritative; document-specific cache reads remain separate from canvas activation.
- Source/fetch-back verification only. No tests, imports, CI, Qt runtime or GUI checks were run; delayed activation behavior remains unverified interactively.


### DraftNetwork activation failure preserves retirement state — 2026-12-14

- Hardened `DraftSLDProjection.activate_document()`: when activation temporarily permits a previously retired document so its Application DraftNetwork can be rebuilt, a projection-construction exception now restores that document's retired status before propagating the error.
- This prevents a failed activation attempt from making a removed document eligible for later delayed `DraftChanged` events. Active canvas identity and snapshot are still assigned only after successful projection construction.
- Source-only correction. No tests, imports, CI, workflows, Qt runtime or GUI checks were run.


### Series insertion on uncommitted DraftNetwork wires — explicit rejection — 2026-12-14

- Reconciled the insertion target contract with `SLDConnectionItem.insertion_target()`: a DraftNetwork Simple Wire exposes `draft_connection_id` but intentionally has no Core `connection_id`. The existing series-insertion Application command requires a committed Core connection and must not receive a presentation ID as a substitute.
- `ElectricalInsertionTool` now distinguishes this case at release and reports the exact draft wire identity plus the required next action (commit the DraftNetwork connection first). Other misses now explicitly describe the committed Simple Wire requirement.
- No DraftNetwork-to-Core promotion or topology mutation was added. Source-only correction; no tests, imports, CI, workflows, Qt runtime or GUI checks were run.


### Asynchronous DraftNetwork failed-result presentation — 2026-12-14

- Corrected the Commit Network completion callback to inspect `ApplicationResult.success` after UI-thread finalization. A returned unsuccessful result is now shown with the validation-error role and its diagnostics are surfaced; it is no longer presented as a successful commit merely because the Future completed without raising.
- The existing `complete_network_commit(result)` call remains before result presentation, preserving Application event/finalization and single-flight lock release for both successful and unsuccessful results.
- Source-only correction. No tests, imports, CI, workflows, Qt runtime or GUI checks were run.


### Study ToolShelf dispatch reconciliation — 2026-12-15

- Removed four unbound Study ToolShelf result actions: Inspect Result, Compare
  Results, Plot and Filter. The composition root created StudyToolRuntime but
  never bound the Reports view contract required by those actions; Plot also
  dereferenced that missing view without a guard.
- Retained Run Study through the selected Study Case provider and
  StudyCaseController. Export remains dispatched by WorkspaceSurfaceHost.
- Existing result/archive/transient presentation controls remain in the Study
  Cases/results panels; no second result authority was added.
- Acceptance remains open for plotting, filtering, archived-result inspection,
  full study-type authoring and save/reopen provenance.
- Static source fetch-back only; no tests, imports, CI, runtime or GUI checks.


### Contingency Study Case authoring — 2026-12-15

- Added Contingency Study Case authoring with N-1/N-2/N-3, optional outage
  equipment IDs, voltage bounds and thermal loading threshold.
- Controller creates the existing PowerFlowStudyConfiguration required by
  the Application-registered contingency handler and stores remaining
  parameters in the Study Case configuration mapping.
- Explicit outage IDs are validated against the active Application
  NetworkReadModel, including canonical in-service state. N-k candidate
  feasibility is rejected before case registration when fewer than k
  candidates are available.
- Application execution, cancellation token, project scope and immutable
  result publication remain unchanged.
- Acceptance remains open for candidate type filtering, result inspection
  and outage provenance. No tests/CI/import/runtime/GUI checks were run.


### Contingency candidate type filtering — 2026-12-15

- Added an optional comma-separated equipment-type filter to Contingency
  Study Case authoring and forwarded it through the existing Study Case
  configuration to the registered Application contingency handler.
- Candidate identities and N-k feasibility are now evaluated against the
  in-service NetworkReadModel elements after applying the selected type filter.
- Preserved the prior positional StudyCaseController arguments by adding the
  new filter as a trailing optional parameter.
- Static source fetch-back only; no tests, imports, CI, runtime or GUI checks.


### Contingency Results Inspector — 2026-12-15

- Added an explicit Contingency result presentation branch to the existing
  StudyProjection formatter. It consumes the Application-published immutable
  result value from StudyResultReadModel.
- Exposes overall success/convergence, case counts, failed cases, violated
  cases, critical case identities, critical violations, outage IDs, per-case
  convergence and failure details, and violation category/element/value/
  limit/severity.
- Output is bounded to 50 cases, 50 critical violations, and 20 violations
  per case. Project identity, source revision, freshness and archived history
  continue through the existing Application read model and StudyProjection.
- No result authority, solver, or persistence path was added.
- Remaining: richer case-table interactions, plotting, and archive inspection.
- Verification: source edit and fetch-back only. No tests, imports, CI,
  runtime or GUI checks were run.


### Contextual Study Inspector Integration — 2026-12-15

- Study workspace Inspector now presents the selected immutable Application StudyCaseRow: identity/type, lifecycle, revision freshness, configuration, source revision and execution/solver diagnostics.
- Study Cases Explorer selection drives the Inspector; the Motor Dynamics dashboard remains visible only for Transient Stability.
- No duplicate Study Case lifecycle or mutable UI-owned configuration was introduced.
- Verification: source edit and fetch-back only. No tests, imports, CI, runtime or GUI checks were run.


### Structured Study Inspector Read-Model Presentation — 2026-12-15

- Selected StudyCaseRow details are displayed as bounded key/value sections: Study Configuration, Source Revision / Provenance, and Execution & Solver Diagnostics.
- Published execution/solver/result fields are prioritized; unknown fields remain visible and overflow is indicated.
- The Inspector remains read-only and does not recompute or infer engineering results.
- Verification: source edit and fetch-back only. No tests, imports, CI, runtime or GUI checks were run.


## Follow-on Studies workbench — Power Flow result presentation

| ID | Engineer action / requirement | Authoritative path / evidence target | Current status | Acceptance evidence required |
|---|---|---|---|---|
| STUDY-PF-RESULT-01 | Inspect the solved Bus voltage envelope and identify the minimum/maximum voltage Buses | Application StudyResultReadModel → StudyProjection → Power Flow result formatter | Code present — unverified; minimum/maximum per-unit voltage, Bus identity, spread and unavailable-value count are presented descriptively | Run a representative Power Flow case and reconcile the displayed extrema against the published numerical result; verify missing/non-finite values remain visible as unavailable |
| STUDY-PF-RESULT-02 | Distinguish observed numerical range from engineering acceptance | StudyProjection presentation boundary; solver/analysis owns limits and violations | Code present — unverified; no voltage band or pass/fail decision is inferred in UI | Verify voltage-limit assessment is sourced only from a published solver/analysis result when available |

Verification boundary: source/fetch-back only. No tests, imports, CI, application startup, Qt runtime or GUI acceptance checks were run.




## Power Flow branch and transformer terminal result publication — 2026-12-15

| ID | Engineer action / requirement | Authoritative path / evidence target | Current status | Acceptance evidence required |
|---|---|---|---|---|
| STUDY-PF-RESULT-03 | Inspect line/cable terminal P/Q, current and losses | PreparedPowerFlow → LineFlowCalculator → immutable EngineeringPowerFlowBranchResult → Application StudyResultReadModel → StudyProjection | Source implementation present; terminal P/Q, currents, active losses and reactive terminal balance are published with explicit MVA/kV bases and displayed. Runtime acceptance remains unverified. | Execute a representative Power Flow case containing a line and cable; reconcile both terminal powers/currents and loss balance against the Analysis records and published StudyResult. |
| STUDY-PF-RESULT-04 | Inspect transformer terminal P/Q, apparent power, current and losses | PreparedPowerFlow → TransformerFlowCalculator → immutable EngineeringPowerFlowTransformerResult → Application StudyResultReadModel → StudyProjection | Source implementation present; terminal P/Q, MVA, current, tap, phase shift and losses are published with per-side voltage bases. Rating-based loading remains unavailable. Runtime acceptance remains unverified. | Execute a representative transformer case with different voltage bases and reconcile both terminal quantities and current conversions; add rating-based loading only after authoritative rating/thermal semantics are published. |
| STUDY-PF-RESULT-05 | Avoid false thermal/compliance claims | Prepared engineering result and authoritative rating/thermal violation contract | No thermal pass/fail or loading percentage is inferred. StudyProjection explicitly marks rating-based loading and thermal status unavailable. | Publish an authoritative rating/limit assessment with element identity, measured quantity, unit, limit and violation severity before displaying thermal status. |

Engineering result records are frozen dataclasses and retain only immutable scalar values and canonical branch/Bus identities. Calculations consume the same prepared snapshot and solved Power Flow state; the Study presentation layer only formats the published records.

Verification boundary: source/fetch-back only. No tests, imports, CI, application startup, Qt runtime or GUI acceptance checks were run.


## Power Flow out-of-service equipment result completeness — 2026-12-15

| ID | Engineer action / requirement | Authoritative path / evidence target | Current status | Acceptance evidence required |
|---|---|---|---|---|
| STUDY-PF-RESULT-06 | Preserve switched-out and out-of-service branch/transformer identity in Power Flow results | PreparedPowerFlow → LineFlowCalculator/TransformerFlowCalculator with include_out_of_service → immutable EngineeringPowerFlowResult → StudyResultReadModel → StudyProjection | Source implementation present; preparation retains out-of-service Lines, Cables and Transformers with in_service=False; YBusBuilder excludes them from the numerical network while the engineering result calculators publish explicit zero-flow rows. Projection labels service state. Runtime acceptance remains unverified. | Execute a study with at least one in-service and one out-of-service line and transformer; confirm no element is omitted and no out-of-service element carries non-zero terminal flow. |


| STUDY-PF-RESULT-07 | Inspect branch and transformer MVA loading against declared equipment rating | Core equipment rating → PreparedPowerFlow immutable rating snapshot → Analysis terminal apparent-power/loading result → Application StudyResultReadModel → StudyProjection | Source implementation present; explicit positive Line/Transformer MVA ratings and Cable rated_apparent_power_mva are retained; loading uses the maximum terminal apparent power divided by the declared rating. No conductor ampacity aggregation or thermal pass/fail inference. Runtime acceptance remains unverified. | Execute Power Flow cases with rated and unrated line, cable and transformer equipment; reconcile terminal MVA, declared rating and loading percentage; verify missing ratings and out-of-service equipment display unavailable rather than a fabricated percentage. |

Verification boundary: source/fetch-back only. No tests, imports, CI, application startup, Qt runtime or GUI checks were run.


Verification correction — STUDY-PF-RESULT-06: the prepared inventory now includes out-of-service equipment before the calculators run. YBusBuilder filters those records from admittance assembly by their service flag; the result calculators can therefore retain their identity without affecting the solved network. Source/fetch-back only; runtime acceptance remains unverified.


## SLD validation navigation and Explorer synchronization — 2026-12-16

- SLD-17: Application validation rows now carry typed, fail-closed phase-domain targets only when issue code and element_type prove the SLD node or connection identity namespace. Core equipment identities in SLD_NODE diagnostics are not guessed into node identities. Messages panel resolves active-scene targets before selection; stale targets remain visible and non-navigable.
- SLD-18: Element List listens to the canonical SelectionManager and highlights the matching visible row. Filtering is presentation-only; it does not alter engineering selection.
- SLD-19: Element List supports token-based, case-insensitive search across ID, name, type, nominal voltage and status, with explicit empty/no-match states.
- SLD-20: Inspector parameters are grouped by Application-projected coupling_group without dropping parameters or changing edit authority.

Status: source present — unverified. Source fetch-back only; no tests, imports, CI, application startup, Qt runtime or GUI acceptance performed.


## SLD document activation and persistence — 2026-12-16

- SLD-25: SLD document tabs route pointer and keyboard current-tab changes through the injected DocumentManager lifecycle callback. Refresh is signal-blocked; stale tab identities and already-active selections are ignored.
- SLD-26: Active-document changes mark the persisted presentation collection dirty. Main Save, Save As and project-transition SAVE route through ProjectWorkspaceAdapter; collection dirty state clears only if document order and active identity remain unchanged across save.
- SLD-17 correction: duplicate SLD node IDs and the ambiguous SLD_WIRE_WITHOUT_CORE audit code are non-navigable. The existing phase-domain identity path remains authoritative; no Core equipment identity is inferred from an SLD node ID.

Status: source present — unverified. Fetch-back/static contract inspection only; no tests, imports, CI, startup, Qt runtime or GUI acceptance performed.


## Control cycle execution — explicit simulation time (2026-12-17)

- Control workbench exposes a simulation-time input and passes the explicit finite, non-negative value to the Application cycle boundary.
- The Application remains authoritative for active project and MeasurementChannel clock-domain validation.
- Cycle report no longer presents acknowledged/mismatched physical-feedback categories when feedback evaluation has not occurred.
- Existing project/program/cycle runtime invalidation and cross-workspace history refresh were retained from the foundation source.

Status: source present — unverified. Static fetch-back only; no tests, imports, CI, startup, runtime or GUI acceptance performed. Application clock scheduling, physical feedback evaluation and interactive acceptance remain open.

## Committed Simple Wire endpoint reconnection — 2026-12-17

- SLD-RC-01: Added immutable Application reconnect command with explicit `source`/`target` endpoint selection and expected endpoint snapshots; stale endpoint selections fail closed.
- SLD-RC-02: Core Network replacement preserves the committed Simple Wire ID and unaffected endpoint, validates the replacement through canonical Network connectivity rules, and restores the original relationship if replacement registration fails.
- SLD-RC-03: Application service registers the reconnect command and records transactional rollback; command inverse captures the exact previous endpoint for undo/redo history.

Status: partial source implementation only. SLD projection reconciliation, route ownership/geometry update, event publication, interactive preview/commit/cancel and persistence acceptance remain open. Static fetch-back only; no tests, imports, CI, startup, runtime or GUI checks performed.

### Committed Simple Wire endpoint reconnection — projection coordination update (2026-12-17)

- SLD-RC-04: Application pre-commit now reconciles the persistent SLD companion using its explicit `core_connection_id` binding; it does not assume Core and SLD IDs are identical.
- SLD-RC-05: Only the selected source/target SLD endpoint is rebound. The unaffected endpoint object and terminal-point anchor, route geometry, route ownership, presentation owner, layer and companion identity remain unchanged.
- SLD-RC-06: SLD projection changes participate in the same Application transaction and register an inverse; topology, network and SLD presentation events are published for committed reconnection.

Status: Core/Application/SLD projection source present — unverified. Interactive canvas selection, snapping, preview, confirmation/cancellation, save/reopen acceptance and GUI behavior remain open. Static fetch-back only; no tests, imports, CI, startup, runtime or GUI checks performed.

- SLD-RC-07: Reconnection command construction now rejects non-terminal replacement references; a visually nearby Bus/Junction cannot be accepted as a terminal snap target.

Status remains source-present / unverified. Interactive tool workflow and persistence acceptance remain open.


## Study execution manifest and archive provenance — 2026-12-17

- Study execution results now carry an immutable Application-owned manifest binding Study identity, project activation generation, study type, source revision, captured topology revision and draft provenance.
- Completed, cancelled and failed outcomes carry the manifest; archive-durability rewrapping preserves it. Study Result archive schema v10 stores and validates the manifest while preserving the historical v1-v9 decoding contract.
- Built-in handlers report solver provenance as `not_reported`. An optional per-orchestrator recorder captures resolved provider/backend details only after successful solver instance initialization/registration; standard Study handlers are not yet wired to it, so actual provider execution is not claimed.
- Reconciled from Madhuri PR #1806 into #1696.

Status: source present — unverified. Static fetch-back only; no tests, imports, CI, startup, runtime, GUI or numerical acceptance performed. Per-study provider composition, canonical Study Case fingerprint/revision, exact solver build/runtime identity, replay/equivalence policy and UI disclosure remain open.


### STD-018 correction — StudyResult manifest field
- Declared the optional `execution_manifest: StudyExecutionManifest | None` field on StudyResult, matching its validation and archive serialization path. Appended after existing defaulted fields to preserve positional constructor compatibility.

Status: source present — unverified. Static inspection only; no tests, imports, CI, startup, runtime or GUI acceptance performed.


## Study Result evidence eligibility — 2026-12-17

- Live Study Result read models now expose `evidence_eligible` separately from `current`, with stable refusal codes: execution not completed, result discarded, draft snapshot stale and live result not current.
- Study Result export surfaces the decision and refusal codes in its provenance payload. This is an explicit eligibility label, not a hard prohibition on provenance-preserving export of stale results.
- Archived historical eligibility, result navigation/playback/report gates and a shared consumer-wide decision remain outstanding.

Status: source present — unverified. Static fetch-back only; no tests, imports, CI, startup, runtime, GUI or numerical acceptance performed.


## 2026-12-17 — Study Case input identity (STD-017/018)
- Study Case authoring now emits a monotonically increasing case revision and deterministic SHA-256 fingerprint over study type plus canonical typed configuration.
- Execution requests and StudyExecutionManifest bind the exact authored case revision/fingerprint; terminal failures preserve the same identity.
- Archive schema v10 additively stores the pair and remains backward compatible with older manifests; JSON/CSV exports expose the case identity.
- Unsupported/non-finite/cyclic configuration values fail closed rather than receiving unstable repr()-based fingerprints.
- Static source fetch-back only; no tests/imports/CI/runtime/GUI/numerical checks executed. Remaining: compare live Study Case fingerprint against result manifests in the shared evidence-eligibility gate and wire solver/runtime build identity.


## 2026-12-17 — shared Study Case-aware evidence eligibility (STD-017)
- Live Study Result projections now compare execution-manifest case revision and SHA-256 fingerprint against the currently authored Application Study Case.
- Evidence eligibility fails closed for missing historical provenance, missing current case, revision mismatch or fingerprint mismatch, in addition to existing status/discard/draft/project revision checks.
- Mismatched results remain readable and exportable as historical numerical records, but are marked stale and evidence-ineligible. Archived read models retain the original case identity when available.
- Application connects the active Study Case registry to the canonical StudyReadService; JSON/CSV exports expose case identity and refusal reasons.
- Static source fetch-back only; no tests/imports/CI/runtime/GUI/numerical checks executed. #1696 remains Draft.


## 2026-12-17 — evidence eligibility at comparison and inspector boundaries
- Live result comparison (transient and non-transient) now consumes the shared StudyResultReadModel.evidence_eligible decision and refuses numerical deltas when either live input is ineligible, preserving refusal codes in diagnostics.
- Study Inspector execution details display evidence eligibility, refusal reasons and Study Case revision/fingerprint; historical values remain inspectable.
- Application single-result JSON export now includes case revision/fingerprint and existing eligibility reasons. Shared JSON/CSV exports include the same provenance.
- Static source fetch-back only; no tests/imports/CI/runtime/GUI/numerical checks executed. Inventory of any independent report/consumer adapters remains open.


## 2026-12-17 — Reports and Protection evidence-consumer gates
- Reports workspace surfaces evidence eligibility in every live result row and supports direct filtering of eligible versus ineligible results; Current/Stale remains a separate freshness dimension.
- Protection coordination reports and plots exclude any result rejected by the shared Application evidence-eligibility read model, and disclose the excluded count.
- Static fetch-back only; no tests/imports/CI/runtime/GUI/numerical checks executed.


### Committed Simple Wire interactive reconnect — 2026-12-17

- SLD-RC-08: SelectTool accepts an unambiguous committed Core Simple Wire hit as well as the existing DraftNetwork wire hit. The committed path reads immutable Application NetworkReadModel.simple_wires records and captures active project activation/document identity.
- SLD-RC-09: The existing R → S/T → exact terminal snap → transient preview → click-to-commit/Escape-cancel interaction dispatches ReconnectSimpleWireConnectionCommand for committed wires; the DraftNetwork command path remains separate.
- SLD-RC-10: Committed reconnection reads the Network snapshot back after Application.execute and compares both canonical topology endpoint identities before reporting success. A post-commit readback failure is not reported as a rejected command and must not be retried.

Status: source present — unverified. No tests, imports, CI, startup, runtime, GUI, save/reopen or undo/redo acceptance were run. PR remains Draft pending those checks and integration review.


### Committed Simple Wire revision and history scope — 2026-12-17

- SLD-RC-11: Committed reconnect advances the authoritative topology revision and participates in the Application SLD connection/document history scope, in addition to the existing Core/SLD transaction and semantic events.
- Status: source present — unverified. Undo/redo, study invalidation, save/reopen and interactive acceptance remain unverified.


### Committed reconnect activation/document fencing — 2026-12-17

- SLD-RC-12: Reconnect commands carry captured project identity, activation generation and SLD document identity. Application validates all three inside the transactional pre-commit boundary; inverse commands retain the same scope.
- Status: source present — unverified. Transactional stale-project/document rejection and undo/redo acceptance remain unverified.


### SLD Terminal Inspector — committed Simple Wire reconnect — 2026-12-17

- SLD-08 / SLD-17: Terminal Inspector exposes the canonical Reconnect action for both draft and committed Simple Wire terminal references. The action selects exactly one matching projected SLD connection, rejects duplicate/ambiguous hits and locked layers, and arms the existing SelectTool reconnect interaction.
- Committed reconnect continues through ReconnectSimpleWireConnectionCommand and Application/Core/SLD transaction; draft reconnect continues through ReconnectDraftConnectionCommand. The Inspector adds no direct mutation path.
- Status: source present — unverified. Inspector rendering, focus behavior, committed/draft click-through, stale document handling and live Qt acceptance remain open.


### Committed Simple Wire reconnect — fail-closed SLD companion consistency (2026-12-17)
- Active-document pre-commit reconciliation now requires exactly one SLD companion for a committed Simple Wire selected in the SLD canvas; the companion is resolved by explicit `core_connection_id`.
- Missing, duplicate or wrong-kind companion mappings fail before commit so the Application transaction can roll back the Core reconnect and preserve Core/SLD consistency.
- Commit: a380b0c8478ec8ee3ddb346be3c8a5b06d506ce5.
- Static source fetch-back only; behavioral, persistence and undo/redo acceptance remain unverified. No tests/imports/CI/runtime/GUI checks executed.


### SLD-17 wire diagnostic identity navigation correction — 2026-12-17

- Added the unambiguous SLD connection audit codes `SLD_CONNECTION_ENDPOINT_MISMATCH` and `SLD_ENDPOINT_NODE_UNRESOLVED` to the ValidationProjection navigation allow-list. Their Application audit payloads identify the persistent SLD connection, not a Core connection.
- Kept `SLD_WIRE_WITHOUT_CORE` excluded because its identity may be a Core connection ID. Unsupported codes, mismatched element types and blank/missing identities remain non-navigable.
- Added focused regression coverage for accepted and fail-closed diagnostic identities.
- Static source/test/register reconciliation only. Tests, imports, CI, Qt runtime and GUI acceptance have not been run.

### SLD-17 — WireTool duplicate-connection rejection navigation — 2026-12-17

- When WireTool detects that a draft endpoint pair already exists, it reports the rejection through the existing targeted diagnostic path using the exact target snap. This selects/focuses the snapped terminal rather than emitting status-only feedback.
- No synthetic draft-connection selection key was introduced; the existing canonical terminal identity resolver remains authoritative.
- Added a focused regression for targeted duplicate rejection.
- Static source/test/register reconciliation only. Tests, imports, CI, Qt runtime, stale-target handling and GUI focus acceptance have not been run.


### SLD-17 — Canonical terminal rejection identity regression (2026-12-17)

- Added parameterized regression coverage for `WireTool._report_targeted_feedback()`: committed equipment terminals resolve to `(equipment_id, terminal_role)`; draft equipment terminals resolve to `(draft_id, DRAFT_TERMINAL, terminal_role)`.
- Both paths must call `Controller.show_targeted_diagnostic(..., domain="terminal")`; generic status feedback is rejected by the regression.
- This complements the existing duplicate draft-wire targeted rejection and ValidationProjection allow-list corrections already integrated into this branch.
- Status: regression authored and fetched back; not executed. Full command-family, stale-target and active-document GUI acceptance remain open.

### SLD-17 — Unified WireTool Application-command rejection feedback (2026-12-17)

- Consolidated the `ApplicationError`/`ValueError` exception path and unsuccessful `ApplicationResult` path into `_report_connection_rejection()`.
- Both outcomes now apply the same preview-invalid state, terminal marker feedback, exact snapped-target diagnostic navigation and preview refresh sequence.
- Added a focused regression asserting the ordered feedback sequence and preservation of the exact target snap.
- Status: source and regression authored; not executed. Command-family tests and active-document Qt acceptance remain open.


### SLD-17 — Target unsuccessful electrical insertion results (2026-12-17)

- Audit found an asymmetric path in `ElectricalInsertionTool.on_mouse_release`: raised `ApplicationError` and retryable `RuntimeError` failures used `_report_targeted_feedback`, but an unsuccessful returned `ApplicationResult` used status-only feedback.
- Changed the unsuccessful-result branch to use the same targeted connection diagnostic, keyed by the already-resolved `target.connection_id`; no endpoint identity is inferred from error text or Core metadata.
- Added a regression for a failed insertion result, asserting the exact connection identity/domain and retained retry target.
- Status: source and regression authored; not executed. Active-document diagnostic navigation remains acceptance work.


### Workspace preferences — 2026-12-17

| ID | Requirement | Current status | Remaining acceptance |
|---|---|---|---|
| WB-PREF-01 | Workspace-specific region visibility schema | Code present — unintegrated | Bind persisted visibility to WorkspaceManager candidate layout and canonical region realization |
| WB-PREF-02 | Workspace-specific splitter dimensions/proportions schema | Code present — unintegrated | Capture/apply actual splitter state in SLD, Control, Protection and Study editors |
| WB-PREF-03 | Schema, workspace, region, type and feasible-dimension validation | Code present — unverified | Add focused source regressions; execute only when testing is authorized |
| WB-PREF-04 | Restore through WorkspaceManager → WorkspaceController → WorkspaceRealizer | Implemented — unverified | Static source fetch-back; GUI transition and rollback acceptance deferred |
| WB-PREF-05 | Rollback on realization failure | Implemented — unverified | Failure-injection/runtime acceptance deferred |
| WB-PREF-06 | Canonical defaults and deterministic reset | Implemented — unverified | Reset GUI acceptance and splitter default proportions deferred |
| WB-PREF-07 | Keep preferences outside electrical project data | Implemented — unverified | Static composition inspection; persistence location is QSettings |

The persistence contract is authored in `ui/workspace/workspace_preference_store.py`.
Activation, splitter capture/restore, rollback and reset are now wired. GUI acceptance remains deferred; no runtime success is claimed.
No tests, imports, GUI, CI or runtime checks were run.

### SLD-17 — PT/CVT shunt rejection navigation (2026-12-17)

- Audited `_commit_shunt()` and the Application shunt attachment result contract. Added `_report_shunt_rejection()` for unsuccessful results, structured `ApplicationError`, retryable persistence-gate errors and expected construction/validation errors.
- The reporter prefers explicit `equipment_id` + `terminal_role` from structured error details; otherwise it targets endpoint B only when it is a canonical terminal `EndpointReference`. Bus attachments and ambiguous endpoint-pair failures remain status-only; no locator is inferred.
- Added regressions for structured-detail targeting and selected-terminal fallback.
- Status: source and regressions authored; not executed. Bus attachment targeting and active-document Qt navigation remain acceptance gaps.

### Workspace preferences — activation and editor integration (2026-12-17)

- Wired the UI-owned preference store into application composition and WorkspaceController.
- Workspace activation now loads the matching workspace record and passes it to WorkspaceRealizer; the realizer applies visibility and splitter dimensions after editor activation, inside its existing rollback boundary.
- WorkspaceRealizer captures the previous editor's visibility and splitter sizes before transition and reapplies them if candidate realization fails.
- SLD, Control, Protection and Study editors now expose stable region-visibility and splitter-size capture/restore methods.
- Corrected splitter identifiers to match actual editor composition: SLD uses body/center/sidebar; Control, Protection and Study use body/left/center/sidebar/bottom.
- SLD region-visibility changes are persisted immediately; splitter dimensions are captured on workspace transition, deactivate or close.
- Explicit WorkspaceLayout application remains authoritative and is not overwritten by stored preferences.
- Static source fetch-back only. Tests/imports/CI/runtime/GUI checks were not run. Reset-to-default semantics and resize-time persistence still require final integration.

- Completed deterministic Reset to Default: the controller removes only the active workspace's saved preference record, the realizer clears editor user overrides before applying canonical defaults, and failed realization restores the previous saved preference record and rebinds change notifications.
- Splitter drag notifications now persist current dimensions for all four editor workspaces. Zero-geometry splitter vectors are omitted rather than stored as unusable dimensions.

### SLD-17 — PT/CVT Bus-attachment diagnostic navigation (2026-12-17)

- Preserved `EndpointReference.bus(bus_id, attachment_id)` as the diagnostic identity; no synthetic terminal role or new Core identity is introduced.
- Extended MessagesPanel and PropertiesPanel navigation to accept a locator-resolved selectable identity/domain while retaining legacy boolean locator callbacks.
- The main SLD locator resolves the active Bus graphics item, validates and focuses its exact `attachment_position(attachment_id)`, then selects the owning Bus node. Missing Bus items, unsupported anchors and stale targets fail closed.
- PT/CVT shunt rejection reporting emits `bus_attachment` targets for canonical Bus endpoints or structured `bus_id` + `attachment_id` details. Terminal targeting remains unchanged.
- Added regressions for Bus target emission, structured identity precedence, locator-to-node selection, legacy boolean compatibility and stale-target rejection.
- Status: source and regressions authored; not executed. Active-document Qt click-through remains an acceptance check.


### SLD-17 — Equipment-terminal diagnostic anchor navigation (2026-12-17)

- Audited the integrated PT/CVT terminal target shape: `(equipment_id, terminal_role)` is not a graphics `object_id`, so the prior composition-root locator could not resolve it directly.
- Added `focus_sld_diagnostic_target()` as a presentation-only resolver shared by the composition root. For terminal diagnostics it finds the active EquipmentItem, resolves exactly one matching `snap_points()` terminal anchor, centers the viewport on that anchor, and returns the owning equipment node/domain for SelectionManager selection.
- Existing Bus-attachment exact-anchor handling and ordinary node/connection navigation are retained in the shared resolver.
- Missing equipment, hidden items, missing/duplicate terminal anchors and stale targets fail closed; no guessed locator or new Core identity is introduced.
- Added focused tests for exact terminal focus, Bus compatibility, ambiguous/missing terminal anchors and hidden equipment.
- Status: source and regressions authored; not executed. Qt click-through and CI remain acceptance checks.


### Preference restore validation and transaction closure — 2026-12-17

| ID | Requirement | Current status | Remaining acceptance |
|---|---|---|---|
| WB-PREF-01 | Independent visibility for SLD, Control, Protection and Studies | Manager candidate layout and all four editor adapters implemented — unverified | Run per-workspace visibility round-trip and contextual visibility checks |
| WB-PREF-02 | Per-workspace splitter dimensions and proportions | All four editors capture/apply sizes; controller derives normalized proportions — unverified | Verify resize scaling and optional splitter configurations on actual windows |
| WB-PREF-03 | Schema, workspace, region, type and feasible-dimension validation | Store, manager and editor adapters reject incompatible values — unverified | Execute malformed/stale/unknown-region/child-count/minimum-extent regressions |
| WB-PREF-04 | Restore through WorkspaceManager → WorkspaceController → WorkspaceRealizer | Integrated in source — unverified | Verify all application composition and project lifecycle entry points |
| WB-PREF-05 | Rollback on realization failure | Realizer restores previous captured editor preferences; controller retains persisted values on failed reset — unverified | Inject editor activation and preference application failures and inspect rollback |
| WB-PREF-06 | Canonical defaults and deterministic reset | Reset clears overrides through the existing realization transaction and removes settings only after success — unverified | Verify reset behavior for each workspace and failure retention |
| WB-PREF-07 | Presentation preferences isolated from electrical project data | UI-owned QSettings store remains separate from project serialization — unverified | Inspect project save/reopen and confirm no preference fields enter .gridforge data |

This contribution is code hardening and integration against the latest fetched #1696 source. Runtime acceptance remains explicitly pending because testing was prohibited for this work slice.


### SLD-17 — Duplicate node diagnostic target suppression (2026-12-17)
- ValidationProjection gathers identities reported by SLD_NODE_ID_DUPLICATE and suppresses navigation for every sibling issue carrying the same ambiguous SLD node ID.
- All validation rows remain visible; unique node identities retain their existing navigation target.
- Focused regressions authored for duplicate suppression and unique identity preservation.
- Status: source and regressions authored; not executed. Qt click-through remains pending.

### SLD-08 — Committed Simple Wire Bus-attachment reconnect (2026-12-17)
- ReconnectSimpleWireConnectionCommand accepts canonical Bus attachment endpoints in addition to equipment terminals.
- SelectTool normalizes replacement endpoints as terminal or Bus TopologyEndpointReference and validates committed endpoint snapshots against both supported endpoint kinds.
- Existing Application transaction, endpoint snapshot fencing, project/document scope, stable connection identity and SLD refresh remain authoritative.
- Status: source integrated; endpoint-kind regressions and live SLD reconnect acceptance remain pending.


### SLD electrical insertion — canonical creation parameter enforcement (2026-12-17)

- `ElectricalInsertionService._validate_creation_parameters()` now derives required engineering fields from the canonical Application `CreationDefinition`; the insertion service no longer carries an incomplete duplicate required-field table.
- New Breaker insertion requires voltage/current/interrupting ratings; new Disconnector insertion requires voltage/current ratings; Transformer and CT insertion use their canonical required parameter definitions.
- Existing equipment insertion passes an explicit empty required-field override so the existing Core object is reused without being reconstructed from creation data. Existing equipment type, terminal identity, physical conductor construction and topology checks remain active.
- Added regressions for missing canonical engineering parameters and the existing-equipment reuse exception.
- Status: implementation and regression source authored; tests not executed. Core insertion, SLD projection, persistence and undo/redo runtime acceptance remain pending.

- Contribution tracking: Draft PR [#1823](https://github.com/SubhenduMishra29/GridForge/pull/1823), targeting `ui-rebuild/engineering-workbench-foundation` at base SHA `61628a7346b11218459a5d6df4884bb328ade06e`. Kept Draft; reconciliation and runtime acceptance remain pending.


### SLD-08 — committed Bus attachment wire authoring (2026-12-17)
- BusItem exposes presentation-only node-kind metadata; MouseEventAdapter carries it in CanvasHitTarget without changing the canonical Bus object identity.
- WireTool routes an explicit committed Bus-body hit to SnapSystem.snap_bus_attachment for that Bus ID. It does not use global nearest-object snapping as a fallback when the Bus attachment cannot be resolved within the endpoint tolerance.
- This closes the committed-Bus endpoint resolver gap for the existing DraftNetwork Bus/Breaker authoring path. Application-owned DraftNetwork commands, commit validation, Core connectivity and SLD projection remain the mutation authorities.
- Regressions authored for exact Bus resolver dispatch, fail-closed no-fallback behavior and hit metadata propagation. Tests not executed; interactive Bus–Breaker–Bus acceptance remains open.


### SLD-20 — Electrical connection and insertion coverage audit (2026-12-17)
- Source-audited the built-in equipment catalogue, canonical Draft endpoint kinds, DraftConnection Simple Wire contract, shared connection preflight, Core EndpointCompatibility/electrical-boundary resolver, phase-domain conductor validation, and Application electrical insertion contracts.
- Canonical endpoint families: Bus attachment, equipment terminal, and Core Junction. Junction is a topology endpoint, not an equipment terminal. DraftConnection represents Simple Wire only. Line and Cable are modeled branch equipment with FROM/TO terminals, not alternate wire kinds.
- Built-in SLD equipment families: Bus; Line/Cable/Transformer; Switch/Breaker/Disconnector/Fuse; Load/Generator/Synchronous Machine/Motor; Shunt/Capacitor/Reactor; Solar/Battery/Grid; CT/PT/CVT; Relay.
- Existing insertion contracts: Breaker, Disconnector, Transformer and CT primary are series candidates. PT and CVT primary are shunt-only and require explicit conductor/phase mapping; phase-to-earth remains rejected until a typed earth endpoint is available.
- This is a source inventory, not proof that every pair is supported or accepted. Core EndpointCompatibility and phase-domain rules remain authoritative; invalid pairs must reject rather than be made connectable by a generic UI fallback.
- Open coverage requiring explicit positive/negative regression and/or GUI acceptance: CT/PT/CVT secondary-to-measurement/protection circuit wiring; neutral/earth attachment cases; source/load/shunt terminal combinations; Line/Cable branch creation and replacement; all supported Junction endpoint combinations; and the complete equipment/terminal pair matrix.
- Next implementation: derive a parameterized endpoint-pair matrix from canonical Core terminal roles and compatibility rules, then add positive and negative Application/Core regressions and close any missing command/UI paths. Tests and GUI checks were not run; no CI, imports, startup or runtime checks were run.


### SLD-21 — Measurement-secondary isolation across all topology endpoint kinds (2026-12-17)
- Core now validates every Simple Wire topology pair through EndpointCompatibility.validate_topology_pair, including terminal↔Bus, terminal↔Junction and terminal↔terminal relationships.
- CT/PT/CVT measurement-secondary terminals are rejected from ordinary Simple Wire wiring even when the opposite endpoint is a Bus attachment or Junction. Terminal-to-terminal phase/domain compatibility remains unchanged.
- DraftNetwork authoring preflight invokes the same shared Core rule rather than skipping compatibility whenever a Junction participates.
- Junction membership and ownership remain validated by Network/DraftNetwork; this correction does not relax endpoint membership, terminal occupancy, duplicate-wire or transactional checks.
- Regressions authored: CT S1→Bus reject; CT S1→Junction reject; CT/PT/CVT secondary-family→Junction reject; CT P1→Junction accept; DraftNetwork Core CT S1→Junction reject. Tests not executed.
- Status: source correction and regression source committed; static fetch-back pending, runtime/GUI acceptance pending.


### SLD-22 — Line/Cable branch replacement Core commit boundary (2026-12-17)
- Added a parameterized regression for Line and Cable covering the full authoring-to-commit path: original Draft Simple Wire → modeled Line/Cable with FROM/TO terminals → two Simple Wire leads → Commit Network.
- Acceptance assertions cover deterministic Core equipment identity, both endpoint relationships to the original Bus attachments, canonical SLD node and lead projections, removal of the replaced original wire, and project undo/redo.
- This is source-level regression coverage only. No test execution, GUI acceptance, load-flow or other electrical study verification is claimed.
- Commit: dc20ecd54db2262e350cd09d5929f7a36281a0ee. PR #1696 remains Draft.


### SLD-23 — Series branch terminal compatibility (2026-12-17)
- Core endpoint domain map now classifies Transformer FROM/TO and Breaker/Switch/Disconnector/Fuse from/to as primary power-path terminals, consistent with Line/Cable FROM/TO and CT/PT/CVT primary sides.
- This supports direct Line/Cable-to-Transformer and Line/Cable-to-switchgear Simple Wire topology. Measurement-secondary endpoints remain excluded; equipment terminal occupancy remains single-connection.
- Added parameterized source regressions for Line and Cable connections to Transformer and Breaker terminals and duplicate occupancy rejection.
- Code commit: 202519d5074aff458c815329f5f58ee27a3cee23. Regression commit: c9c9a9c8559851f91893c01d2eca3e29dc8e5f6b. Tests were not executed; GUI/electrical study acceptance remains outstanding.


### SLD-24 — Restored topology snapshot endpoint compatibility (2026-12-17)
- DraftNetwork commit diagnostics now apply the same canonical topology-pair compatibility rule to all captured/restored connection endpoint kinds. Junction endpoints no longer bypass measurement-secondary and terminal-domain validation.
- Added a regression simulating a restored graph containing CT S1→Core Junction and asserting the commit-boundary diagnostic rejects it. This complements the existing incremental-authoring and Core ConnectivityStore rejection coverage.
- Source correction and regression authored; tests not executed. No CI, imports, startup/runtime, GUI or numerical checks. Broader phase/conductor-domain pair coverage remains open; no claim is made that the complete equipment matrix is accepted.


### SLD-25 — Single-terminal power equipment endpoint domain (2026-12-17)
- Canonical single-terminal power families (Grid, Generator, Load, Shunt, Capacitor, Reactor, Solar, Battery, Motor, Synchronous Machine) now resolve to the primary electrical domain in Core EndpointCompatibility.
- Direct power-path Simple Wire pairs can therefore connect single-terminal equipment with Line/Cable, Transformer, switching equipment and other single-terminal power assets without a generic-vs-primary false rejection. Bus-mediated connections retain their existing shared-topology behavior.
- Added positive parameterized terminal-pair regressions and negative CT/PT/CVT measurement-secondary isolation regressions. Tests not executed.
- Scope limitation: this classifies terminal electrical domain only. It does not establish compatible phase sets, conductor ordering, voltage levels, neutral/earth return, ratings, or study readiness. Those remain separate compatibility and engineering checks.


### SLD-26 — Branch series topology and conductor-domain boundary (2026-12-17)
- Added positive regression for a distinct Line terminal joined to a Cable terminal in the primary power-path domain; added negative regression for joining FROM and TO terminals belonging to the same Line.
- Confirmed the current endpoint identity contract does not expose phase/conductor assignments. BranchConductorSystem has an explicit physical conductor inventory, including distinct phase, neutral, protective-earth, screen and pilot roles, but that information is not yet bound to each Simple Wire endpoint for cross-equipment compatibility.
- Phase/conductor mapping, neutral/PE/earth attachment and branch conductor ordering remain explicitly unverified and unimplemented at the Simple Wire boundary. Do not infer phase compatibility from the primary-domain classification. Tests not executed; no CI/runtime/GUI/numerical checks.


### SLD-27 — Exact physical-conductor identity at an SLD endpoint (2026-12-17)
- Added a Core phase-domain graph resolver requiring both the canonical TopologyEndpointReference and the stable conductor_id. This closes the identity lookup gap between equipment-scoped physical conductor inventory and terminal-specific phase-domain nodes.
- Resolution fails closed when the conductor identity is absent at the endpoint or when the same conductor ID is presented against a different equipment endpoint. Existing role-based resolution remains available for role-oriented consumers.
- This does not introduce automatic phase transposition, implicit neutral/PE/earth continuity, or conductor mapping for bundle-level Simple Wire persistence. Tests authored only; no tests or runtime checks run.


### SLD-28 — SLD editor source-integrity correction (2026-12-17)
- Fixed the malformed `_region_splitters` initialization in `ui/editors/sld/sld_editor.py`: the body/center/sidebar splitter map is now completed before signal connections are registered.
- The latest existing startup workflow identified this file as the first source-integrity failure and skipped application startup and all later runtime checks. This correction is source-only; it does not establish startup, Qt or functional acceptance.
- Commit: 6995056965f688afca8f85f9a15cdc396dca4410. No tests/imports/CI/workflows/runtime/GUI checks were run for this correction.


### SLD-29 — Phase-domain Busbar aggregate identity (2026-12-17)
- Added `BUSBAR_CONDUCTOR` as a distinct internal graph-node kind. `BUS_CONDUCTOR` remains the exact canonical SLD Bus attachment vertex and must retain a Bus attachment topology reference; the synthetic Busbar equipotential aggregate has Bus/conductor identity but no fabricated SLD endpoint.
- Updated branch, transformer, switchgear and single-terminal injection builders to use the aggregate kind for Busbar nodes. Added regression source covering phase A/B/C aggregation, exact attachment identity, and serialization/invalid endpoint rejection.
- This corrects the exact constructor invariant responsible for four failures in the previous phase-domain workflow (head `c6616c09a282767f4f277aba80c367642c0f13`). The regression source is authored only; no test execution or new CI result is claimed.
- Commits: `b6bea96f4256af065f1f7c60e380021615e4f293`, `a1e056327691eae98b7eb400f61bb31c1097c4c3`. Verification boundary: source fetch-back only.


### SOLVER-01 — Solver project-scope authority fixture contract (2026-12-17)
- Production wiring already binds the Application-owned orchestrator to the active `ProjectLifecycleService` project ID and activation generation; solver creation remains fail-closed without that binding. Measurement authorization additionally checks the exact current activation scope.
- Updated isolated orchestration regressions to bind an explicit test project scope for normal solver lifecycle scenarios. Added a negative case proving an unbound orchestrator cannot create a solver instance. Existing topology revision and active-project checks remain unchanged.
- No tests/imports/CI/workflows/runtime/GUI/numerical checks were run. The existing 23-failure workflow result is not represented as resolved pending an authorized future run.
- Commits: `c59bc81ac647dd19188d25eac015d0365f796cf5`, `978ba56c322090ce4a76cb4327508521eab037b1`.

### SOLVER-02 / STARTUP-01 / DRAFT-CORE-02 — 2026-12-17

- Startup correction: `StudyProjection` now imports the existing Application `StudyQueued` event. The event contract already existed; the failure was an omitted import.
- Solver provider test harnesses for generator, motor and load now bind a deterministic project-scope authority, including the generator Application-orchestrator regression. Production project authority and fail-closed behavior are unchanged.
- Draft/Core fixtures now use canonical draft Bus IDs, explicitly include draft Bus equipment for the presentation-layer round-trip, and preserve the exact selected wire connection/route/layer metadata in Line/Cable branch-replacement commands.
- Corrections are source-level only. No tests, imports, startup, CI, GUI or numerical checks were run locally. Workflow rerun/acceptance remains pending.
- PR #1696 remains Draft; no issue closure or merge is authorized.

### STARTUP-02 / DRAFT-CORE-03 — 2026-12-17

- Reports workspace startup correction: import `QHBoxLayout` from the centralized `ui.core.qt` boundary.
- Draft commit fixture correction: explicitly scope Bus endpoints to the active DraftNetwork when the Bus is itself a draft asset; Line/Cable replacement retains draft ownership for both original Bus endpoints.
- Commit-boundary assertions now inspect the canonical nested topology endpoint mapping instead of assuming root-level equipment identity fields.
- Source-level changes only; no local tests/imports/startup/CI/GUI/numerical checks run. New GitHub workflow verification is pending. PR #1696 remains Draft.

### SLD-22 / C-06 — Madhuri contribution reconciliation (2026-12-17)

- PR #1829 integrated: committed Bus-body reconnect uses exact Bus attachment snapping, checks returned Bus/attachment identity, and fails closed instead of falling back to global nearest-object snapping. Source: `ui/tools/select_tool.py`; regression source: `tests/ui/test_select_tool_reconnect.py`.
- PR #1830 integrated: Bus attachment Inspector projection now exposes exact draft and committed Simple Wire incidences, peer endpoint identity and integrity diagnostics. Selection continuity is mapped through commit, undo and redo. Source: `ui/projection/selection_projection_coordinator.py`; regression source: `tests/ui/test_selection_projection.py`; closeout evidence updated in `audit/SLD_CLOSEOUT_REGISTER.md`.
- The four code/test files and closeout register were reconciled against exact PR base blobs before transfer; no intervening #1696 changes were overwritten.
- Verification is source-level only. No tests/imports/startup/CI/runtime/GUI checks were run. Live Bus reconnect, Inspector, commit/undo/redo and save/reopen acceptance remain open.
- PR #1696 remains Draft; no main-branch merge or engineering acceptance is claimed.

### STUDY-RECON-01 — Madhuri Study contribution reconciliation (2026-12-17)

- PR #1795 queued Study lifecycle is present in the current branch: StudyQueued event, scheduler publication ordering, submission failure and cancellation lifecycle, queued projection, stale-result suppression and duplicate-run prevention.
- PR #1790 Study Case re-authoring is present: Application-owned update with active project/generation checks and identity preservation; StudyCaseUpdated projection refresh; controller read/update boundary; Inspector Edit/Save/Cancel; typed configuration restoration and fail-closed handling of advanced unsupported evidence.
- PR #1792 phase-domain Short-Circuit authoring is present: active-project conductor catalog, typed fault-leg construction, unique connection identity, finite impedance checks and explicit fault-leg UI authoring.
- No stale files were copied. The current branch contained these implementations already, so the three original PRs were closed as superseded after source-presence reconciliation.
- Verification is source-presence only. Tests, imports, solver runs, startup, GUI, runtime and CI were not executed. Persistence round-trip, queue/cancellation race behavior, fault-type engineering validation and full end-to-end acceptance remain pending.
- PR #1696 remains Draft; no main-branch merge or engineering acceptance is claimed.

### PROTECTION-RECON-01 — Madhuri Protection dependency evidence reconciliation (2026-12-17)

- PR #1787 functionality is already present in the current #1696 branch: persisted dependency diagnostics and evaluation status, registry/element dependency evidence capture, and archive projection fallback for fields that generic dataclass serialization preserves.
- Source locations: `core/application/protection_study.py` and `ui/projection/study_projection.py`.
- No stale files were copied; PR #1787 was closed as superseded after source-presence reconciliation.
- Verification is source-presence only. No tests, imports, Protection solver evaluation, archive round-trip, GUI, runtime or CI checks were run. Dependency freshness/completeness and archived evidence acceptance remain open.
- PR #1696 remains Draft; no main-branch merge or engineering acceptance is claimed.

### STARTUP-03 / DRAFT-CORE-04 — workflow-driven composition and commit ordering corrections (2026-12-17)

- Startup workflow root cause: ProtectionEditor did not realize Diagnostics/Status Regions unless widgets were passed during construction, while the composition root mounts the live widgets afterward. Corrected by always creating both Region frames with placeholders; later host composition replaces their contents. File: `ui/editors/protection/protection_editor.py`.
- Draft/Core workflow root cause: lexical draft identity ordering allowed Line/Cable creation before referenced draft Bus objects, so the canonical endpoint resolver rejected a not-yet-created Bus. Corrected deterministic Core identity allocation and command preparation ordering to place Bus equipment first, followed by stable draft identity order. File: `core/application/draft/handlers.py`.
- No resolver bypass or relaxation of required Region validation was introduced.
- Corrections are source committed only. No tests, imports, startup, runtime, GUI or CI were manually executed; fresh automated workflow results are required for confirmation.
- PR #1696 remains Draft; engineering acceptance and merge to main remain pending.

### STUDY-STANDARDS-RECON-02 — STD-018 reproducibility audit integration (2026-12-17)

- Integrated Madhuri PR #1805's consolidated `WORKBENCH_FACILITY_REGISTER.md` after verifying the target file exactly matched PR #1805's base blob.
- The register now records STD-018 transient-input manifest validation and remaining Study reproducibility gaps, alongside updated STD-015 provider provenance, STD-016 orchestration and STD-017 currentness/revision binding assessments.
- Audit-only: no product code changed. Canonical Study Case configuration fingerprint and resolved provider/backend/version/options provenance remain implementation gaps.
- No tests, imports, solver numerical runs, GUI, runtime or CI executed. #1696 remains Draft.

### STARTUP-04 / DRAFT-CORE-05 — canonical host forwarding and branch commit correction (2026-12-17)

- Startup root cause: `WorkspaceRealizer` requires `widget(editor_id)`; `ControlSurfaceHost` wrapped `EngineeringEditorHost` but did not forward that lookup. Added a thin forwarding method; canonical editor ownership remains in `EngineeringEditorHost`.
- Draft/Core root cause 1: `Branch` subclasses inherit generic `ElectricalObject.element_type`. `_resolve_equipment_by_id` now resolves the concrete class name only for that generic inherited type, matching Core `EndpointCompatibility` behavior while retaining exact equipment-type and Network identity checks.
- Draft/Core root cause 2: Draft Simple Wire route metadata may contain authored points only, while canonical `SLDRoute` requires explicit routing mode and ownership. The commit projection now fills only missing presentation fields with the SLDRoute defaults (`orthogonal`, `auto`) and preserves supplied fields and points. Route geometry remains presentation-only.
- Added Line/Cable commit regression assertions for canonical route metadata and authored bend preservation.
- Source changes committed and fetched back. No local tests/imports/startup/runtime/GUI/CI were manually run. Fresh automatic workflow results and engineering acceptance remain pending; PR #1696 remains Draft.


### WORKSPACE-PREF-01 — stale splitter preference normalization (2026-12-17)
- SLD editor preference application now normalizes persisted splitter extents against current child minimums. A positive stale extent is clamped to the current hard minimum; an explicit zero remains collapsed.
- This prevents old workspace geometry from aborting editor activation after layout/minimum-size changes or when a project is opened on a smaller display. Splitter identity, child count, type/range and non-empty-total validation remain enforced.
- Triggering evidence: #1696 head d5108dd9 startup workflow runtime engineering smoke failed while activating the SLD workspace because stored `center` splitter child 1 was below its current minimum extent.
- Source-only correction; no local tests/imports/startup/CI/runtime/GUI checks run. Automated verification pending. PR #1696 remains Draft.


### DRAFT-CORE-04 — Cable read-model optional-field contract (2026-12-17)
- Application `NetworkReadService` no longer treats every Cable field as mandatory. Required fields now match Core Cable's actual minimum construction contract; optional nameplate, thermal-limit and zero-sequence values remain absent when not configured.
- This prevents a valid minimum-data Cable branch from failing when its Core element is projected into an Application read model for Inspector and other consumers.
- Source-only correction; no tests/imports/runtime/GUI/CI checks run. Automated workflow pending; PR #1696 remains Draft.


### DRAFT-CORE-05 — branch projection identity assertion correction (2026-12-17)
- Corrected the Line/Cable commit regression to assert the canonical SLD presentation identity `sld-core-{core_id}` rather than querying the Core equipment ID directly. The draft commit projection creates the equipment symbol and two lead-wire connections under the established SLD identity scheme; undo/redo assertions now use that same identity.
- This is a regression expectation correction, not a production code change. No tests/imports/CI/runtime/GUI checks run; branch commit and live SLD acceptance remain pending.


### DRAFT-CORE-06 — canonical default SLD route projection (2026-12-17)
- Draft commit now fills the required `points` member with an empty array when a connection has no authored bends, alongside the existing routing_mode and ownership defaults. Authored route points/ownership are preserved. This closes the observed `SLDRoute.from_dict()` missing-field failure affecting ordinary draft wires and branch leads.
- Added a regression asserting the canonical default route projection. Source only; no local test or runtime execution performed. Automatic workflow verification pending.


### SLD-30 — Line/Cable deletion ownership and undo contract (2026-12-17)
- Added parameterized Line/Cable deletion regressions for both branch lead connections and the equipment symbol. Projection-owned leads are removed; engineer-owned route geometry remains as an ORPHANED presentation artifact; undo restores the branch node and the exact serialized lead-connection state. The regression invokes SLDService reconciliation with an Application Transaction, not the full Core command dispatch path.
- Tests authored only; no test/import/runtime execution. Full Core delete command, save/reopen, redo, and live SLD acceptance remain open.


### SLD-31 — Application-level Line/Cable deletion undo/redo (2026-12-17)
- Added parameterized tests that invoke `DeleteLineCommand` and `DeleteCableCommand` through the Application facade for auto-owned and engineer-owned routes. They assert Core branch removal, SLD symbol/lead removal or orphan retention, exactly one history entry, undo restoration of the same Core object and exact SLD snapshots, and redo deletion.
- This covers the Application delete transaction with a pre-existing committed branch projection; it does not exercise branch creation or save/reopen. Tests are authored only and were not run. Added the missing `Transaction` import required by the preceding SLD-30 direct reconciliation regression.


### SLD-BRANCH-CANONICAL-AUDIT-01 — branch creation audit boundary (2026-12-17)
- Added source regression assertions that direct connected Line/Cable creation passes the committed branch-presentation audit with canonical symbol/lead identities, and that an explicitly placed unconnected branch passes the valid symbol-only state. No tests executed; draft-commit/replacement/save-reopen interactive acceptance remains open.


### DRAFT-CORE-07 / SLD-BRANCH-CANONICAL-02 — draft commit identity (2026-12-17)
- Line/Cable entries in DraftNetwork commit result metadata now carry the canonical `sld-branch-{core_id}` presentation identity; non-branch equipment retains `sld-core-{core_id}`. Branch commit regression asserts the result metadata and persisted node use the same identity. Verification is source/fetch-back only; tests not executed.


### DRAFT-CORE-08 / SLD-BRANCH-ROUNDTRIP-01 — Line/Cable persistence traceability (2026-12-17)
- Added Line/Cable branch commit save/reopen regression coverage for Core branch identity, canonical SLD symbol identity, both FROM/TO lead IDs, Core connection bindings and authored route geometry/ownership. Source-only; tests remain unexecuted and interactive post-reopen selection/Inspector acceptance remains open.

- Extended the existing branch commit undo/redo regression to assert the Core branch identity, SLD branch symbol and both lead connections disappear together on undo, then return with the same deterministic identities and exact FROM/TO route geometry on redo.


### DRAFT-CORE-09 / SLD-BRANCH-ROLLBACK-01 — second-lead projection failure compensation (2026-12-17)
- Added parameterized Line/Cable Application commit regressions that inject a failure after the second SLD lead has been structurally inserted. The regression asserts reverse compensation removes both lead presentations and the branch symbol, removes Core branch/equipment/simple-wire mutations, restores the captured DraftNetwork snapshot, records no history entry, and leaves the command boundary CLEAN.
- This exercises a failure after mutation, not merely preflight rejection. Source-only; tests, imports, CI, runtime and GUI checks were not executed.


### SLD-26 / ELECTRICAL-DOMAIN-ISOLATION-01 — instrumentation signal boundary (2026-12-17)
- Classified RTD A/B/B1/B2/A1/A2 and thermocouple POSITIVE/NEGATIVE terminals as instrumentation-signal endpoints in the canonical Core endpoint-domain policy. Ordinary power Simple Wire validation now fails closed for these terminals against Bus, Junction, and other signal terminals; it continues to permit only primary power terminals and retains the distinct CT/PT/CVT measurement-secondary rejection.
- Added parameterized topology-pair regressions for each supported RTD/thermocouple terminal role and all three bypass surfaces. This preserves the V2 boundary between electrical power topology and the dedicated Signal/Measurement circuit contract.
- Source-only; tests, imports, CI, runtime and GUI checks were not executed.


### SLD-27 / PHASE-CONTINUITY-TRANSFORMER-BOUNDARY-01 — phase continuity and transformer winding isolation (2026-12-17)
- Hardened the Core phase-domain conductor graph: CONTINUITY requires identical physical conductor roles (phase, neutral, PE, shield, pilot, etc.); this pre-existing invariant now has direct regressions for A/B, A/N and B/PE mismatch.
- Added a transformer-specific invariant: two distinct terminal identities owned by the same Transformer cannot be joined by a galvanic CONTINUITY edge, even when both nodes carry the same phase label. HV/LV coupling remains the explicit transformer multiport responsibility; no conductor edge is inferred from shared A/B/C labels.
- Added regressions for rejected HV-to-LV continuity and for independent winding terminals without an explicit coupling edge. Existing explicit neutral grounding and earth-return connection kinds are unchanged; no earth path is inferred.
- Source-only; tests, imports, CI, runtime and GUI checks were not executed.


### SLD-28 — Transformer winding attachment identity
- Core phase-domain construction now rejects duplicate HV/LV winding names, cross-winding reuse of a Core terminal role, duplicate conductor roles, phase/neutral terminal aliasing, and reuse of one canonical Bus attachment slot by distinct transformer winding terminals.
- A/B/C conductors remain allowed on the same declared winding terminal; neutral grounding/earth-return edges remain conditional on an explicitly declared neutral terminal and declared impedances. HV/LV magnetic coupling remains separate from galvanic continuity.
- Source-level implementation is committed. Regression authoring and execution, solver acceptance and GUI acceptance remain outstanding; do not mark the transformer journey accepted.


### SLD-29 — Transformer winding attachment regressions
- Added regression coverage for conflicting HV/LV Bus-slot identity, valid multiphase attachment preservation, missing explicit neutral attachment, and declared neutral grounding/earth-return edges.
- Confirms intended distinction: terminal-to-Bus continuity is explicit per winding; HV/LV magnetic coupling is not replaced by galvanic continuity; neutral/earth paths exist only when explicitly declared.
- Source-only. Tests and runtime/solver/GUI acceptance remain outstanding.


### SLD-30 — Transformer multiport graph-port binding
- `PhaseDomainShortCircuitCase` now validates transformer multiport terminal labels against graph-node conductor roles and requires complete explicit HV/LV A/B/C inventories, optional explicit neutral ports, and distinct Core terminal roles for the two windings.
- This closes a bypass in which a caller could construct a typed solver case directly and provide a reciprocal/passive matrix whose unique labels did not correspond to the actual graph terminal inventory. `ShortCircuitPreparation` continues to rebuild and compare authoritative model-derived multiports.
- Added direct boundary regression source for valid mapping and malformed mapping rejection. No tests, imports, CI, runtime, numerical or GUI checks executed; solver acceptance remains open.


### DRAFT-CORE-04 — endpoint dependency ordering (2026-12-17)
- DraftNetwork commit now prepares all Core equipment commands first, derives dependencies from canonical resolved endpoint identities, and executes in deterministic topological order. This prevents a Line/Cable/Transformer endpoint owner from being created after the equipment that references it.
- Cyclic draft equipment dependencies fail before Core mutation with a DraftNetwork validation diagnostic. Existing branch replacement regression now asserts both draft Bus owners exist after commit.
- Selectively reconciled from Madhuri PR #1831 onto the current #1696 head; stale branch history was not merged. Source-only; no tests executed.


### SLD-31 / TRANSFORMER-NEUTRAL-EARTH-PATH-BOUNDARY-01 — 2026-12-17
- Hardened the public typed `PhaseDomainShortCircuitCase` transformer multiport binding: every declared HV/LV N port must be connected by an active explicit `GROUND_ELECTRODE` edge to a local `EARTH_NODE`, and that electrode node must reach an explicit `EARTH_REFERENCE` through active `EARTH_RETURN` edges. Missing/inactive electrode edges, isolated local earth nodes and absent/inactive return paths fail closed. No neutral or earth path is inferred and no transformer HV/LV galvanic continuity is introduced.
- Added source-only regressions for valid explicit grounding, missing electrode, missing return path and inactive grounding edges. Tests/imports/CI/runtime/numerical/GUI checks were not executed.


### SLD-32 / TRANSFORMER-EARTH-RETURN-PROVENANCE-01 — 2026-12-17
- Reconciled automatic Transformer multiport preparation with the direct typed-case neutral boundary. Neutral electrodes must be uniquely transformer-owned (`source_reference == transformer.id`); earth-return traversal now follows only active `EARTH_RETURN` edges carrying the exact `TRANSFORMER-EARTH-RETURN:{transformer_id}:{winding}` provenance. Generic bonds/continuity and another equipment/winding's earth-return edges cannot complete the path.
- Preserved construction-declared electrode and earth-return impedance equality checks in the Core-to-solver preparation path. Added direct boundary source regressions for unrelated electrode ownership and cross-winding return provenance.
- Tests/imports/CI/runtime/numerical/GUI checks were not executed; transformer numerical acceptance remains open.

### SLD-33 / TRANSFORMER-NEUTRAL-EARTH-RETURN-CURRENT-RECONCILIATION-01 — 2026-12-17
- Confirmed the explicit GROUND_ELECTRODE and EARTH_RETURN connection impedances are stamped by the canonical phase-domain admittance assembler from graph connection records; the transformer multiport terminal admittance is stamped separately. No second grounding/return impedance stamp was added.
- Added solver reconciliation for every transformer neutral: the multiport neutral terminal current must balance the transformer-owned electrode current, and each segment on the exact winding-provenance EARTH_RETURN path must carry the same signed series current to EARTH_REFERENCE.
- The path is fail-closed for missing/unresolved/ideal segments, cycles, branching, and current mismatch. Existing nodal KCL remains authoritative at each solved earth node; the local earth-node KCL includes the electrode and return segment currents.
- Added source-only regressions for a multi-segment equal-current return, segment-current mismatch, and branched path rejection. Multiple neutral windings are reconciled independently by transformer/winding provenance.
- Tests/imports/CI/runtime/numerical/GUI checks were not executed. Transformer numerical acceptance remains open.

### SLD-34 / TRANSFORMER-MULTI-NEUTRAL-EARTH-NETWORK-ISOLATION-01 — 2026-12-17
- Hardened typed transformer multiport validation so every declared neutral winding has its own distinct local EARTH_NODE; one winding cannot reuse another winding's local earth node.
- Each neutral's transformer/winding-owned EARTH_RETURN network is checked for foreign-provenance segments touching its reachable network. Cross-connected return networks cannot satisfy independent winding grounding requirements.
- Extended solver current reconciliation to reject foreign-provenance EARTH_RETURN segments attached anywhere along the winding's owned series path, in addition to existing path continuity/current equality checks.
- Added source-only regressions for valid independent dual-neutral networks, shared local earth-node rejection, cross-connected winding-return rejection, and foreign segments attached at an intermediate or local earth node.
- Tests/imports/CI/runtime/numerical/GUI checks were not executed. Electrical numerical acceptance remains open.

### 2026-12-17 / Protection and Study contribution integration (#1850–#1860)
- Protection sample journey: detached CT/PT/CVT samples and residual CT samples are checked against canonical reference-basis identity before relay input normalization.
- Protection coordination journey: timing-envelope evidence is accepted only at the exact resolved scenario current; conservative CTI includes maximum downstream breaker clearing.
- Transient Protection journey: relay current traces preserve the already-declared pickup basis and cannot be ratio-scaled twice; 51N still requires explicit neutral CT/CBCT provenance and positive CT ratio.
- Protection reporting journey: CSV exposes coordination-grade CTI/evidence and addressable RelayInput evidence with presented and sample provenance.
- Study lifecycle journey: terminal Study events refresh durable archive/integrity projection; ProjectClosed clears project-scoped archive rows and verification.
- Source regressions added/extended; no tests/imports/CI/workflows/runtime/GUI/numerical checks executed. Integrated into #1696 foundation branch only; main remains untouched.

### 2026-12-17 / Follow-up contribution reconciliation (#1861, #1863)
- Transient Protection: expanded the pickup-basis regression source to cover missing 51N neutral/CBCT provenance and unsupported function-code rejection in addition to no-double-scaling, valid 51N ratio, and ANSI 51 preservation.
- Study archive: recorded the project-activation matching and terminal-event archive/integrity refresh disposition from the traceability-only follow-up; no duplicate source change was necessary.
- Source-only. No tests/imports/CI/workflows/runtime/GUI/numerical checks executed.


### Follow-on discipline evidence — SLD-35 transformer earth-return result reporting (2026-12-17)

- Short-circuit result model now carries immutable, winding-specific transformer grounding and earth-return reconciliation evidence.
- Each winding result identifies its neutral terminal and local earth node; electrode and return-segment records expose connection identity, source provenance, impedance, signed current and voltage drop. Impedance-derived voltage drops and voltage/current reconciliation residuals remain separately visible.
- Study CSV adds addressable transformer earth-return, grounding-electrode and earth-return-segment records; JSON preserves the nested result evidence.
- Status: implementation source is present on the #1696 foundation branch. Regression execution, numerical validation and export-consumer acceptance remain open. No tests/imports/CI/workflows/runtime/GUI/numerical checks executed. This is follow-on electrical study/reporting work, not SLD GUI acceptance; PR #1696 remains Draft.

### Follow-on engineering reporting — SLD-36 transformer earth-return Study presentation (2026-12-17)
- Application live and archived Study read models expose winding-keyed earth-return evidence as immutable read-only data while preserving the canonical solver result as the engineering authority.
- Short-Circuit Study detail presentation renders winding identity, neutral/local-earth identity, grounding electrode and each owned return segment, with source references, impedances, signed currents, voltage drops, voltage/impedance-drop residuals, winding current residuals, local earth-node KCL evidence and tolerance.
- Protection scenario CSV preserves nested short-circuit earth-return evidence as addressable winding/electrode/segment records. Source-only regressions cover live and archived access, detail lines and CSV record types; they have not been executed.
- Runtime, numerical, GUI and export-consumer acceptance remain open. No tests/imports/CI/workflows/runtime/GUI/numerical checks executed. PR #1696 remains Draft; main is untouched.

### Follow-on engineering reporting — SLD-37 archived transformer earth-return comparison (2026-12-17)
- Archive comparison now carries winding-specific earth-return comparison records and exposes engineering deltas only when both runs have reconciled records with identical physical winding, neutral/local-earth, electrode and ordered return-segment provenance/impedance bases.
- Comparable output includes electrode current/voltage-drop, total return voltage-drop and per-segment current/voltage-drop deltas (RIGHT - LEFT). Basis mismatch, missing winding records or unreconciled evidence suppress numerical deltas while retaining both source records, residuals and local earth-node KCL evidence.
- Added an Application-owned versioned JSON report export for two verified archived executions and comparison projection details. Source-only regressions cover matching and mismatch cases plus report payload; tests are unexecuted.
- No tests/imports/CI/workflows/runtime/GUI/numerical checks executed. Numerical, archive-consumer and GUI acceptance remain open. PR #1696 remains Draft; main is untouched.

- SLD-37 follow-up: comparison deltas are suppressed unless both Study executions are eligible, in addition to exact reconciled winding/electrode/return basis matching; source evidence and residuals remain visible. Added unexecuted source regression.

### SLD-38 — Transformer earth-return comparison report (2026-12-18)
- Archive comparison presentation is now winding-grouped and side-explicit: reference/left and candidate/right electrode and return-segment evidence are displayed beneath each transformer winding.
- Added archived CSV report export with execution/revision/integrity metadata, winding comparison status, electrode provenance/impedance/current/voltage-drop, return-segment identity/endpoints/provenance/impedance/current/voltage-drop, reconciliation residuals, local earth-node KCL evidence and only the deltas permitted by SLD-37's comparison basis gates.
- CSV preserves full evidence JSON alongside tabular fields. Mismatched or missing evidence remains labelled and no missing delta is represented as zero. Source-only regression coverage added; unexecuted.
- No tests/imports/CI/workflows/runtime/GUI/numerical checks executed. PR #1696 remains Draft; main is untouched.


### SLD-39 — Transformer earth-return structural comparison (2026-12-18)
- Archive comparison now separates winding identity, grounding-electrode configuration, return-path topology and return-path provenance/impedance configuration from operating-point values.
- Structural differences are explicit in the comparison read model and CSV winding summary; operating deltas are emitted only when executions are eligible, winding evidence is reconciled, and all physical/configuration signatures are identical.
- Projection presents structural status/flags separately from RIGHT-minus-LEFT operating deltas while retaining both sides' evidence, residuals and earth-node KCL.
- Source-only regression coverage added for electrode source/impedance changes, return topology changes, return impedance changes and operating changes on an unchanged basis. Tests are unexecuted; no numerical, runtime or GUI acceptance is claimed.


### SLD-40 — Stable transformer winding matching and evidence completeness (2026-12-18)
- Comparison now matches unique, complete transformer winding identities across archive snapshots independently of the mapping key used to store each winding record.
- One-sided evidence is explicitly classified as WINDING_ADDED or WINDING_REMOVED and retains the available side's full physical evidence; no numerical delta is generated for a one-sided winding.
- A reused archive key whose transformer/winding/neutral/earth identity changes is classified as WINDING_IDENTITY_CHANGED and cannot produce operating-point deltas.
- Left/right storage keys are exposed for audit traceability. Duplicate physical identities remain unmatched rather than being paired by traversal order.
- Added source-only regression cases for storage-key rename, winding addition/removal and physical identity drift. Tests remain unexecuted; runtime, numerical and GUI acceptance are not claimed.


### SLD-41 — Archive comparison completeness
- Traceability now distinguishes physically matched winding records, diagnostic archive-key pairing after physical identity drift, one-sided additions/removals and duplicate-identity ambiguity.
- JSON, CSV and Study projection retain the same evidence disposition and archive-key provenance; ambiguous/one-sided records remain non-comparable and produce no numeric deltas.
- Regression source covers mixed one-sided and ambiguous archive evidence. Execution and GUI acceptance remain pending; no tests/imports/CI/runtime/numerical checks executed.


### SLD-42 — Electrical connection and insertion reconciliation
- Added a consolidated connection/insertion matrix covering Bus-Bus, Bus-to-primary-terminal, primary-terminal pairs, series switching/transformer/CT insertion, PT/CVT shunt attachment, Line/Cable branch endpoints, measurement-secondary isolation and explicit grounding/earth-return paths.
- Matrix distinguishes direct Simple Wire topology from equipment insertion, branch asset creation and phase-domain grounding; no implicit transformer winding coupling, CT secondary wire, PT/CVT secondary wire or equipotential earth path is authorized.
- Added source-only role/domain regressions for Breaker, Disconnector, Transformer, CT, PT, CVT, Line and Cable, including secondary-domain rejection.
- Functional completeness remains pending for each pairwise electrical combination and GUI engineer journey. No tests/imports/CI/runtime/GUI/numerical checks executed.


### SLD-42 follow-up — Core connection matrix API
- Added immutable Core API `EndpointCompatibility.connection_matrix()` as a read-only projection of the same terminal-domain policy used by Core Simple Wire validation, including Bus/primary/secondary/signal admissibility and explicit grounding edge rules.
- Added source-only assertions that the public Core matrix is immutable and exposes the relevant Breaker, Disconnector, Transformer, CT, PT, CVT, Line, Cable and grounding contracts.


### SLD-43 — Connection editing and reconnection
- Existing committed and DraftNetwork reconnect flows retain canonical connection identity, replace only the selected endpoint through Application commands, resolve exact terminal/Bus attachment snaps, reject stale project/document/activation snapshots and preserve the opposite endpoint and authored route.
- Node deletion no longer implicitly cascades engineer-owned SLD connections. Controller selection deletion emits explicit connection-removal children before node removal; Application batch preflight requires dependency closure. Core-backed wires continue through Core/Application deletion commands.
- Source-only regressions cover implicit-cascade rejection and omitted attached-connection rejection. Route preview/commit, rollback, deletion and reconnect still require the complete interactive GUI acceptance pass.

### SLD-44 — Persistence completeness and identity
- Existing package tests cover Core equipment and terminal ownership, SLD node/equipment references, terminal endpoint references, symbol transforms, engineer route geometry, layers and repeated package cycles.
- Replaced-document and ProjectLoaded reconciliation now reset transient local-view dirty state. Persistent modified state is preserved on the document and remains governed by DocumentManager.
- Added source-only regressions for document replacement/switch dirty-baseline behavior and repeated save/reopen endpoint/route identity. Test execution and full project lifecycle acceptance remain pending.

### SLD-45 — Workbench integration
- SLD composition root now requires populated Tool Shelf, Explorer, Canvas, Inspector and Diagnostics regions before workspace activation.
- Canonical tool routing, canvas/controller composition, Application-backed Inspector projection and Messages diagnostic navigation remain integrated without parallel registries or mutation paths.
- Added source-only region population coverage. Live layout, visual ergonomics, persistent project/revision/save chrome, command/equipment search and accessibility acceptance remain open.


### SLD-43 follow-up — committed reconnect route and rollback
- Added Application-level source regressions for source and target endpoint replacement, preserving the unaffected endpoint, canonical connection identity, route bends/mode/ownership, and undo/redo.
- Added failure injection at SLD companion reconciliation to require Core endpoint rollback, unchanged SLD route/identity and no history entry.
- Existing UI reconnect tests cover exact Bus/terminal snap resolution and fail-closed ambiguous hits. Full interactive preview/commit acceptance remains open.


### SLD-42 follow-up — pairwise Bus topology journeys
- Engineer Journey source coverage now includes Bus–Breaker–Bus, Bus–Disconnector–Bus and Bus–Transformer–Bus series insertion; Bus–Line–Bus and Bus–Cable–Bus branch replacement; and first/middle/last route-segment insertion geometry.
- Each Application journey asserts canonical Core topology and persistent SLD companion identities, including undo/redo source expectations. These tests are authored but not executed.
- Remaining gaps include reverse endpoint permutations, multi-phase and multi-device feeders, CT first/middle/last insertion, complete PT/CVT shunt and secondary instrumentation circuits, explicit grounding/bonding variants, persistence round-trip and interactive GUI acceptance.


### SLD-42 follow-up — explicit Bus conductor inventory and route positions
- Bus–Breaker–Bus and Bus–Disconnector–Bus source journeys now register explicit A/B/C phase-domain conductor nodes for each exact Bus attachment before insertion. The tests do not infer conductor construction from Bus IDs or Simple Wire edges.
- Breaker, Disconnector and Transformer insertion journeys are parameterized across first, middle and last route segments. They assert Core endpoint binding, two replacement Simple Wires, SLD node/connection identities and undo/redo source behavior.
- These are authored source regressions only; test execution and live GUI/electrical acceptance remain pending.


### SLD-42 production correction — explicit Bus attachment node reuse
- Corrected the phase-domain graph builder to reuse explicit Bus attachment conductor nodes by canonical Bus ID, attachment ID and conductor role when branch paths are derived. This prevents duplicate phase-domain vertices for the same physical Bus attachment.
- Conflicting explicit nodes for one attachment/role fail closed. Added source-only graph-builder regressions for reuse and duplicate rejection.
- Tests remain unexecuted; no imports, CI/workflows, runtime, GUI or numerical checks performed.


### SLD-43 follow-up — complete deletion and reconnect persistence source coverage
- Fixed selection-batch mutation classification so every typed `model.delete_*` command advances the Core topology revision fence; CT/PT/CVT, Line/Cable, switching equipment, machines and auxiliary equipment are no longer omitted by a hard-coded delete-type subset.
- Generic SLD element reconciliation now applies to every deleted Core equipment identity. Line/Cable continue through their specialized branch connection/lead cleanup path.
- Added a parameterized regression for all supported typed equipment deletion capabilities and a save → close → reopen regression after committed-wire reconnection, preserving Core endpoint identities, SLD companion identity and engineer route metadata.
- Tests remain unexecuted; interactive canvas, Inspector/Explorer/Diagnostics and GUI acceptance remain open.


### SLD-43 follow-up — protection runtime and freshness on equipment deletion
- Selection deletion now recomposes the Protection runtime transactionally when CT, PT, CVT or Relay is deleted. A missing/stale active channel or incompatible protection configuration fails the batch before commit rather than leaving a stale runtime.
- Undo/redo of a selection batch re-evaluates its child command types and recomposes Protection runtime after restoring or reapplying CT/PT/CVT/Relay state.
- RevisionService advances model revision for every Core delete, topology revision only for conductive-topology changes, instrumentation freshness for CT/PT/CVT deletion, and protection-equipment freshness for Relay deletion.
- Added source regressions for all registered delete capabilities, distinct topology/model classification, freshness-domain updates and Protection runtime history reconciliation. Tests remain unexecuted.


### SLD-43 reconnect UI correction — committed Bus attachment preview (2026-12-18)
- The Select tool's committed Simple Wire reconnect preview now validates both Core terminal and Bus attachment targets using the matching canonical `TopologyEndpointReference` constructor. This aligns preview eligibility with the existing commit path, which already accepts both endpoint kinds.
- Draft reconnect remains scoped to `DraftEndpointReference`; ambiguous terminal hits and unsupported endpoint identities remain fail-closed.
- Source correction committed on the #1696 foundation branch. Undo/redo and save/close/reopen source coverage exists in the register above, but remains unexecuted. Interactive reconnect acceptance is still pending.


### SLD series insertion preview correction — terminal-anchor route fidelity (2026-12-18)
- The live ElectricalInsertionTool preview now splits the selected route at the actual transformed input/output terminal anchors, matching SLDService's committed route split. The symbol centre is excluded from both conductor polylines.
- First/middle/last segment selection and stale-route/anchor validation remain Application/SLDService responsibilities; the preview is presentation-only and cannot authorize a topology mutation.
- Source correction committed on the #1696 foundation branch. Interactive CT first/middle/last acceptance and save/reopen remain pending; no tests were executed.


### SLD-42 multiple-instrument feeder — persistent insertion lineage (2026-12-18)
- Sequential series insertion into either replacement lead now preserves an ordered `insertion_lineage`, stable `insertion_root_connection_id`, and derived `insertion_depth` on both replacement SLD connections.
- Each inserted equipment node records the same lineage snapshot; `insertion_parent_connection_id` remains the immediate parent so local transaction/undo reconciliation is not replaced by root-level metadata.
- Legacy connections without lineage metadata begin a lineage from the recorded parent when available, otherwise from the selected connection. Malformed persisted lineage fails closed before SLD mutation.
- This closes the source-level provenance gap for multi-instrument feeder chains. Multiple CT/PT/CVT electrical insertion, undo/redo and save/reopen acceptance remains pending; no tests were executed.


### SLD-43 stacked CT/PT/CVT primary lead — prevent false parallel topology (2026-12-18)
- Reconciled the Core/Application endpoint contract: a terminal EndpointReference currently resolves to its attached Bus, and physical terminal attachment is Bus-oriented. A second insertion into an existing instrument primary lead therefore cannot safely reuse the current connect-terminal path; it risks collapsing both new primary terminals onto one Bus.
- Added a fail-closed preflight (`MULTI_INSTRUMENT_SERIES_NODE_UNSUPPORTED`) for CT/PT/CVT primary terminal endpoints before any terminal mutation or original connection removal.
- Stacked instrument insertion remains NOT IMPLEMENTED. Required next Core boundary: explicit intermediate series-node identity and topology traversal/attachment semantics, with persistence and undo/redo support. Do not report multi-instrument feeder insertion as complete based on lineage metadata alone.
- Source-only correction; no tests were run.

### SLD-43 Core topology guard — collapsed primary instrument rejection (2026-12-18)
- Core `TopologyManager` now validates the in-service CT (P1/P2), PT (primary_a/primary_b) and CVT (H1/H2) primary terminal pair after resolving their physical Bus boundaries.
- A fully resolved pair that lands on the same Bus is rejected during topology rebuild. This prevents malformed/imported topology from silently treating a primary series instrument as a same-Bus zero-length path and bypassing its impedance.
- This is defensive validation, not intermediate series-node support. Stacked CT/PT/CVT insertion remains NOT IMPLEMENTED; the Application fail-closed guard remains until distinct internal series-node identity, attachment, traversal, persistence and history semantics are delivered.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI or numerical checks executed.

### SLD-44 In-service instrument primary attachment completeness (2026-12-18)
- Core topology rebuild now rejects an in-service CT/PT/CVT if either canonical primary terminal is unresolved or resolves outside the active Bus set. It also retains same-Bus primary-pair rejection.
- This prevents incomplete primary boundaries from being accepted during topology reconstruction. It is a defensive validation boundary, not stacked CT/PT/CVT insertion support.
- Stacked series insertion remains NOT IMPLEMENTED pending a distinct Core electrical-node identity, terminal attachment/incidence semantics, traversal and solver projection, persistence, deletion and undo/redo.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI or numerical checks executed.

### SLD-45 Core intermediate physical-conductor node primitive (2026-12-18)
- Added the explicit INTERMEDIATE_CONDUCTOR node kind to the phase-domain conductor graph. It has physical conductor identity/role but cannot claim a Bus, equipment terminal, or SLD endpoint identity. Existing explicit PhaseDomainConnection records provide its incident conductor relationships and impedance.
- This creates a Core-owned representation for a non-Bus electrical intermediate node without reusing Junction as an electrical model or creating an ElectricalObject masquerading as a node.
- Status: PRIMITIVE IMPLEMENTED; series-instrument incidence/cardinality, endpoint-to-node attachment mapping, CT/PT/CVT builder integration, topology/solver projection, transactional insertion, deletion dependencies, save/reopen and undo/redo remain NOT IMPLEMENTED / NOT ACCEPTED. The Application fail-closed guard remains.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI or numerical checks executed.


### SLD-46 CT/PT/CVT Network membership invalidates topology (2026-12-18)
- Network membership changes for CurrentTransformer, PotentialTransformer and CapacitiveVoltageTransformer now invalidate the derived topology snapshot on both add and remove.
- This ensures topology rebuild observes current in-service instrument membership and applies the existing primary-pair completeness/same-Bus safeguards rather than leaving a stale snapshot after instrumentation lifecycle changes.
- This is lifecycle invalidation only. Intermediate series-node identity, stacked insertion, solver projection, save/reopen and undo/redo acceptance remain outstanding. Application fail-closed guard remains active.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-47 Intermediate conductor incidence validation (2026-12-18)
- The phase-domain graph now requires every INTERMEDIATE_CONDUCTOR node to have exactly two active CONTINUITY incidences and forbids conductor-role changes across the split point.
- Dangling, branched, inactive-only and non-continuity intermediate nodes fail closed during immutable graph construction.
- This is not yet CT/PT/CVT series insertion support. Instrument terminal mapping, path traversal, solver projection, persistence lifecycle, undo/redo and save/reopen acceptance remain outstanding. Application stacked-instrument guard remains active.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-48 Phase-domain malformed-endpoint validation boundary (2026-12-18)
- Added an endpoint-identity preflight before intermediate-conductor incidence traversal. A connection referencing a missing node is rejected through the graph's explicit ValueError boundary, including when the other endpoint is an INTERMEDIATE_CONDUCTOR.
- This is validation error-path hardening only; it does not connect instrument terminals, create solver projection, or enable stacked CT/PT/CVT insertion.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-48 Prevent silent instrumentation bypass in phase-domain graph (2026-12-18)
- Phase-domain graph construction now fails closed when any in-service CT, PT or CVT is present because explicit primary-terminal/conductor projection is not implemented yet.
- This prevents downstream phase-domain consumers from receiving an apparently valid graph that silently omits an instrument's primary path.
- CT/PT/CVT conductor-node mapping, solver projection, persistence, stacked insertion and engineer-journey acceptance remain outstanding. This guard is not a substitute for that implementation.
- Source-only correction; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-49 Canonical CT/PT/CVT primary-path topology projection (2026-12-18)
- Added immutable `InstrumentPrimaryPath` records to `TopologySnapshot`, preserving instrument ID/type, canonical primary terminal roles, resolved Bus IDs, and the exact nullable SLD Bus-attachment slot identities for both primary terminals.
- Topology rebuild now emits one deterministic primary-path record for each in-service CT, PT and CVT. It also projects each validated primary boundary into Bus adjacency; CT/PT/CVT secondary terminals remain excluded.
- Short-Circuit supplied-snapshot validation now compares the instrument-primary path records against the captured Network snapshot, preventing stale or substituted path metadata from passing the existing content check.
- The record is topology provenance only. It does not create an intermediate conductor node, assign primary impedance, or provide a phase-domain/sequence solver stamp. Stacked instrumentation, PT/CVT earth/neutral conductor projection, persistence round-trip and numerical acceptance remain outstanding.
- Source-only correction. No tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-50 Separate CT series topology from PT/CVT shunt measurement paths (2026-12-18)
- Corrected Core Bus-adjacency projection: only the CT primary P1/P2 path is a series conductive boundary and contributes to Bus reachability adjacency.
- PT primary_a/primary_b and CVT H1/H2 remain explicit instrument-primary paths in TopologySnapshot, but are classified as SHUNT measurement branches and are not used to connect their two Buses as galvanically continuous. This prevents a voltage-measurement branch from falsely joining phase and neutral (or other measured nodes) in the conductive topology graph.
- Canonical primary-terminal ownership, active-Bus attachment and distinct-attachment validation remain enforced for all three instrument types. The snapshot exposes the derived SERIES/SHUNT classification from equipment type.
- Phase-domain conductor projection and numerical PT/CVT shunt primitives remain unimplemented; the existing fail-closed phase-domain guard remains active. No impedance, earth path, neutral path or solver equivalent is inferred.
- Source-only correction. No tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-51 Fail closed on unstamped CT/PT/CVT sequence paths (2026-12-18)
- SequenceNetworkPreparation now checks the canonical TopologySnapshot instrument_primary_paths before assembling sequence matrices.
- If any active CT, PT or CVT primary path is present, preparation raises a descriptive ValueError listing the instrument type and ID. This prevents a sequence study from silently omitting CT primary series behavior or PT/CVT primary measurement-shunt behavior.
- No sequence impedance, magnetizing branch, grounding return, or equivalent is inferred from nameplate ratio/burden data. Sequence study support remains unavailable for networks containing active instrument-primary paths until explicit sequence equivalents and conductor/grounding mappings are implemented.
- Source-only correction. No tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### Protection Study scenario measurement evidence — Madhuri PR #278 reconciliation (2026-12-18)
- The authoritative workbench branch already retains detached immutable measurement samples per Protection fault scenario, validates scenario identity and unique binding IDs, and attaches immutable evidence describing the validated snapshots presented to each relay input.
- Evidence includes source bindings/channels/instruments, quantities, phase or sequence, sample values/units, sample provenance, presented value/provenance, reference basis and project/activation/topology provenance. It is explicitly not proof of causal relay reads.
- Detailed Results and Study Reports support both live dataclass results and detached archived dataclass mappings, including explicit absence indicators for scenarios with no calculated samples or relay decisions. Historical values are read from the archive payload, not reconstructed from current live channels.
- Madhuri PR #278 was reconciled path-by-path; its source behavior was already present in the target branch, so no duplicate patch or divergent-branch merge was applied. Archive export and interactive live/archive acceptance remain pending.
- No tests, imports, CI/workflows, runtime or GUI checks executed.


### Madhuri contribution reconciliation — SLD history, persistence, transient read model and Protection phase binding (2026-12-18)
- SLD history fallback from a headless Application composition to its bound SLDService document, optional symbol-standard-reference serialization normalization, absent optional transient telemetry handling, DraftNetwork runtime revision/snapshot identity, and Protection CT phase-to-channel isolation were compared against the current foundation branch.
- The relevant production behavior is already present on the target branch. In particular, Protection CT binding phase is checked against canonical MeasurementChannel phase, and the target also retains explicit PT/CVT voltage-phase validation. The optional telemetry implementation uses explicit source-presence checks rather than relying only on truthiness.
- No duplicate source changes or broad stale-branch merges were applied. PR #262's additional change is test-only; PRs #265–#267 are test-fixture-only and deferred under the current no-tests instruction. PRs #276–#277 are backlog-register-only. PR #231 is superseded by the later authoritative-root synchronization on Madhuri main.
- PR #257 and #232 contain broad stale-base histories (100 and 88 changed paths respectively); only their specific contracts were reconciled against the newer target source. No claim is made that every fork-only path in those branches was integrated.
- Source-level reconciliation only. SLD history behavior, persistence round trips, transient rendering and Protection scenario acceptance remain unverified here; no tests, imports, CI/workflows, runtime, GUI or numerical checks executed.


### SLD-52 Sequence preparation snapshot identity and content fence
- SequenceNetworkPreparation accepts a supplied TopologySnapshot only when the captured Network is topology-clean and the supplied snapshot matches its current canonical snapshot by project ID, activation generation, topology revision, Bus IDs/adjacency, equipment attachments, conductive edges, instrument primary paths and islands.
- The same validation runs after an internally requested topology rebuild. This prevents stale/foreign snapshots from hiding active CT/PT/CVT paths and bypassing SLD-51's fail-closed sequence-equivalent guard.
- Active CT/PT/CVT sequence equivalents remain unsupported; no impedance or grounding assumptions are introduced. Verification remains source-only; no tests, imports, CI/workflows, runtime, GUI or numerical checks executed.


### SLD-53 Phase-domain projection canonical snapshot fence
- The SLD phase-domain conductor builder and direct single-terminal equipment conductor projection now require a topology-clean Network and exact agreement with its canonical TopologySnapshot, including project/activation/revision provenance and all topology content fields.
- This closes stale/foreign snapshot injection at both public projection entry points. Existing active CT/PT/CVT refusal remains in place pending explicit instrument conductor mappings and solver stamps.
- No tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.


### SLD-54 Atomic intermediate-conductor subgraph lifecycle
- Core Network now accepts complete phase-domain node/connection subgraphs atomically. Intermediate conductor nodes can be introduced together with their two same-role continuity segments, satisfying the existing exact-two-incidence invariant without exposing an invalid intermediate aggregate state.
- The operation validates all candidate graph references and ownership before mutation and invalidates topology once. It does not yet replace the Bus-oriented Terminal endpoint contract or implement CT primary solver projection.
- No tests, imports, CI/workflows, runtime, GUI, persistence round-trip or numerical checks executed.

### SLD-56 — Instrument primary attachment-component provenance (2026-12-18)
- Core TopologySnapshot now retains each CT/PT/CVT primary terminal's complete connected TopologyEndpointReference component, not only its resolved Bus ID and optional Bus attachment slot. Junction IDs and peer terminal/Bus-attachment endpoint identities therefore remain visible in the immutable instrument-primary snapshot.
- The component is intentionally represented as a deterministic undirected endpoint set; no ordered conductor route, electrical impedance, grounding return, or solver equivalent is inferred. Existing sequence and phase-domain fail-closed guards remain in force.
- Structural fingerprint schema is version 3 and includes both primary attachment components. Save/reopen of the underlying Junction/Simple Wire graph remains handled by the existing Network serializer; this new derived snapshot metadata is rebuilt from that graph rather than persisted as a second authority.
- Source-level implementation only. CT first/middle/last insertion, stacked-instrument internal-node mapping, PT/CVT conductor projection, numerical study equivalents, deletion/undo/redo, and GUI acceptance remain open. No tests, imports, CI/workflows, runtime, GUI, persistence round-trip, or numerical checks executed.

### SLD-57 — Instrument attachment snapshot consistency fence (2026-12-18)
- InstrumentPrimaryPath now validates that each primary-terminal connected component contains no more than one Bus attachment vertex and that any retained Bus endpoint exactly matches the resolved Bus ID and attachment slot. A non-null attachment slot cannot be declared unless its canonical Bus endpoint is retained in that component.
- Direct physical Terminal.endpoint-to-Bus attachments remain supported when no explicit SLD Bus-attachment slot exists. Junction and peer-terminal identities remain preserved without inferring ordered route, conductor identity, impedance, grounding return, or study equivalents.
- Source-level validation only. Stacked CT series insertion, explicit CT/PT/CVT conductor projection, persistence round-trip, delete/undo/redo, and GUI acceptance remain open. No tests, imports, CI/workflows, runtime, GUI, persistence round-trip, or numerical checks executed.

### SLD-58 — Intermediate CT series-component topology projection (2026-12-18)
- In-service CT primary terminals now resolve against canonical Simple Wire/Junction connected components rather than requiring each side to resolve immediately to a Bus. CT paths join those component identities as series edges; adjacent CTs can share an intermediate conductor component. The connected Bus set is projected into legacy Bus adjacency and island membership.
- CT snapshot records permit a null Bus ID on an intermediate endpoint and retain the full component including the canonical instrument terminal anchor. PT/CVT shunt branches remain Bus-resolved and do not join phase/neutral Bus adjacency. Fingerprint schema is v4.
- This is not yet an ordered conductor route or phase-domain graph. No CT primary impedance/solver equivalent has been added. Existing sequence and phase-domain preparation guards remain active and continue to reject unsupported instrument study projections. The Application stacked-CT insertion guard remains active pending complete insertion/history/persistence support.
- Source-level only; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip, or numerical checks executed.


### CT transient model contribution — selective source integration (2026-12-18)
- Integrated the standalone Core core/measurement/ct_saturation.py module from PR #1652: typed engineer-configured CT excitation points/model, timestamped primary samples, immutable secondary waveform results, revision-controlled in-memory manager, and backward-Euler nonlinear flux-linkage engine.
- This is a separate CT secondary transient/saturation model. It does not supply CT primary series impedance, conductor-role mapping, phase-domain topology projection, or solve the SLD-58 stacked-CT topology gap. No accuracy-class or manufacturer data is inferred; engineers must provide excitation and secondary-circuit parameters.
- Still outstanding: Application command/undo and project activation lifecycle, .gridforge persistence, Inspector authoring, study/relay integration, numerical reference validation, and full SLD insertion/persistence acceptance. Existing sequence/phase-domain guards and stacked-CT insertion guard remain active.
- Selective source integration only; no tests, imports, CI/workflows, runtime, GUI, persistence round-trip, or numerical checks executed.


### CT transient model — reversible configuration snapshot primitive (2026-12-18)
- Added CTTransientModelManager.restore_models(expected_current, replacement) as an atomic compare-and-swap boundary over the complete immutable configuration set.
- Type/identity validation occurs before mutation; the manager lock protects the full expected-state comparison and replacement. A stale expected snapshot is rejected rather than overwriting newer model configuration. Forward configure() revision sequencing is unchanged.
- This is a Core manager primitive for later Application transaction compensation and undo/redo integration, not an Application command or project-persistence implementation.
- Project activation identity/generation fencing, command registration, canonical .gridforge serialization/deserialization, Inspector authoring, and study/relay integration remain outstanding. No tests, imports, CI/workflows, runtime, GUI, numerical checks, or persistence round-trip executed.


### CT transient model — canonical project serialization boundary (2026-12-18)
- Extended the canonical project data contract with `ct_transient_models`, including `LoadedProject` state, deterministic serialization of typed engineer-authored model parameters/excitation points, strict deserialization, duplicate-identity rejection, and legacy migration to an explicit empty collection.
- Transient sample streams and simulation results are not persisted; only authored model configuration is included.
- The Application save/load callbacks are not yet wired to a project-scoped manager, and command/undo, activation fencing, Inspector authoring and study/relay integration remain outstanding. Therefore this is not yet end-to-end save/reopen acceptance.
- Source-level change only; no tests, imports, CI/workflows, runtime, GUI, numerical checks or persistence round-trip executed.


### CT transient model — project lifecycle wiring (2026-12-18)
- The composition root owns and exposes a project-scoped `CTTransientModelManager`. Activation loads the canonical `LoadedProject.ct_transient_models` collection, project close clears it, and lifecycle compensation restores the previous immutable snapshot and scope after a failed transition.
- Save is fenced by active project ID and activation generation and supplies the manager's immutable configuration export to `ProjectPersistenceService`.
- Application command/undo ownership, Inspector authoring, study/relay integration, and actual save/reopen acceptance remain open. Direct manager mutation is not yet routed through the command journal.
- Source-only; no tests, imports, CI/workflows, startup, runtime, GUI, numerical checks or persistence round-trip executed.


### CT transient model — command journal ownership (2026-12-18)
- CT model configure/remove now route through `CTTransientModelApplicationService` and `Application.execute`. Immutable before/after snapshots and project ID/activation-generation fences are carried by each command.
- Command handlers use manager compare-and-swap and register inverse state restoration with the shared Application `Transaction`. This uses the existing CommandManager rollback/undo/redo journal; no separate CT history is present.
- An extension handler factory reinstalls handlers on replacement project CommandManagers. The mutable manager is kept inside the composition root/service; the public service exposes immutable model snapshots.
- Project-scoped undo/redo is required because these are project configuration changes. Inspector UI, read-model/events, study/relay integration and end-to-end save/reopen acceptance remain open.
- No tests, imports, CI/workflows, startup, runtime, GUI, numerical checks or persistence round-trip executed.


### CT transient model — read projection and semantic event boundary (2026-12-18)
- Added detached immutable Application read models for CT transient configuration and excitation-curve points. The authoring service exposes these read-side records instead of Core manager/model objects.
- Configure/remove command completion now publishes `CTTransientModelChanged` with CT identity, project ID, activation generation, operation and command correlation/causation. The Application event bus is the refresh boundary for future Inspector/read projections, including history operations.
- Inspector UI, study/relay consumption, and end-to-end save/reopen acceptance remain open. No tests, imports, CI/workflows, startup, runtime, GUI, numerical checks or persistence round-trip executed.


### Contribution reconciliation and CT transient Inspector authoring (2026-12-18)
- Source-reconciled #1768/#1769/#1770 against the current #1696 head: ladder move preview/retry and bounds, project-scoped Control feedback contracts, and transactional project-scoped Control runtime reset are already present. Older contributor snapshots were not allowed to overwrite newer target files.
- Source-reconciled fork #263/#262 and #257 focused contracts: headless SLD document history, optional SLD standard-reference persistence, canonical DraftConnection kind and draft snapshot normalization are already represented in the current target. Fork PR #231 remains a broad stale-baseline reconciliation candidate; it was not merged wholesale.
- CT transient Inspector authoring is now wired to the detached Application read model and command service. The editor supports engineer-supplied equivalent-circuit parameters and measured excitation-curve points, revisioned configure/remove, semantic-event refresh, and active-project/generation fencing. It does not generate manufacturer data or infer primary impedance from ratio/burden.
- Static source updates and fetch-back only. No tests, imports, CI/workflows, startup, runtime, GUI, numerical checks or persistence round-trip were run; interactive acceptance remains pending.

- CT Inspector lifecycle refinement: refresh on project activation/closure and disable authoring without an active project, preventing stale model display across project transitions.


### Reconnect journey — committed-wire projection refresh resilience (2026-12-18)
- Committed Simple Wire reconnect now retries the SLD projection refresh once after the Application command has succeeded and the new Core endpoints have been read back and verified.
- This retry cannot repeat the connectivity mutation. A persistent refresh failure remains explicitly reported as a committed Core change requiring presentation reconciliation; it is not reported as a rejected reconnect.
- This is a source-level reliability improvement, not proof of the full reconnect engineer journey. Route preservation, undo/redo, save/reopen and interactive canvas acceptance remain open. No tests, imports, CI/workflows, startup, runtime or GUI checks were run.


### CT series insertion — degenerate selected segment guard (2026-12-18)
- SLD insertion geometry now rejects zero-length route segments with structured reason `degenerate_route_segment`; valid non-zero segments continue through the existing projection/tolerance and terminal-anchor path.
- This prevents ambiguous equipment placement on duplicate route vertices. It does not establish successful CT insertion at first/middle/last feeder segments; those interactive journeys remain open pending later validation.
- No tests, imports, CI/workflows, startup, runtime or GUI checks were run.


### Multiple instruments on one feeder — insertion ancestry consistency (2026-12-18)
- Nested SLD insertion now fails closed when an existing ordered lineage disagrees with its persisted depth or immediate-parent identity. This prevents stale or contradictory presentation ancestry from being silently rewritten during a subsequent insertion.
- The guard preserves the existing lineage/root semantics and legacy normalization for connections without a lineage record. It does not prove that multiple CT/PT/CVT devices can be inserted and electrically solved on one feeder; stacked primary paths remain separately constrained by Core/Application topology guards.
- Source-only correction and register fetch-back; no tests, imports, CI/workflows, startup, runtime, GUI or end-to-end engineer journey checks were run.

### Equipment deletion and authored-wire rebind — insertion ancestry safeguard (2026-12-18)
- Orphaned authored Simple Wire presentations now undergo insertion-lineage consistency checks before rebinding to a recreated Core connection. A present ordered lineage must be well-formed and unique; any present root, depth or immediate-parent metadata must agree with it.
- The guard runs before endpoint mutation and retains legacy compatibility when ancestry metadata is absent. Existing route/presentation restoration and endpoint-identity checks remain unchanged.
- This is a source-level fail-closed safeguard only. Explicit dependency handling, remaining feeder connectivity, full deletion undo/redo and save/reopen engineer journeys remain unaccepted. No tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### Four-region workbench — Project Explorer selection authority lifecycle (2026-12-18)
- Project Explorer selection binding is now idempotent, validates both selection mutation and snapshot APIs, detaches the previous manager's signal before replacement, and hydrates the tree from the current canonical selection.
- Explicit unbinding disconnects the selection observer and clears stale tree highlighting under a feedback-suppression guard. This addresses stale/duplicate selection observers during workbench composition replacement.
- Canvas-to-explorer-to-inspector synchronization and complete four-region interaction remain subject to integrated GUI acceptance. No tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### Four-region workbench — Project Explorer selection identity boundary (2026-12-18)
- Project and navigation rows no longer expose project/workspace/document/group IDs as equipment selections. Only equipment leaves are selectable.
- If a non-equipment row nevertheless becomes selected, the tree restores its highlight from the canonical selection snapshot instead of leaving a false local selection.
- This prevents invalid project IDs reaching the equipment projection coordinator and prevents stale Explorer highlighting. Full interactive four-region acceptance remains open; no tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### Four-region workbench — Explorer → Canvas → Inspector identity path (2026-12-18)
- Equipment leaf selection in Project Explorer is now recorded in SelectionManager's typed SLD `NODE` domain, not the legacy default domain.
- The SLD graphics factory assigns each realized equipment symbol the Core equipment ID as its graphics identity. SelectionManager can consequently highlight the exact symbol, while SelectionProjectionCoordinator reads the same flattened Core identity to populate Properties Inspector.
- Source-level identity routing is aligned. Actual synchronized highlighting, Inspector rendering and project lifecycle behavior still require GUI acceptance; no tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### Four-region workbench — Project Explorer selection observer teardown (2026-12-18)
- Disposing the project hierarchy projection now explicitly detaches the Project Explorer from its canonical SelectionManager before clearing the hierarchy.
- This aligns projection teardown with the Explorer's explicit bind/unbind lifecycle and prevents stale signal delivery after the UI projection coordinator is disposed. Interactive project-switch and GUI lifecycle acceptance remains outstanding; no tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### Project-switch consistency — selection ownership and stale hierarchy fencing (2026-12-18)
- ProjectLoaded/ProjectClosed now invalidate SLD node, connection and terminal selections without clearing selections held in other discipline domains.
- Workbench discipline switches apply the same SLD-only invalidation rule.
- Project Explorer hierarchy callbacks reject superseded workspace snapshots; hierarchy building rejects inactive or mismatched Application project scope before reading live network elements. This prevents cross-project Explorer/network mixing from delayed or stale workspace notifications.
- Source-level correction committed and fetched back. Interactive project-switch, Inspector and four-region GUI acceptance remains outstanding. No tests/imports/CI/workflows/startup/runtime/GUI checks were run.

### SLD selection ownership across project and discipline transitions (2026-12-18)
- Inspector and SLD action context now consume only SLD-owned NODE, CONNECTION and TERMINAL selections. Other discipline domains remain intact without leaking into SLD context.
- SLD node/connection selection ownership is preserved when draft network commit, redo or undo remaps presentation identities to Core/draft identities.
- Combined with project lifecycle domain-specific clearing and hierarchy stale-snapshot/project-ID fencing, this prevents cross-discipline selection contamination and stale Explorer/network mixing at source level. Interactive acceptance remains pending; no tests/imports/CI/workflows/startup/runtime/GUI checks were run.
### CT insertion — canonical selected-segment placement (2026-12-18)
- After validating the selected route segment and confirming the pointer is within the configured hit tolerance, SLD insertion now persists the orthogonal projection onto that segment rather than the unprojected pointer coordinate.
- This prevents a near-segment click from placing the inserted CT symbol centre off the conductor route. The rule is independent of whether the selected segment is first, middle or last.
- This is a source-level geometry correction only. It does not prove CT first/middle/last engineer acceptance, route-split visual acceptance, Core electrical continuity, multiple instruments on one feeder, undo/redo or save/reopen. No tests, imports, CI/workflows, startup, runtime or GUI checks were run.


### Core intermediate-conductor removal atomicity (2026-12-18)
- `Network.remove_phase_domain_connection` validates the full post-removal phase-domain graph before changing the connection registry.
- A removal that would break the exactly-two-active-continuity-incidence invariant of an intermediate conductor now fails without mutating the Network. Valid removals preserve existing topology invalidation behavior.
- This is Core lifecycle hardening only. It does not yet provide a complete multi-instrument CT primary-path electrical equivalent or prove stacked CT insertion acceptance. No tests/imports/CI/workflows/startup/runtime/GUI/numerical checks were run.


### Series insertion — endpoint preflight before Core creation (2026-12-18)

- Reordered `ElectricalInsertionService.execute` so canonical topology endpoint normalization and the fail-closed stacked CT/PT/CVT primary-terminal guard complete before the canonical equipment creation command is executed.
- Junction endpoints and unsupported multi-instrument series insertion now reject before Core Network membership is mutated. This avoids depending on rollback for a predictable preflight rejection while preserving the existing transaction path for valid insertion.
- Existing-equipment identity reuse is unchanged. This is a transaction-boundary correction, not support for stacked primary paths; the Core intermediate-conductor and solver-equivalent contract remains open.
- Source-level review/fetchback only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Core intermediate conductor — distinct segment endpoint incidence (2026-12-18)

- `PhaseDomainConductorNetwork` now requires the two active continuity incidences of every `INTERMEDIATE_CONDUCTOR` node to terminate at two distinct neighboring node identities.
- Two duplicate edges to the same neighboring endpoint can no longer satisfy the apparent degree-two condition. The existing exactly-two, in-service, `CONTINUITY`-only and same-conductor-role invariants are preserved.
- This hardens the physical split-point contract but does not implement a CT primary-path electrical equivalent or enable stacked instruments. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Phase-domain projection — unprojected Simple Wire topology guard (2026-12-18)

- `build_phase_domain_conductor_network_from_sld` now refuses to produce a phase-domain graph when the authoritative Network contains Simple Wire relationships.
- The current topology snapshot resolves Simple Wire/Junction relationships into Bus-level topology, but the phase-domain builder has no endpoint-to-conductor-role/segment projection for those relationships. Previously continuing could create a plausible but physically incomplete conductor graph.
- The guard identifies the affected connection IDs and fails closed until conductor-specific continuity projection is implemented. This is an accuracy safeguard, not implementation of Simple Wire conductor projection or CT primary-path equivalents. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SLD reconnect — atomic endpoint prevalidation (2026-12-18)

- Orphaned Simple Wire rebind now parses and validates both endpoint descriptors before it records an undo callback or changes the retained SLD connection.
- Parsed endpoint node identities must match the preserved source/target node IDs, and the endpoints must be distinct. A malformed second endpoint can no longer cause a partial first-end mutation before validation fails.
- Existing canonical presentation identity, full endpoint mapping, and insertion ancestry checks are preserved. This hardens reconnect transaction safety; it does not constitute interactive canvas acceptance or undo/redo verification. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SLD reconnect — stale-state-safe undo (2026-12-18)

- The orphaned Simple Wire rebind inverse now compares the complete live connection snapshot against the captured post-rebind state before restoring the original orphan snapshot.
- The comparison includes route geometry/ownership, endpoint descriptors, connection identity fields, layer and properties. A stale or out-of-order inverse refuses to overwrite a newer edit; the canonical connection object identity is still required.
- This protects route/presentation preservation and transaction rollback. Interactive reconnect, history ordering, and save/reopen acceptance remain unverified; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control cycle UI boundary cleanup (2026-12-18)

- Removed duplicate ControlWorkspace definitions for cycle execution, report formatting and execution-output reset so the class has one canonical handler for each operation.
- The cycle action now presents expected Application errors, active-project/runtime rejections and validation failures, while unexpected exceptions are not swallowed by a broad catch. Application remains the only execution authority.
- Explicit simulation time, immutable execution outcome reporting and the distinction between command dispatch and physical acknowledgement are retained.
- Source/fetch-back only. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run; interactive Control cycle acceptance remains open.


### Control — Application-owned simulation clock and cycle stepping (2026-12-18)

- Application owns an ephemeral simulation clock scoped to `(project_id, activation_generation, ControlConfiguration identity)`. A changed project activation or configuration starts a new epoch at zero; explicit runtime reset also restarts the clock.
- `advance_control_cycle(time_step=...)` validates a finite positive step and serializes clock advancement with project transitions, evaluation, interlocks and action dispatch. It executes at the next Application-owned time and updates the clock only after the cycle service returns.
- Direct explicit-time cycles remain available for deterministic integrations but cannot move backwards within the current runtime epoch. Failed calls that raise do not advance the clock; completed evaluation results with individual action failures do.
- ControlWorkspace now exposes a cycle-step input rather than an absolute simulation-time input. The time base remains ephemeral and is not persisted as project configuration.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run. Scheduling cadence, pause/resume, continuous real-time execution and interactive acceptance remain open.


### Control — periodic scheduler and operator lifecycle controls (2026-12-18)

- Added Application-owned Start/Pause/Resume/Stop and polling APIs. Scheduler state is project/runtime scoped and exposes an immutable status snapshot.
- Wall-clock period and simulation-time step are independent. Application owns monotonic deadlines; one due poll runs at most one cycle. Missed periods are skipped, preventing catch-up bursts. A single in-flight gate plus the Application execution lock prevents overlapping cycles and project transitions from interleaving with evaluation/dispatch.
- Manual stepping is fenced while the scheduler is running. Control program semantic changes, runtime reset, project/runtime scope mismatch and workspace disposal stop the schedule. A cycle exception transitions the scheduler to failed and stops future cycles.
- UI provides Start/Pause/Resume/Stop, a simulation step and a wall-clock period. The 20 ms Qt timer is only a wake-up poll; it does not calculate deadlines or advance simulation time. Cycles remain synchronous on the UI thread to preserve Qt/event-bus thread affinity. Slow cycles delay polling and missed periods are skipped.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run. Interactive responsiveness and timing acceptance remain open.


### Control — post-dispatch authenticated physical readback (2026-12-18)

- MeasurementChannelService exposes a validated trusted clock timestamp/domain for the Application to establish a post-dispatch fence.
- Each ControlCycleResult optionally records the trusted time immediately after cycle evaluation and command dispatch. The fence is absent when trusted clock authority is unavailable; in that case feedback evaluation fails closed and no acknowledgement is possible.
- Feedback evaluation requires an authenticated MeasurementChannel snapshot from the same active project generation and trusted timestamp domain, with a sample timestamp strictly later than cycle completion. Pre-command retained samples are classified STALE, not ACKNOWLEDGED.
- ControlWorkspace offers explicit Evaluate Readback for the latest cycle, only for successfully executed decisions. It does not automatically evaluate a possibly pre-command sample at cycle completion. Command dispatch and physical readback acknowledgement remain distinct.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control — canonical component capability contract (Issue #1032, 2026-12-18)

- One headless Core registry now describes component creation aliases, persisted component types, Core factories, configuration schema/defaults/requirements, typed input/output ports, execution/persistence support, palette availability, canvas presentation keys, Inspector editor metadata and commissioning requirements.
- Core Control persistence and validation, Application component creation/support checks, Control palette component entries, canvas renderer selection and Inspector configuration affordances now consume or validate against that registry.
- Unknown component types/configuration fields and missing dedicated renderers fail explicitly. No generic canvas rendering implies unsupported components are operational.
- Timer aliases resolve to the intended TON/TOF/TP implementation. Latch SR/RS mode and contact identity are retained through persistence. Undervoltage comparator requires explicit pickup/unit commissioning and retains its voltage signal/phase/unit validation and TRIP output binding path.
- `control_component_capability_matrix()` exposes exact Core port names/types and lifecycle metadata. Static audit matrix: `audit/CONTROL_COMPONENT_CAPABILITY_MATRIX.md`.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run. Round-trip and interactive acceptance remain open.


### Control — typed signal validation and destination attribution (2026-12-18)

- Numeric-only Control signal contracts now reject Boolean values explicitly; Python's `bool` subclass relationship can no longer make a Boolean sample pass an `int`/`float` expectation. Explicit Boolean contracts remain supported.
- Source-read, quality and type diagnostics identify the mapped Control destination by control ID, component ID and input name, preserving the source-to-destination trace at the Application mapping boundary.
- Invalid resolution continues to fail before evaluation/dispatch. This is a source-level contract correction, not proof of end-to-end mapping/interlock GUI acceptance.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control — structured interlock block attribution (2026-12-18)

- Interlock evaluation returns the required input name(s) that caused a block, including quality, missing-value, timestamp, clock-domain, freshness and false-permissive conditions. When several required Boolean conditions are false, all blocking input names are retained.
- Blocked `ControlDecision` records carry interlock ID, input names and signal quality. Application diagnostic records expose those fields alongside the originating Control ID and human-readable diagnostic.
- Existing fail-closed interlock behavior and action dispatch boundary are unchanged; blocked decisions remain blocked and are not dispatched.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


### Control — engineering source-to-interlock provenance (2026-12-18)

- Measurement-backed interlock input envelopes preserve source domain, engineering element type, source channel/object ID and signal name as structured metadata.
- Interlock results identify the originating source(s) for the exact blocking input(s). The Control engine carries that identity into blocked decisions; Application diagnostic records expose it with Control ID, interlock ID, input names and quality.
- This provides source-to-interlock attribution for measurement-backed mappings without moving read-model or UI objects into Core. It does not establish the end-to-end UI workflow or physical readback acceptance.
- Source/fetch-back only; no tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.



### Control — Workbench interlock provenance presentation (2026-12-18)

- Blocked decision reports now expose interlock ID, blocking input names, signal quality and the structured engineering source identity tuple(s).
- The report distinguishes unavailable source identity from an identified source and does not infer a mapping from diagnostic text. The presentation remains read-only; action dispatch and fail-closed interlock behavior are unchanged.
- This completes source-level diagnostic presentation only. Interactive operator navigation, live Control workflow and visual acceptance remain unverified. No tests, imports, compile, CI/workflows, startup, runtime, GUI or numerical checks were run.


## Master commercial workbench balance — tranche control (2026-12-18)

The authoritative remaining-work checklist is audit/WORKBENCH_REMAINING_TASK_REGISTER.md. It records stable task IDs and bounded tranches for:
- shared application shell/navigation and four-region panel ergonomics;
- SLD placement, topology, routing, reconnect, deletion, undo/redo, save/reopen, CT first/middle/last insertion, stacked instruments, PT/CVT phase-neutral-earth projection and conductor/solver boundaries;
- Control authoring, typed signal mapping, project-scoped diagnostic navigation, scheduler lifecycle, authenticated readback, interlocks, provenance, persistence and history;
- Protection workspace, relay settings, fault authoring, evaluation, coordination, evidence and archive integration;
- Studies workspace, reproducibility/provenance, lifecycle, case authoring, results, archive comparison and exports;
- Libraries, Reports, cross-workspace integration and final acceptance/main merge gate.

The master register explicitly distinguishes IMPLEMENTED—UNACCEPTED, PARTIAL, NOT IMPLEMENTED, UNVERIFIED, BLOCKED and COMPLETE. The current commercial workbench is not complete or accepted as a whole; PR #1696 remains Draft and main is not updated by this work. Tests/imports/compile/CI/workflows/startup/runtime/GUI/numerical checks remain deferred under the user's current instruction. Tranche updates must preserve every remaining task and synchronize this register, Modification_Register.txt and the master checklist.


## Control — project-scoped diagnostic navigation (CTL-17 / CTL-18, 2026-12-18)

**Status: IMPLEMENTED—UNACCEPTED.**

- Application navigation resolution is scoped to the current project ID and activation generation. It resolves the exact Control decision ID together with structured interlock input names and source identities through the active project's signal mapping and Control read model.
- Resolution outcomes are explicit: resolved, missing, partial, ambiguous or unavailable. A stale mapped component, missing mapping, incomplete provenance or multiple candidate components does not trigger a guessed selection.
- ControlWorkspace renders structured diagnostic records and routes a uniquely resolved component through SelectionManager's control.component domain. The existing Control canvas selection and Inspector read-model path then receive the same identity.
- Runtime/project reset and failed-cycle paths clear prior diagnostic targets. A cycle from an earlier project activation is rejected.
- Source commits: a32bc85ff0661718ca6305d26cef8f44c60d48e6; e47813750c0c24faf21cfbbd6a74fbe994d53c54; 1ec62be9ad1b5e23e1c349f84541e0eb039a4efb; 25a3765cfa96a96be45eb792b73e993b14beafe4; 44e677014ced0ed67fe6865a032c84b5e2e34598; f24fc1aedd4df0ad1ba91ff1ca8a9842c03ea94c; 9a4ada2dc3a5700710ecb809a7786fcabe62afee; a99af45bec24fb4b7ed06a81c592be6d4ae9d1f9; 0d8d0d5829aef8fbf1b84f8ec429474abd32f0e7; 337064d919415ae880cc3235dff486b36e5e7182; 8ca782f1906395c783ea68ffcff2bc0a3621e6c4; 25a3765cfa96a96be45eb792b73e993b14beafe4.
- Deferred acceptance: no tests/imports/compile/CI/workflows/startup/runtime/GUI/numerical checks were run. Live selection, project-switch and operator navigation journeys remain open pending the user's later verification window.


### 2026-12-18 — Control diagnostic navigation source reconciliation

- CTRL-17/18 source corrections are recorded in PR #1696 but remain unaccepted pending the authorized engineer journey and runtime/GUI verification.
- The resolver validates project identity, action-to-interlock association, component identity, configured/observed input names and exact four-part source identity; missing, partial, ambiguous and resolved outcomes remain distinct.
- The Control UI rejects stale project activation and displays matched mapping inputs/source identities after a unique target is selected. CTRL-19 is source-implemented but unaccepted; persistence, undo/redo, reset and full Control journey remain open.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-18 — CTL-19 read-only execution report and target navigation source completion

- ControlWorkspace's read-only report presents executed/failed/invalid/blocked outcomes, decision reason and diagnostics, explicit separation of Application command execution from physical readback acknowledgement, and structured interlock/input/quality/source provenance.
- The diagnostic list and Locate action resolve the responsible Control component through exact ControlSignalMapping input/source identities; the operator status presents matched mapping inputs and four-part engineering source identities. Only a unique, current-project target is selected.
- CTL-19 is IMPLEMENTED—UNACCEPTED. End-to-end engineer-journey, project-switch and GUI acceptance remain deferred.


### 2026-12-18 — CTL-20 Control persistence source reconciliation

- ControlConfiguration and ControlSignalMapping serialization are already wired into ProjectPersistenceService save/load and Application bootstrap project activation/save snapshots on PR #1696.
- The serialized configuration covers program/rungs/components/configuration/connections/dependencies, action bindings, interlocks, dynamic associations and feedback bindings; mapping serialization preserves exact source/destination and type/phase/unit contracts.
- CTL-20 is IMPLEMENTED—UNACCEPTED. Save/reopen identity and project-switch acceptance remain pending.


### 2026-12-18 — CTL-11 responsive cancellation blocker

- Current scheduler polling and Control cycle execution are synchronous on the UI thread while Application holds its execution lock; Stop rejects an in-flight cycle and LogicEngine has no cooperative cancellation contract.
- ApplicationEventBus delivery is synchronous and ControlUpdateCoordinator directly refreshes Qt canvas/UI projections. A worker-thread cycle therefore requires queued UI projection delivery and an explicit atomic dispatch boundary; a bare background thread or cancellation flag is not safe.
- CTRL-11 remains PARTIAL and is the next implementation priority. No worker-thread or UI-thread behavior was changed in this batch.

### 2026-12-18 — CTL-21 Control undo/redo operator boundary (PARTIAL)

- Control Undo/Redo remains routed through the canonical Application project-scoped CommandManager history; no duplicate UI-owned history was introduced.
- Before replay, ControlWorkspace stops the active scheduler and clears stale execution report, diagnostic navigation and physical-readback state. It handles no-entry and unsuccessful results explicitly, then refreshes the current Control read model and history availability.
- The shared ControlUpdateCoordinator reconciles selection against the refreshed read model.
- Remaining: source-level reconciliation of each mutation's inverse journal and redo replay (component lifecycle/configuration, rung edits, wiring, signal mappings, interlocks and action bindings), followed by authorized acceptance. CTL-21 is PARTIAL, not complete.
- Source commit: 0b6039f4f1b3187a5a905a833add9aafbae3d785. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### 2026-12-18 — CTL-11 Control cancellation dispatch fence (PARTIAL)

- Application-owned stop request is now a thread-safe Event set before acquiring the Application execution lock. Scheduled cycle service checks it after evaluation and before equipment-command dispatch.
- Cancellation aborts before dispatch and moves the scheduler to stopped rather than failed. A subsequent Start clears the previous request.
- Still outstanding: cooperative cancellation checkpoints during LogicEngine/ControlEngine evaluation; move execution off the UI thread; marshal Application events and Control projections back through a queued UI-thread boundary. Current UI timer polling remains synchronous and therefore its Stop button cannot interrupt a blocked UI event loop.
- Source commits: 12284c87f6af488b17f8857c136a2c4bd23023bc; 720d5b101fd5c563d3ea6e20bc927855da2d0449. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-18 — CTL-11 worker-backed scheduled/manual cycles and cooperative operator requests (IMPLEMENTED—UNACCEPTED)

- Scheduled and manual Control cycles now run on the Application-owned single-worker executor. Manual Execute Cycle submits through advance_control_cycle_async; scheduled execution uses poll_control_scheduler_async. The ControlWorkspace Qt timer submits and collects Futures rather than executing the cycle inline. Application Future submission/collection uses a separate short-held lock, and the UI reads scheduler state/error without waiting on the worker-held execution lock.
- LogicEngine checks cancellation between component evaluations, propagation passes and immediately before evaluation commit. Cancellation raises through ControlEngine; the LogicEngine's existing snapshot rollback restores runtime state. Cancellation before the evaluation commit prevents dispatch; a Stop request after commit allows the current dispatch to finish atomically.
- Application Pause and Stop requests are non-blocking and do not wait on the worker-held execution lock. Pause applies after the current cycle finishes atomically; Stop cancels before evaluation commit or lets a post-commit dispatch finish atomically. Application shutdown fences active cycles and releases the executor.
- The composition root configures UIUpdateBoundary with queued=True. Direct StatusPlugin and ProtectionWorkspace event subscribers now also marshal worker-originated widget refreshes through queued Qt signals; same-thread event delivery remains synchronous.
- Remaining: manual Execute Cycle is synchronous; an individual long-running component cannot be pre-empted; Pause waits for the active cycle; Stop racing after evaluation commit waits for current dispatch to finish; live GUI/runtime acceptance remains deferred. CTRL-11 remains PARTIAL.
- Source commits: 63caf5d36ef75b445288dd8564dd64c48b01371c; e615576c80684a03708ec6d43dd5e44788faa143; b2b7b49fbfe6ade9e8b035387e7520dd5d38e9b8; 30370e3f9989bad57d6e7ae10afd13c549b2f575; c7d5565155fd64fb66d94a91c108ee0df0ef97cd; 9ec4f841dcc90b38db89e8885148f7c7f7682f93 and 8dd761bc35e2d39461cb6cb8742f439fa9b96992; b2b48ce3b483a65265d6ba7db91edd58cf95a41b; 86c9d977f1182571699c5388dbb0711b31196f66; a7e501a6410489f4bd678a8e3eef980273ad6ebf; f74e10a047c0819dd9e8ee49b04ffc473424ef4a; b0a48ce061606dfe02bc78ad580acf27cc438747; c6891cd925a133d35bab10b6fe5b1e70662f1ff0; 711ba4b65b1b514ca7aa68f75d3b91b26ecfd768.
- Static source inspection/fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

- Additional source commits: 2bc07eddeacb284212582130ca3da09ec1b17311; c0589ffbe1a17d8c1ad418ccb46e439e9f890b96; c132c735b257f47361d827586a06aa15ab59aedc; f2440ebc09e81473f1c4ab184f7bffab9843af4a; 4e5272153a2870992401eb3ac3427e1caa4cf9ff; ad97e8744d5bc3ac4beac80d3b1c8baf8886f6e1; bcae2422f20ca20edea8d4c695317c71cf810aa7; dba329fe3e97550e9026ed189fd3fd50f2897e55; a906af86c67b73509162fba20952942a35cb214b; 14804509d5c4ce7ade3c5b507c16bbbbdd43b092; 8441191d75709eb43e373e388ac2245ca7a73577.


### 2026-12-18 — CTL-12 Application-owned scheduler lifecycle fencing (IMPLEMENTED—UNACCEPTED)

- Project lifecycle transitions hold the Application execution RLock across cancellation fencing, activation and revision reconciliation; queued manual submissions cannot clear cancellation or enter the outgoing/new project boundary during the transition.
- Control semantic mutations, undo/redo, runtime reset and stale scheduler scope invalidate both scheduled and manual work. Reset is serialized with evaluation/dispatch and restarts the simulation clock only after the active cycle exits.
- ControlWorkspace disposal stops polling and requests cancellation; the existing queued projection/event boundary and disposed poll guard keep late worker results from updating disposed widgets. Scheduler failures remain terminal until an explicit new Start.
- CTL-12 is IMPLEMENTED—UNACCEPTED. Live project-switch/reset/disposal/failure acceptance remains pending. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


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


### 2026-12-19 — SH-01/SH-02/SH-03 persistent application chrome (PARTIAL)

- Added a persistent, non-movable top engineering navigation toolbar to `ui/main_window.py`. The toolbar presents Project, SLD, Control, Protection, Studies, Libraries and Reports, with exclusive active-workspace indication and an accessible project-state label.
- Wired SLD, Control, Protection and Studies actions in `main.py` to the existing canonical `WorkspaceController.activate()` path. The toolbar reflects committed workspace activation; MainWindow remains a presentation host and does not own workspace definitions or activation.
- Project, Libraries and Reports entries are intentionally disabled with explanatory tooltips because independent canonical workspace definitions and activation routes are not yet implemented. They are not represented as functional workspaces.
- Project name, optional ProjectContext revision/revision ID, dirty/save state and active workspace are refreshed from the composition-owned project/workspace adapters. No Core/Application state was moved into MainWindow.
- Source-only fetch-back completed at PR head `86252e8c07717d20a34e3d21781ace5f908cc6a4`. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. Visual and interaction acceptance remains pending.
- Status: SH-01 PARTIAL; SH-02 PARTIAL; SH-03 PARTIAL. SH-04 through SH-12 remain open.


### 2026-12-19 — SH-04 contextual toolbar and canonical action routing (PARTIAL)

- Added a persistent contextual workspace toolbar in `ui/main_window.py`, generated from canonical immutable `ActionDefinition` metadata rather than a second presentation metadata catalogue.
- Each toolbar action dispatches through the existing `UIActionRouter`; enabled and checked states are projected from its authoritative providers. Actions are filtered by active workspace. Workspace tool actions are selected by their declared `editor_type`, not by coincidentally matching tool IDs.
- Wired SLD editing/navigation/history actions and editor-scoped Control, Protection and Studies tool actions from `main.py`. Existing editor shortcut ownership remains with the canonical shortcut host; toolbar buttons show shortcut hints without registering duplicate shortcuts.
- Engineering-context updates trigger contextual action-state refresh. Action dispatch still rechecks enabled state at the router boundary.
- Fetch-back source head: `6900782fd59038cf9f9309b1f77967fa33acc629`. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- Status: SH-04 PARTIAL. Workspace-specific non-tool action coverage and visual/interaction acceptance remain open.


### 2026-12-19 — SH-05 global command and equipment search (PARTIAL)

- Extended `CommandPaletteDialog` with an optional equipment search provider and exact equipment-selection callback. Existing canonical action/tool/workspace search remains available.
- Equipment search is populated from the active project's `Application.read_network()` read model, matching equipment name, identity and type. It does not search stale ProjectPanel snapshots or mutate Core state.
- Selecting an equipment result re-resolves its exact ID against the current Application network, activates the canonical SLD workspace, selects that identity through the shared SelectionManager and reveals the SLD Explorer. Missing/stale identities are reported instead of silently selecting another object.
- The palette remains reachable through the canonical `help.command_palette` action (Ctrl+K); all command results continue to dispatch through UIActionRouter.
- Fetch-back source head: `2d8dc03feed3955bb8b8ae73f47e43ab302a490b`. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.
- Status: SH-05 PARTIAL. Cross-workspace equipment/object navigation, richer ambiguity handling and live acceptance remain open.


### SH-06 — Shared project/document switching and active-project diagnostics scope (2026-12-19)

- Reconciled the existing `ProjectWorkspaceApplicationAdapter` and `ProjectWorkspaceLifecycle` as the canonical transactional project/document activation boundary; no parallel lifecycle or service registry was introduced.
- `ApplicationEventMessagesProjection` now receives the active Application `ProjectContext.project_id`, resets its event history at `ProjectLoaded` / `ProjectClosed`, and accepts project event messages only when their explicit `payload.project_id` matches the active project. Missing or foreign project identities fail closed and are not shown as belonging to the active project.
- Project transition clearing also removes targeted Messages-panel diagnostic navigation identities, preventing a prior project's selectable target from remaining clickable after replacement/close.
- Remaining: complete project + activation-generation scoping across all workspace services, asynchronous results and diagnostics; audit all event producers for explicit project identity; preserve document-specific diagnostics only for the active document; verify SAVE/DISCARD/CANCEL transition outcomes and project replacement interactively.
- Status: PARTIAL, source/fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-06 follow-up — activation-generation fencing for queued Messages events (2026-12-19)

- Extended `ApplicationEventMessagesProjection` with the live Application `ProjectLifecycle.activation_generation` provider, alongside the active project identity provider.
- Non-lifecycle event messages now require exact active project ID and activation-generation matches. Missing, malformed, prior-generation, or foreign-project events fail closed.
- A queued `ProjectLoaded` event is accepted only when its project identity (and supplied generation) matches the live lifecycle; the live lifecycle remains authoritative when the initial event omits generation metadata.
- A queued `ProjectClosed` event cannot clear the Messages projection after a newer project is already active.
- Existing StudyProjection already applies project + activation-generation checks to Study lifecycle events; no duplicate fence was introduced there.
- Remaining: apply the same scope audit to every other workspace projection/service and ensure all non-Study event producers publish both identity fields. Document-level diagnostics and asynchronous completion fencing remain open.
- Status: PARTIAL, source/fetch-back only. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### SH-06 follow-up — Protection queue and Control result activation fencing (2026-12-19)

- ProtectionWorkspace queued Application events now carry the project ID and activation generation observed at worker-event ingress. The Qt-thread delivery path compares that snapshot to the live ProjectLifecycle and validates event identity metadata when supplied. Delayed queued events from an earlier activation are discarded; no-project queued delivery is limited to ProjectClosed.
- ControlWorkspace result presentation now requires an exact active project ID and activation-generation match before presenting a worker result, then retains the existing independent Control runtime-generation guard. Missing or stale identity fails closed.
- Static source review only. Tests, imports, compilation, CI/workflows, startup, runtime, GUI and numerical checks were not run. SH-06 remains unaccepted pending producer metadata audit, remaining async paths and transition/GUI acceptance.


### SH-06 follow-up — Application DraftNetwork asynchronous completion identity fence (2026-12-19)

- Application async DraftNetwork commit completion now verifies the captured command's project ID, activation generation and document ID against the live lifecycle/active SLD presentation under the execution lock before publishing validation or semantic events. A delayed completion from a previous project activation or SLD document is rejected; the `finally` path always releases the single-flight commit guard.
- This supplements the existing worker-side pre-execution snapshot validation; it does not replace Core command transaction or project lifecycle authority.
- Source-only review/fetch-back. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run. SH-06 remains unaccepted pending other async path/producer audits and project/document acceptance.


### 2026-12-19 — selective Control diagnostic Inspector navigation and ANSI 64 configuration guard

- Control diagnostic Locate now resolves the exact mapping against the current project-scoped read model, selects the unique matching mapping row and its exact four-part source identity in the Inspector, and reports absent, duplicate or unavailable rows without substituting another mapping.
- ANSI 64 project configuration now rejects any physical `input_channel_ids` when its explicit derived `ResidualCurrentInputConfiguration` is present. This prevents an ambiguous mixed physical/derived source contract.
- The regression for the valid derived-only contract and rejected mixed-input contract is authored but not executed. These are source-level implementation updates, not engineer-journey or relay acceptance.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### 2026-12-19 — project-scoped CT commissioning evidence foundation

- Added immutable, strictly decoded CT commissioning evidence for ratio, polarity, secondary-winding resistance, burden and excitation observations, including instrument/calibration reference, operator, timestamp and reviewed disposition metadata.
- Evidence mutations use an Application command with project activation-generation fencing, compare-and-swap snapshots and transaction undo registration. Project activation/rollback restores the previous evidence snapshot, and canonical project persistence saves/loads the records with project identity and duplicate-ID validation.
- This is a record/persistence foundation only. It does not acquire commissioning measurements, validate a CT identity against the active instrument inventory, define manufacturer acceptance limits, provide an approval workflow/UI, or complete multi-CT commissioning.
- Focused source tests were added but not executed. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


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


### CTL-03 source review correction — 2026-12-19
- Integrated Madhuri PR #1898 into this canonical PR branch, then hardened the new `InsertLadderRung` command and service boundary: reject bool/float/string coercion for rung order, reject blank/non-string rung IDs and non-boolean enabled flags, and restore the original rung ordering if insertion reordering fails after the rung has been created.
- The contribution remains source-reviewed and unaccepted. Regression tests in the contribution are authored but not executed. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-04 selective contribution integration — 2026-12-19
- Reconciled Madhuri PR #1899 selectively against the latest #1696 head rather than merging its stale/diverged branch. The canonical capability registry and Application placement path were already present; the defect was loss of concrete TON/TOF/TP and SR/RS variant identity in presentation constructors.
- Updated `TimerItem` and `LatchItem` to retain the concrete `component_type`; `ControlCanvas.project()` and `create_semantic_preview()` now pass that exact variant for committed symbols and transient previews. This preserves canonical component identity without introducing a second registry or changing Core/Application semantics.
- Added the focused source regression module from #1899. Tests remain authored but unexecuted. CTL-04 remains in progress pending engineer-journey acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### CTL-05 Inspector validation refinement — 2026-12-19
- Required-field metadata from Core `configuration_contract()` is now enforced before command submission and required fields are labeled. Commissioning-required capability metadata is surfaced in the Inspector. Added regression coverage for blank required pickup and commissioning guidance. CTL-05 remains in progress pending authorized test execution and engineer acceptance.
- CTL-03 engineer-journey acceptance remains open after PR #1898 merged; full ladder layout/removal/selection and source review are still outstanding. CTL-04 engineer-journey acceptance remains open; palette-to-canvas journeys and exact variant identity still require acceptance.


### CTL-06 — Control component connection/disconnection and typed port validation (2026-12-19)

- UI preflight now accepts only supported Boolean-to-Boolean and numeric int/float pairings; unknown signal types and Boolean/numeric coercions fail closed. Core LogicEngine remains authoritative for endpoint existence, typed compatibility, input occupancy and cycle checks.
- Application connection creation detects an exact existing target-input connection and returns an idempotent no-op without recording a destructive undo inverse. Disconnect undo restores the exact connection while preserving independent explicit execution dependencies.
- Before a connect command is created, LadderInteraction re-reads the current Application Control read model and rejects removed source/target components, removed ports or changed signal-type contracts. Stale rejection cancels the gesture and clears its preview/source identity.
- Regression source covers the typed pairing matrix, unsupported types, endpoint direction, self-connection, stale component/port/type snapshots, exact duplicate-connect undo safety, disconnect undo and explicit dependency preservation. Tests are authored, not executed.
- CTL-06 remains IMPLEMENTED — UNACCEPTED for this bounded source slice. Full component-family port acceptance, component replacement identity policy, interactive connect/disconnect, undo/redo and save/reopen journeys remain open.


### CTL-06 follow-up — component replacement identity contract (2026-12-19)

- Source review confirms UpdateControlComponent is an in-place reconfiguration contract: the existing component_id remains the semantic identity; replacement is constructed before mutation; the previous state, rung position/order, connected signal endpoints and explicit dependencies are captured for restoration.
- A replacement is accepted only if the existing connected endpoints and signal types remain valid. A replacement that removes a connected port is rejected and the old component/topology is restored; connections are never silently retargeted or dropped.
- Added Application regression source for compatible NO-to-NC replacement preserving component identity and signal connection, undo restoring the original component object, and incompatible contact-to-undervoltage-comparator replacement rolling back without topology mutation or an undo entry. Tests are authored, not run.
- This establishes same-ID semantics for UpdateControlComponent. It does not establish a persistent incarnation token for remove-then-add reuse of an identical component ID; that cross-lifecycle stale-reference case remains open pending an explicit persisted identity/generation contract.
- CTL-06 remains IMPLEMENTED — UNACCEPTED. Full component-family port matrix, remove/re-add incarnation identity, interactive connection journeys, undo/redo and save/reopen acceptance remain open.


### Stale Control contribution reconciliation — 2026-12-19

- PRs #1766 (cycle execution surface), #1768 (ladder move retry), #1769 (feedback contract), #1770 (transactional runtime reset), and #1700 (broad Control workspace integration) were compared against the current canonical #1696 branch.
- The production capabilities from all five stale branches are already represented in newer canonical source. The relevant cycle UI/coordinator, ladder move preview/retry, feedback evidence and project-generation validation, feedback-channel freshness/persistence, and transactional reset paths were confirmed by source inspection.
- The branches were closed as superseded, not merged wholesale. PR #1700's legacy history-persistence and Qt-toolbar regression modules were not copied because their old paths are absent from the current branch and their assumptions need review against current APIs.
- This reconciliation is not functional acceptance. Existing Control journey acceptance and all authorized verification gates remain open.
- Verification: branch comparison and source/fetch-back only; no tests, imports, CI, startup, runtime or GUI checks.


### CTL-07 — stale-safe Control action binding authoring (2026-12-19)
- Hardened `ControlInspector._create_action_binding()` so the Inspector's list-widget selections are treated only as presentation snapshots. Immediately before command creation it re-reads the active Control read model and Core Network, verifies the selected component and output still exist, resolves the exact equipment type/ID, and checks the selected action against the supported action set for that equipment type.
- Revalidates the selected interlock and its required input ports against the current component. Stale targets, outputs, actions and interlocks now fail with actionable Inspector feedback rather than reaching command construction from stale UI state.
- Successful creation now checks the Application result and refreshes the current interlock/action/mapping projections. Structured `ApplicationError` and expected validation/runtime failures are rendered in the Inspector.
- Source-only correction; no regression tests added or executed in this batch. CTL-07 remains IMPLEMENTED — UNACCEPTED pending source reconciliation, focused regression authoring and authorized engineer-journey acceptance. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### CTL-06 identity dependency checkpoint (2026-12-19)
- Madhuri PR #1904 records the proposed immutable `component_instance_id` and nested Control schema v2 migration as an architecture contract only. It is not integrated as production code. Project clone/fork identity semantics remain an explicit decision gate; CTL-06 remove/re-add stale-reference identity remains open.


### CTL-07 continuation — current-source mapping and stable removal identity (2026-12-19)
- Signal mapping authoring now re-resolves the selected Control component/input, input signal type, action-binding ownership, action/equipment target, and selected Core signal or MeasurementChannel from current Application read models immediately before constructing the mapping command.
- Measurement mappings reject a source whose signal type, phase or unit contract changed since the Inspector projection was populated. Core mappings reject removed equipment/signals. Unknown source domains fail closed.
- Signal-binding list rows now retain the immutable binding identity rather than a positional index. Diagnostic focus resolves the exact binding object; removal verifies that exact binding is still present in the current mapping before deleting it. This prevents a stale row index from deleting a different mapping after reorder/replacement.
- `_apply_signal_mapping()` now returns an explicit success result, checks command acceptance, refreshes projections only after success and surfaces structured Application/validation failures. CTL-07 remains IMPLEMENTED — UNACCEPTED pending regression authoring and authorized journey acceptance. No tests or runtime checks were run.


### CTL regression recovery — 2026-12-19
- Selectively reconciled Madhuri #1906 onto the latest #1696 head rather than merging its stale-base PR. Added Application Control history/persistence/rollback, ladder movement and project Undo/Redo toolbar regression source. No production code changed; tests remain authored/unexecuted. CTL-03/CTL-06 acceptance remains open.



### CTL-03 selection/removal journey follow-up — 2026-12-19
- Corrected the rung-selection branch in `LadderInteraction.select_at()` to clear the previous component selection through the canonical SelectionManager before projecting rung selection. This prevents a stale component Inspector focus after a rung-background selection.
- Hardened `ControlWorkspace._remove_rung()`: re-read the active Control model before dispatch, fail closed when the project is unavailable or the selected rung no longer exists, clear stale rung selection, and dispatch `RemoveLadderRung` only for a current rung identity.
- Added source regressions for component/connection/rung/empty-canvas selection transitions, component removal through `RemoveControlComponent`, valid rung removal dispatch, and stale rung removal without dispatch.
- CTL-03 remains IN PROGRESS / UNACCEPTED. Existing layout, insert/reorder and navigation source coverage is retained; full engineer-journey acceptance and authorized verification remain outstanding.
- No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-06 typed-port matrix regression — 2026-12-19
- Added generated component-family output/input compatibility regression comparing UI `LadderInteraction._validate_connection()` against Core `LogicEngine.connect()` using canonical capability factories and actual signal definitions. Coverage is authored only, not executed; CTL-06 remains implemented-unaccepted pending authorized verification and engineer-journey acceptance.


### CTL-06 — interactive signal connection journeys (2026-12-19)
- Added source regressions for the engineer-facing two-click OUTPUT-to-INPUT connection journey and exact `ConnectControlSignals` Application dispatch; stale target type changes are re-read from the current Control projection and rejected before command submission.
- Added disconnect gesture coverage for exact canonical connection identity and stale canvas identity rejection before `DisconnectControlSignals` dispatch.
- The generated component-family port matrix is already present on the latest canonical #1696 head. Existing Application source regressions separately cover disconnect undo/redo and complete Control save/reopen preservation of connection identities and Control configuration.
- Evidence status: regression source authored and statically fetched back; no tests or GUI interaction were executed. CTL-06 remains IN PROGRESS / UNACCEPTED. Remove/re-add component incarnation identity and full interactive, undo/redo and persistence acceptance remain open.

### CTL-07 continuation — stale-safe interlock removal preflight (2026-12-19)
- Control Inspector interlock removal now re-reads the active Application Control read model and resolves the exact selected interlock identity before dispatch. A stale/missing selection refreshes the list and rejects without issuing a command.
- The Inspector identifies action bindings that still reference the selected interlock and explains the required reconfiguration/removal instead of relying on a generic Application rejection. Application configuration validation remains authoritative and is still invoked for the actual removal.
- This closes a stale-selection and dependency-guidance gap only; it does not add cascading deletion or weaken the existing reference invariant. Source-only implementation; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.

### CTL-07 continuation — stale-safe action-binding removal (2026-12-19)
- Added an explicit Control Inspector action-binding removal operation using the immutable Application `RemoveControlActionBinding` command. The selected binding is re-resolved against the current Control read model and current selected component immediately before dispatch; stale or cross-component identities refresh the projection and fail closed.
- Removal is blocked while any project engineering signal mapping references the action decision identity. The Inspector reports the dependent mapping count and requires those mappings to be removed first, avoiding dangling mapping destinations; no cascading deletion is performed. Successful removal refreshes action, signal-mapping and interlock projections.
- Application command validation remains authoritative. Source-only implementation and register reconciliation; no tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-07 — action binding and signal mapping identity journeys (2026-12-19)
- Added Inspector-handler source regressions for stale Control component/output, replaced equipment target, equipment/action mismatch, stale interlock, and successful dispatch of the current immutable `AddControlActionBinding` payload.
- Added signal-mapping stale-projection regressions for changed Control input type, removed action binding, and MeasurementChannel signal type/phase/unit drift. All stale cases assert no Application command is dispatched.
- Existing UI handlers retain the current-read-model checks; this contribution makes those engineer-facing rejection paths explicit without introducing a second identity authority.
- Evidence is authored and fetched from source only; no tests or GUI interaction were executed. CTL-07 remains IN PROGRESS / UNACCEPTED pending authorized verification.


### CTL-07 — mapping replacement and interlock dependency consistency (2026-12-19)
- Mapping updates are keyed by the canonical (component_id, input_name) destination. An exact repeat is idempotent and does not dispatch a redundant SetControlSignalMapping command.
- When a destination is reassigned to a different action binding, the Inspector resolves the previous action and its interlock from the current Application Control read model. If the input is required by that existing interlock, replacement fails closed and preserves the previous mapping until the interlock is explicitly reconfigured.
- Successful mapping replacement is reported with the affected input/action identity and refreshes the Application-backed projection only after command success.
- Added source regressions for replacement, duplicate no-op, and required-interlock dependency rejection. Source-only; tests and GUI acceptance remain pending. CTL-07 remains IN PROGRESS / UNACCEPTED.


### CTL-07 — stale prior mapping dependency rejection (2026-12-19)
- Mapping replacement now re-resolves the existing destination's prior action identity and, when configured, its exact interlock identity against the current Application Control read model. Missing prior action/interlock references block replacement and preserve the current mapping; required interlock inputs remain protected.
- Added source regressions for orphaned prior action and missing prior interlock. Tests remain unexecuted; CTL-07 remains IN PROGRESS / UNACCEPTED.


### CTL-08 — snap, activation, zoom and Control icon contract reconciliation (2026-12-19)

- Static source audit confirms `SnapSystem.snap()` accepts SnapIntent enum members, case-insensitive enum values and enum member names, trims surrounding whitespace, and rejects unsupported values/types before candidate resolution.
- The shared Control activation route is canonical: ToolShelf dispatches the editor-scoped action through UIActionRouter; the composition root binds that action to `ControlWorkspace.activate_tool_id()`; the workspace delegates transient interaction to LadderInteraction. ToolManager/shared-host ownership remains separate from Control's domain-specific interaction state.
- NavigationController exposes `zoom_in(steps=1)` and `zoom_out(steps=1)`; ControlLadderView intentionally calls the one-step default and does not invent a second zoom policy.
- Corrected generic glyph resolution so explicit ToolDefinition.icon_id metadata is considered when tool_id differs. Added SR/RS latch glyph entries and source regression coverage for the Control capability icon contracts.
- Structured ApplicationError feedback and transient-preview cleanup remain present in LadderInteraction.
- Source-only status: implementation and regression source updated; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. CTL-08 remains IMPLEMENTED — UNACCEPTED until authorized verification and full engineer-journey acceptance.

### CTL-08 contribution integration — Madhuri PR #1912 (2026-12-19)
- Merged PR #1912 at `0406b4a6c154895dcb89aee7e71e01cebcf09c2b` into the canonical #1696 branch. The contribution resolves generic tool glyphs by declared `ToolDefinition.icon_id`, adds SR/RS latch glyph metadata, and adds parameterized icon-resolution regression source.
- CTL-08 is IMPLEMENTED — UNACCEPTED (SOURCE); tests remain authored/unexecuted and interactive Control engineer-journey acceptance remains open. No tests, imports, compilation, CI/workflows, startup, runtime, GUI or numerical checks were run.


### CTL-06 — incarnation identity implementation tranche 1 (2026-12-19)
- Architecture owner selected policy C: project clone preserves component incarnation UUIDs; independent fork regenerates UUIDs through one atomic map across every Control-owned reference. The semantic `component_id` remains stable. Approved contract is recorded in `docs/architecture/CONTROL_COMPONENT_INSTANCE_IDENTITY_CONTRACT.md`.
- Core `LogicComponentRecord` now owns a validated immutable UUID; LogicEngine exposes active identity; Ladder element references carry it and restore preserves it. AddControlComponent allocates the UUID at immutable command construction; the Application service passes it into Core. Application read models expose it; RemoveControlComponent accepts an expected UUID and the service rejects mismatches. Removal undo and in-place replacement rollback restore the original UUID.
- Control persistence now writes nested schema v2 with component and Ladder-reference UUIDs. Schema v1 loads through deterministic UUIDv5 migration scoped to project/program/component; migrated configurations save as v2. V2 Ladder-reference mismatch and duplicate component UUID checks fail closed.
- Added source regressions in `tests/core/control/test_component_incarnation_identity.py`; no tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run. Remaining: endpoint/action-binding reference propagation, stale-safe UI command/selection callers, atomic fork remapping and full CTL-06 journey acceptance.


### CTL-06 — incarnation identity implementation tranche 2 (2026-12-19)
- `LogicConnection` and `LogicDependency` now carry source and target component incarnation UUIDs. Core resolves and validates active UUIDs; stale endpoint reuse is rejected. Connection-derived dependencies preserve connection endpoint UUIDs. Explicit dependency removal accepts expected UUIDs.
- Application connection read models expose endpoint identities. Connect/disconnect command envelopes accept UUIDs; LadderInteraction captures the source UUID at gesture start, rejects replacement before commit, and sends both endpoint UUIDs. Disconnect undo recreates the exact original identity pair.
- Action bindings persist `source_component_instance_id`; Application authoring validates it, read models expose it, and removal supports an expected source UUID. Runtime action binding normalizes identity-less legacy in-memory bindings to the active UUID and rejects explicit stale UUIDs.
- Nested Control schema v2 persists all connection, dependency and action-binding source identities; v2 rejects missing identities, while v1 migration derives references from deterministic component UUIDs. Configuration validation checks current identity on all such references.
- Regression source expanded for stale endpoint reuse, reference round-trip and missing v2 identity rejection. Tests authored only, not run. Canvas selection now carries the exact endpoint UUID pair into the shared selection key and stale disconnect preflight. ControlConfiguration now implements detached clone-preserve and independent-fork-remap operations across every Control-owned component identity reference. Remaining: wire them into whole-project duplication and complete lifecycle/save-reopen acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks run.


### CTL-06 — canvas connection selection incarnation fence (2026-12-19)
- _ControlConnectionItem now carries both endpoint component incarnation UUIDs in addition to its semantic connection tuple. ControlCanvas.connection_incarnation_identity() resolves the pair from the current immutable Control read model; hit existence is now backed by the same identity-bearing lookup.
- LadderInteraction stores selected_connection_instance_ids alongside the semantic tuple. The shared SelectionManager receives the semantic connection identity plus both UUIDs, so removing/re-adding a component under the same semantic ID produces a distinct selection identity. The Inspector callback retains its existing semantic tuple contract but is invoked only for an accepted selection.
- The disconnect gesture compares the selected UUID pair captured from the canvas projection with the current Application read model before constructing the command. A stale selection is rejected rather than disconnecting a newly recreated connection that happens to reuse endpoint names.
- Added tests/ui/test_control_connection_incarnation_selection.py for graphics-item identity, selection-manager identity, and stale-selection rejection. Tests are authored only; not run.
- Control aggregate clone/fork UUID mapping is now implemented; whole-project package duplication integration remains open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-06 — Control clone/fork identity mapping (2026-12-19)
- Added ControlConfiguration.clone_for_project(project_id): produces a detached Control aggregate for a new project identity while preserving every component incarnation UUID (clone policy).
- Added ControlConfiguration.fork_for_project(project_id): creates one old-to-new UUID mapping and applies it to component records, Ladder element references, logical connection endpoints, explicit dependency endpoints, and action-binding source references. Semantic component IDs, rung IDs, action IDs, equipment IDs and measurement-channel IDs remain unchanged.
- Both operations build a detached serialized payload and rehydrate/validate a new ControlConfiguration before returning it; the source aggregate is not mutated. A failed validation therefore cannot publish a partially remapped aggregate.
- Added authored regressions for clone preservation, independent-fork remapping across all Control-owned component references, source immutability, and distinct project identity requirements. Tests were not run.
- Boundary: these APIs implement the Control aggregate clone/fork behavior; they are not yet wired into a whole-project package duplication workflow in ProjectPersistence/ProjectLifecycle. CTL-06 remains IN PROGRESS / UNACCEPTED pending that integration and lifecycle acceptance.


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



### CTL-09 — MeasurementChannel-to-Control signal mapping contract (2026-12-19)
- Integrated the current-base contribution from Madhuri PR #1915 as tests/application/test_control_signal_mapping_measurements.py.
- Added Application-level resolver regressions covering exact MeasurementChannel ID resolution, source provenance preservation, and the absence of direct Core element reads for MeasurementChannel-backed inputs.
- Added fail-closed cases for signal-family mismatch, phase/basis mismatch, unit mismatch (no implicit conversion), unavailable and invalid/unknown quality, timestamp-domain mismatch/missing domain, future and stale samples, missing/invalid publication sequence, missing/invalid freshness ceiling, non-finite engineering values and Boolean-as-analog leakage.
- No production code change was justified in this bounded tranche; the canonical ControlSignalMapping resolver already owns these gates through the Application MeasurementChannel read service.
- Regression source only; not run. CTL-09 remains IMPLEMENTED — UNACCEPTED pending authorized verification and full Control signal-mapping engineer-journey acceptance.
- PR #1915 was based on the exact prior #1696 head but remained Draft and became stale as the canonical branch advanced. Its reviewed test source and CTL-09 register update were selectively integrated; no wholesale merge was performed.


### CTL-06 — whole-project clone/fork package lifecycle integration (2026-12-19)
- Engineer-facing Application API now exposes `duplicate_project(source_path, target_path, mode="clone"|"fork")` through the Application-owned ProjectLifecycleService and ProjectPersistenceService composition.
- The source package is validated before duplication; clone preserves Control component incarnation UUIDs, while independent fork remaps all Control-owned incarnation references using the existing single-map ControlConfiguration contract. Both rebind explicit project_id provenance and create a distinct package without activating it.
- Added source regressions for whole-package clone/fork, component/connection/dependency identity, presentation project provenance, collision/source immutability and Application lifecycle non-activation.
- Evidence status: source authored and fetched back; no tests or GUI journey executed. UI workflow, broader project-domain provenance audit, save/reopen and end-to-end acceptance remain open. CTL-06 remains IMPLEMENTED — UNACCEPTED.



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

 
[2026-12-19 — CTL-06 engineer-facing clone/fork workflow]
- File-surface Clone Project and Fork Project actions are registered in the canonical action catalog and routed through the existing UIActionRouter.
- The composition root only collects the destination path and reports the result; project package duplication remains an Application operation. ProjectWorkspaceApplicationAdapter requires a saved, clean source and delegates to Application.duplicate_project().
- The duplicate is intentionally detached. No active project/document/workspace switch or workspace-change publication occurs.
- Adapter regression source covers delegation and rejection of dirty or unsaved projects. Source only; tests and GUI journey not executed. End-to-end clone/fork save/reopen and identity/provenance acceptance remain OPEN.

[2026-12-19 — CTL-06 Protection runtime provenance correction]
- Clone/fork excludes source-project Protection runtime timer snapshots because their configuration digest and acquisition incarnation cannot be transferred to a new project identity.
- Protection engineering configuration remains present in the duplicate. Runtime timers must be reinitialized; source package state is preserved.
- Regression source covers source save, duplicate/reload, empty duplicate runtime state and unchanged source snapshot. Not executed. Broader project provenance audit and interactive acceptance remain OPEN.

 
[2026-12-19 — CTL-06 dynamic-model activation provenance]
- Clone/fork rewrites project_id and now resets each persisted DynamicMachineModelAssociation.activation_generation to the new project's initial activation scope (1); authored machine-model configuration and machine/bus identities remain intact.
- Extended persistence regression source across clone and fork. It checks new-project scope, initial activation generation, Protection runtime snapshot reset, retained Protection configuration and unchanged source package. Not run.
- Static source audit classified acquisition profiles, temperature instrumentation, wiring inventory, CT transient model definitions and Protection presentation as authored project configuration/presentation; no live adapter/sample/result state is serialized by those payloads.
- Remaining: complete project-domain provenance inventory and authorized save/reopen, GUI and regression acceptance.

[2026-12-19 — Study Case revision provenance across clone/fork]
- Project duplication resets persisted StudyCaseDefinition.source_revision to ProjectRevision() for the new project, while preserving authored Study Case identity, typed configuration and fingerprint. This avoids stale source-project freshness counters crossing the project identity boundary.
- Study Case codec now serializes/deserializes all seven revision dimensions. Added clone/fork regression source for full revision round-trip, new-project rebinding and source preservation. Not run; Study execution, save/reopen and GUI acceptance remain open.

[2026-12-19 — Study Case authored revision and SLD identity persistence]
- Study Case codec now serializes/deserializes case_revision and defaults absent legacy values to 1. Clone/fork preserves authored case_revision and case_fingerprint while resetting source_revision to the duplicate project's initial revision.
- Clone/fork regression now also verifies SLD document_id and active_document_id remain stable while document project_id is rebound, and verifies the source package remains unchanged. Not run.
- Reviewed Madhuri PR #1920: its test/register contribution is based on d0f8be6, 6 commits behind current canonical head. SLD identity coverage was reconciled locally; source_revision-preservation assertion was not adopted because it conflicts with new-project freshness scope. PR remains open for rebase; no wholesale merge.


### Shared shell navigation — Project / Libraries / Reports (2026-12-19)
- Implemented functional navigation aliases for Project (canonical Project Explorer tab), Libraries (existing Equipment Explorer surface) and Reports (Study workspace published-results projection).
- Navigation identity is kept separate from active editor identity so contextual toolbars and discipline-scoped commands remain bound to SLD or Study while the focused shell destination is Project, Libraries or Reports.
- Activation errors do not pre-emptively change the selected navigation destination.
- Source implementation only; interactive route, project dirty-state and GUI acceptance remain open. No tests or runtime checks run.

- Added authored regression source `tests/ui/test_main_window_navigation_aliases.py` covering Project/Reports aliases, preservation across status refresh, and Study/Reports shared editor identity. Not executed.

- Regression source also covers the Libraries alias and confirms it remains selected across canonical SLD project-state refreshes. Test remains unexecuted.


### Protection zones — Application command lifecycle (2026-12-19)
- Added transactional zone create/update/delete commands and a detached Application read API. The service validates project identity, protected-object existence/type, active Relay identities, Breaker trip targets, and canonical Protection element/measurement-binding membership.
- Command handlers use immutable zone payloads and cross-check duplicated command identity metadata. Create/update/delete each register inverse operations for Application transaction rollback and undo history.
- Not accepted: Protection zone UI authoring, topology revision freshness, coverage validation, trip-path/coordination integration, save/reopen and GUI acceptance. No tests or runtime checks run.

- Added authored service regression source `tests/application/test_protection_zone_lifecycle.py` for transactional create/update/delete inverse journals and fail-closed protected-object type, target-existence and Breaker-trip-target validation. Not executed.

- Follow-up integration: zone create/update/delete command IDs are included in Protection runtime recomposition and semantic ProtectionChanged event publication, so existing workspace projections receive the lifecycle event and runtime composition is not left on a prior zone snapshot. UI authoring and zone-aware execution/coverage semantics remain pending. No tests run.

- Added explicit generic-Core-Branch target coverage to the Protection zone regression source. Concrete line/cable TYPE identity and generic `branch` identity are reconciled through the Core Branch abstraction. Test not run.


### CTL-06 — DraftNetwork duplicate provenance (2026-12-19)
- Clone/fork now rebases DraftNetworkCollection and each child snapshot activation_generation to 1 and clears cached validation_state derived from the source Core Network. Pending draft authoring content and stable identities are retained; source package bytes remain unchanged.
- Added raw package regression assertions for both duplicate modes. Tests not executed. Madhuri PR #1922 was selectively integrated and is superseded; no wholesale merge.


### SH-06 event provenance — ElementUpdated producer correction (2026-12-19)
- The Application semantic-event publisher already attached active project ID and activation generation to model-update metadata, but the ElementUpdated constructor previously nested that metadata inside changes and omitted it from the event's top-level payload.
- Updated the immutable event contract to retain the existing changes mapping and expose provenance metadata at the top level; the Application publisher now passes the same metadata explicitly.
- This closes the identified event-attribution gap for model updates. It does not complete SH-06: Control/Protection/Studies/SLD consumer fencing, other event producers, document identity and stale asynchronous-result rejection remain open. Source-only; no tests, imports, compilation, CI, startup, runtime or GUI checks.


[2026-12-19 — Libraries, Reports and cross-workspace integration; latest #1696 head 2bab2d1ef138fb4a69b7fc246204bd1f2c03a8d8]
- Added dedicated Libraries WorkspaceDefinition/Area/LibraryEditor and chrome/menu navigation. Project remains the SLD Explorer focus surface; Libraries no longer aliases the Equipment panel.
- Equipment Library and Model Library read canonical EquipmentRegistry and attached EngineeringParameterDefinition/CreationDefinition schemas. Activation switches to SLD and uses ToolManager. Project Equipment is a read-only Application.read_network projection; project-specific edits remain through PropertiesPanelWidget and Application commands.
- Project identity is (project_id, activation_generation, object_id). Selection hands the exact object ID to SelectionManager and returns to SLD Properties. Project lifecycle and relevant network events refresh inventory; subscriptions dispose with the view.
- Added independent Library Messages panel fed by ApplicationEventMessagesProjection and ValidationProjection. Action failures and targeted diagnostics are mirrored; SLD diagnostic navigation activates SLD before focusing the exact target.
- Reports navigation reuses StudyEditor/ReportsWorkspaceView and StudyProjection identity for live/archive/transient/comparison views; no duplicate result authority.
- Added regression source for workspace registration, model-schema catalogue, project identity selection and ToolManager activation. Tests not executed. Plugin-owned numerical model-family catalogue integration and interactive acceptance remain OPEN.

### Protection producer-epoch and ANSI 24/32 runtime reconciliation (2026-12-19)
- Reconciled the scope of Madhuri PRs #1871, #1876 and #1879 against the current #1696 integration head. Their branches are stale; #1879 is 855 commits behind and cannot be merged directly.
- Canonical source already carries authenticated producer clock epochs through measurement and RelayInput, fences ANSI 24/32 timer continuity to producer incarnations, and has stronger Application-owned typed runtime snapshot persistence/restore validation with project activation and signed disposition boundaries. Older candidate snapshots are not authoritative and were not merged.
- Exported the canonical ANSI 24/32 generator relay settings and relay types through core.protection so public imports match the function catalogue.
- Acceptance remains open: targeted producer restart and failed activation rollback regressions, operated-latch recovery/disposition policy, OEM curves/supervision, and engineering/numerical/field validation. No tests or runtime checks run.


### Libraries provider discovery and model schema inspector (2026-12-19)
- Added a read-only Simulation Providers catalogue using the Application-owned SolverProviderRegistry; provider selection resolves stable provider IDs and does not instantiate solvers from the UI.
- Extended Model Library details to expose the full canonical creation and engineering parameter schema. Shared definitions remain read-only and project mutations remain on ToolManager/Application command paths.
- Corrected navigation to Project Equipment, provider table refresh duplication, and missing provider detail selection binding.
- Source-only reconciliation from PR #1925. Regression tests were not copied or run. Dynamic provider registration refresh, Libraries interactive navigation/detail acceptance and GUI comparison remain open.


### CTL-02 Explorer host injection — 2026-12-19
- `ControlSurfaceHost` now accepts the canonical `ControlWorkspace.editor_explorer` widget and passes it directly into `ControlEditor(explorer=...)` during construction. It no longer relies on replacing a hidden placeholder region after editor creation.
- Composition validates that Control Explorer, Inspector and Status regions are populated before the workspace is activated.
- Source integration is implemented; interactive visibility, project-scoped selection, stale identity handling and engineer-journey GUI acceptance remain open. Routine-level navigation is unavailable because the current Control read model exposes no routine collection. No tests or runtime checks were run.


### CTL-03 ladder middle-button pan correction — 2026-12-19
- Connected `_LadderView` middle-button press/move/release events to the existing `NavigationController` pan lifecycle. The controller already owned fractional scroll-delta handling; the missing view event bridge prevented it from being usable in Control.
- Left-click placement/selection and rung reorder remain distinct. Source-only correction; interactive pan/zoom and canvas navigation acceptance remains pending.


### LIB-03 Line/Cable engineering editor — 2026-12-19
- Added project-scoped Line and Cable editing to Libraries → Project Equipment. Line exposes positive-/zero-sequence R/X, shunt susceptance and rating; Cable exposes length, positive-/zero-sequence R/X/B, voltage/current ratings, thermal limit and conductor count with explicit units.
- The view creates typed engineering intent and delegates validation/command preparation and mutation to Application. Project ID, activation generation and stable object ID are checked and the target is re-resolved before execution. Cable aliases map to canonical schema parameter IDs.
- Line/Cable selection still synchronizes to the canonical SLD Properties Inspector. Empty/filtered project inventory clears stale editor state. Only expected application/validation exceptions are converted to user feedback.
- Partial source implementation only. Manufacturer/nameplate/test provenance, versioned model references, explicit optional-field clearing, save/reopen and interactive GUI acceptance remain open. No tests or runtime checks run.


### LIB-03 explicit optional conductor inventory clearing — 2026-12-19
- The Line/Cable project editor now exposes an explicit opt-in to clear optional physical conductor inventory. It delegates `clear_conductor_system=True` through the existing Application engineering-update preparer and immutable UpdateLine/UpdateCable command; existing transactional services own clearing and undo restoration.
- The checkbox resets on equipment reselection. Empty numeric fields remain unchanged and are not interpreted as deletion.
- V2 manufacturer/nameplate/test provenance remains unimplemented pending an approved V2 data contract; the available lifecycle architecture records this as proposed V3 scope requiring approval.

### SH-06 — SLD background reconciliation activation identity (2026-12-19)
- `SLDUpdateCoordinator.reconcile_background_documents()` now scopes its cached topology fingerprints and diagnostics by project ID, ProjectLifecycle activation generation and Application revision.
- A project reopen or activation-generation change clears prior document diagnostics/fingerprints. The read-model refresh verifies that project and activation identity did not change before publishing the refreshed cache.
- This closes one stale-background-projection reuse path; it does not establish a complete audit of every asynchronous workspace or event producer. Project/document lifecycle and GUI acceptance remain open. No tests or runtime checks were run.

### SH-06 — Control event projection activation identity (2026-12-19)
- ControlUpdateCoordinator now fences event handling and Control read-model publication by active project ID plus ProjectLifecycle activation_generation.
- Explicitly mismatched event metadata is rejected; a delayed close cannot reset a replacement project; activation is rechecked after read_control() before the canvas is updated.
- This closes a stale Control projection path, not the complete asynchronous event-producer audit. GUI and project-transition acceptance remain outstanding. No tests or runtime checks were run.

### SH-06 — DraftNetwork Future cleanup ownership (2026-12-19)
- PropertiesPanelWidget no longer calls Application.abort_async_commit() redundantly after a failed worker Future. The worker's execute_captured_commit() already releases the in-flight guard on every execution exception.
- This prevents a delayed UI callback from clearing a newer commit's application-wide pending state after the original worker has already released its guard. Successful completion and stale project/document rejection remain owned by Application.complete_async_commit(). Acceptance remains pending; no tests or runtime checks were run.

### SH-06 — Motor telemetry activation-scoped projection (2026-12-19)
- Motor telemetry read-model summaries now retain project_id and activation_generation. Publisher forwards those values from StudyCompleted; dashboard queued-event delivery compares both values with the stored summary before chart updates.
- Missing, partial or mismatched provenance is not rendered as active telemetry. This is a UI projection fence; it does not alter solver calculations or engineering result ownership. Other plugin consumers and GUI acceptance remain outstanding. No tests/runtime checks run.

### SH-06 — Protection queued study-event activation identity (2026-12-19)
- ProtectionWorkspace queues study lifecycle events with the project ID and activation generation captured at ingress, then rechecks the same activation and the event's explicit provenance on the Qt owner thread before applying the event.
- Per-study sequence ordering is now scoped by `(project_id, activation_generation, study_id)` and sequence state is retired on ProjectLoaded/ProjectClosed. This prevents delayed events or reused Study Case IDs from crossing project activations.
- Source-only correction; broader consumer audit and interactive project-switch/reopen acceptance remain open. No tests or runtime checks were run.

### SH-06 — Protection diagnostics/status activation-scoped projection (2026-12-19)
- ProtectionDiagnosticsPanel and ProtectionStatusPanel now capture the active project ID and activation generation before their multi-read refresh and revalidate the scope before publishing the resulting text.
- A project switch/reopen during runtime-status, relay/configuration or execution-audit reads causes the stale projection to be discarded. Errors from a superseded activation cannot replace the new project's status.
- Source-only correction; remaining Protection canvas/consumer audit and interactive lifecycle acceptance remain open. No tests or runtime checks were run.

### SH-06 — Protection canvas/Explorer/Inspector activation-scoped projection (2026-12-19)
- Protection canvas, Explorer and Inspector refreshes now capture the active project identity and activation generation before reading Application relay/configuration models and revalidate before rendering.
- A project activation transition during those reads prevents stale scene, inventory or Inspector details from being applied to the replacement project.
- Source-only correction; remaining Protection subpanels/plugin consumers and interactive lifecycle acceptance remain open. No tests or runtime checks were run.

### SH-06 — Protection TCC/coordination study activation-scoped projection (2026-12-19)
- TCC and coordination-study panels capture `(project_id, activation_generation)` before their Application read-model queries and verify the same activation before updating their table, chart or summary projections.
- Stale TCC curves and coordination grades are discarded if project activation changes during the read; stale-scope failures are not presented as current-project diagnostics.
- Source-only correction; binding-editor command lifecycle and remaining plugin consumer audit plus GUI acceptance remain open. No tests or runtime checks were run.

### SH-06 — Protection measurement-binding editor activation fence (2026-12-19)
- Persisted binding inventory is revalidated against the active project activation after its Application read. Create-binding and commissioning commands recheck the editor's captured project ID/generation immediately before execution and avoid publishing a success state after a project switch.
- Stale binding inventory and command callbacks cannot be presented as belonging to a replacement project. Explicit CT/PT/CVT commissioning and binding validations remain unchanged.
- Source-only correction; remaining plugin consumers and interactive project-switch acceptance remain open. No tests or runtime checks were run.

### SH-06 — StudyProjection refresh activation fence (2026-12-19)
- StudyProjection stages Study Case/result read models against a captured `(project_id, activation_generation)` and commits the staged cache only after all reads complete under the same activation.
- ProjectLoaded requires matching event provenance; delayed ProjectClosed events cannot erase Study Cases for a replacement active project.
- Source-only correction; shared Study Results tab and remaining plugin consumer audit plus GUI acceptance remain open. No tests or runtime checks were run.


### SH-06 — selected Study Result and transient presentation activation scope (2026-12-19)
- Live result selection requires the result project ID and activation generation to match the active Application lifecycle. Transient presentation publication repeats the activation/provenance check after its read. Mismatched or superseded data is withheld; SLD result overlay is cleared. Code present — unverified; no runtime/GUI acceptance claimed.


### SH-06 — Reports workspace activation-scoped projections (2026-12-19)
- Reports refresh now fences multi-read live/transient/archive inventories by one active project activation. Archive verification checks activation and report project identity; historical transient inspection and execution comparison recheck activation before publishing. Code present — unverified; no runtime/GUI acceptance claimed.


### SH-06 — Study Cases archive projections activation fence (2026-12-19)
- Archive history/integrity refresh, search, comparison and selection now recheck active project scope before publishing. Historical records are retained across activations of the same project, while cross-project records and stale transient presentations are withheld. Code present — unverified; no runtime/GUI acceptance claimed.


### SH-06 — Element Explorer inventory activation fence (2026-12-19)
- Element List projection now stages live network rows and publishes only if the same active project activation remains current. Explicit event provenance is checked; stale close events cannot clear a newer project's inventory; no-project state clears rows. Code present — unverified; no runtime/GUI acceptance claimed.


### SH-06 — Project Hierarchy activation-scoped projection (2026-12-19)
- Project Explorer hierarchy now publishes only when its workspace snapshot belongs to the active Application project and the same activation remains current after network reads. Delayed ProjectClosed events cannot erase a newer project's hierarchy; inactive project state clears it. Code present — unverified; no runtime/GUI acceptance claimed.


### SH-06 — Selection and validation activation-scoped projections (2026-12-19)
- SLD selection/Properties and validation diagnostics now reject stale lifecycle events and prevent read results from a superseded activation being published. Selection clear/target writes are activation-fenced; validation diagnostics and navigation targets publish only while the captured scope remains current. Code present — unverified; no GUI acceptance claimed.

- Follow-up refinement: batch Inspector/navigation publication rechecks activation; validation diagnostics clear when there is no active project.


### CTL-07 correction — Application-authoritative edit validation (2026-12-19)
- Canonical PR #1696 includes the Action Binding edit command, handler, service and Inspector workflow.
- The public command export is complete. Application rejects malformed update payloads and validates interlock ownership against source component ID and incarnation UUID before mutation.
- Stable binding and component identity are preserved. Undo/redo and user interaction remain unaccepted; regression source is not executed under the current project instruction.
- No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-07 correction — Application-authoritative interlock ownership (2026-12-19)
- Canonical Application update validates action-binding payload types and source incarnation, and rejects interlocks whose source component ID or incarnation UUID does not match the binding source.
- Update command remains immutable; stable binding identity is preserved. Inspector submits edits through Application.execute and refreshes read-model projections after success.
- Source integration only. Interactive editing, undo/redo, project-switch and GUI acceptance remain open. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### CTL-07 Inspector edit ownership correction — 2026-12-19
The Inspector's interlock ownership guard was confirmed on create-binding but missing from action-binding edit. Added an explicit edit-path guard comparing interlock owner component ID and incarnation UUID with the selected component before command dispatch. Focused regression source is present in Panda PR #1933 and deferred from canonical integration under the current no-tests tranche. Application validation remains authoritative. Tests were not executed; selection/refresh, project-switch and undo/redo runtime acceptance remain open.


### CTL-07 action-binding selection refresh — 2026-12-19
Preserved selected action-binding identity across Inspector list refreshes only when both source component ID and incarnation UUID still match the refreshed component. A stale/replaced incarnation clears selection. Focused UI regression source is present in Panda PR #1933 and deferred from canonical integration under the current no-tests tranche. No tests/imports/compilation/CI/startup/runtime/GUI/numerical checks run; interactive selection and complete engineer-journey acceptance remain open.


### SH-06 follow-up — StatusPlugin direct event subscriber activation fence (2026-12-19)
- StatusPlugin retains its separate lightweight status subscription, but its queued `validation.changed` event-specific update now requires exact live Application project ID and activation-generation provenance. Worker-originated notifications from an earlier project activation, or legacy notifications without scope metadata, cannot overwrite the active project's validation status. The normal status refresh remains a read of current authoritative state. Source-level change only; SH-06 remains partial pending broader event producer/consumer audit and project/document GUI acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### SH-06 follow-up — SLD event delivery activation provenance (2026-12-19)
- SLDUpdateCoordinator now rejects queued project-owned SLD events unless payload project_id and activation_generation exactly match the live ProjectLifecycle. This applies before DraftChanged can mutate document-keyed draft projection caches and before model/presentation events can trigger canvas refresh. ProjectClosed is destructive only while no replacement project is active, preventing out-of-order close delivery from clearing the new project's SLD. Static source review only; SH-06 remains partial pending remaining event streams and GUI/project-transition acceptance. No tests/imports/compilation/CI/workflows/startup/runtime/GUI/numerical checks were run.


### Control project-close and asynchronous execution fence — 2026-12-19
Corrected `ProjectClosed` event acceptance: the outgoing event is accepted only when the live lifecycle has no active project; delayed close events are rejected while a replacement project is active. ControlWorkspace now invalidates manual/scheduled execution activation tokens on project reset while retaining Future handles until Application collection, suppressing stale success/error presentation and preserving the Application-owned cancellation/collection contract. Added regression source for close/reset, delayed close, manual and periodic stale futures. No tests/imports/compilation/CI/startup/runtime/GUI checks run.


### Control scheduler pause/resume regression refinement — 2026-12-19
Refined ControlWorkspace scheduler gating: an active paused scheduler remains resumable when no Future is awaiting collection, while a stopped outgoing scheduler session remains gated until its retained Future is drained. Added a regression source case. No tests/imports/compilation/CI/startup/runtime/GUI checks run.


### Stale scheduled-Future drain refinement — 2026-12-19
The scheduler activation-race path now requests Application-owned cancellation and continues polling until the retained Future is collected; stale successful results are ignored without clearing replacement-project output. No tests/imports/compilation/CI/startup/runtime/GUI checks run.
