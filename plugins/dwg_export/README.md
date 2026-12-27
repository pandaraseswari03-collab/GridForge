# GridForge DWG Export Plugin

This optional engineering plugin owns CAD drawing plans, validation, symbol definitions, backend adapters, and export orchestration. It implements GridForge's existing `core.plugin_sdk` lifecycle contract; it does not add a plugin manager, command manager, event bus, engineering model, or Core mutation path.

## Plugin activation

`DWGExportPlugin` is activated explicitly through `EngineeringPluginHost`. The host supplies a `DWGExportConfiguration` in `EngineeringPluginContext.services['dwg_export_configuration']`; that configuration must name an installed ODA File Converter executable and an explicit `SymbolRegistry`. There is no default executable, implicit PATH lookup, default reviewed catalogue, or automatic activation. The plugin exposes its configured `DWGExportService` to its caller and releases its references on shutdown. It does not register Application commands or mutate Core.

```python
from core.plugin_sdk import EngineeringPluginHost
from plugins.dwg_export import DWGExportConfiguration, DWGExportPlugin, SymbolRegistry

plugin = DWGExportPlugin()
host = EngineeringPluginHost(application)
host.activate(
    plugin,
    services={
        "dwg_export_configuration": DWGExportConfiguration(
            executable=oda_executable,
            symbol_registry=SymbolRegistry(reviewed_definitions),
        )
    },
)
# A caller may use plugin.export_service with a validated DrawingPlan.
# host.deactivate(plugin.plugin_id) owns teardown.
```

The plugin is an engineering plugin, not a `ui.plugins` composition plugin. UI adapters may call it through the existing plugin host/context boundary; the CAD implementation remains outside `core` and `ui`.

## Implemented foundation

- Immutable, versioned `DrawingPlan` and `DrawingEntity` DTOs with stable GridForge entity IDs, canonical entity ordering and deterministic JSON serialization.
- Plugin-level plan validation and backend format/result checks, including project/source/revision/document provenance returned with each export result.
- Top-level DrawingPlan serialization carries source kind, source ID and (for SLD) an explicit source document ID; the export service rejects backend results that lose or alter that provenance.
- Schema-versioned, catalogue-versioned `SymbolRegistry` definitions with stable IDs, definition versions, explicit base points and vector primitives. A deterministic content fingerprint detects builder/backend registry drift even when version labels match.
- Export resolution is fail-closed for unreviewed symbols. Reviewed definitions require reviewer, ISO review date, review-evidence reference and standard reference; these are recorded provenance fields, not authenticated evidence or certification.
- An optional ODA File Converter backend using `ezdxf` for DXF staging and a separately installed, explicitly configured converter for DWG output.
- Stable entity identity and bounded metadata are written as GRIDFORGE XDATA. The complete deterministic export manifest is stored once in the DXF drawing root dictionary as a GRIDFORGE/EXPORT_MANIFEST XRECORD, so empty drawings also carry plan, registry, coordinate-mapping, backend and target-version provenance. Each entity XDATA carries the manifest SHA-256 rather than duplicating the full manifest. Entity XDATA payloads above the safe 15,000-byte budget fail closed. The manifest binds the canonical drawing-plan SHA-256, exact symbol-registry fingerprint/schema/catalogue, one consistent reviewed coordinate-mapping fingerprint and its details, source revision/document, backend and target DWG version. SLD plans fail closed if empty or if mapping provenance is missing, incomplete, mixed with untransformed entities, or conflicting. Empty SLD drawings currently fail closed because transform evidence is entity-bound; plan-level mapping provenance for a zero-entity drawing is not yet modeled. After ODA creates the DWG, the backend converts that DWG back to a temporary DXF with the configured ODA executable and verifies the root-dictionary XRECORD digest, manifest JSON/entity count, unique modelspace GridForge entity IDs, and each entity's XDATA manifest digest before atomic publication. This is a same-tool round-trip integrity check, not an independent DWG parser or proof of preservation through third-party CAD conversion/editing.
- ODA publication uses unique staging files, a timeout, process status checks, DWG signature checks and atomic replacement.
- The optional Python extra is installed with `pip install -e '.[dwg-export]'`; ODA File Converter is installed and configured separately. Neither dependency is required by the base GridForge installation.

### Detached catalogue assembly and coverage

`SymbolCatalogueEntry` is a plugin-owned, detached input record. `assemble_unreviewed_symbol_definitions()` converts only supported LINE, CIRCLE and RECT primitives into CAD-neutral definitions. It carries the profile, stable ID, base point and named anchors, and always creates definitions with `review_status="unreviewed"`. It cannot create review evidence or enable export.

All source coordinates are converted into millimetres using an explicit positive `unit_to_mm` factor. Non-mm source units additionally require a `unit_mapping_reference`; the original unit label, factor and reference are retained in the definition, registry fingerprint and review digest. The reference is an auditable identifier supplied by the curator, not proof that the conversion is correct. A conversion factor must be independently established before use.

`symbol_catalogue_coverage()` reports the required profile/ID slots, present definitions, missing slots and unreviewed slots. Its `export_candidate` flag is only a completeness/status indicator; the evidence-gated `build_reviewed_symbol_registry()` remains mandatory before export.

### SLD symbol geometry and terminal anchors

The registry definition carries a separate immutable `terminal_anchors` mapping in local symbol coordinates. Those named coordinates are retained on each exported INSERT as `symbol_terminal_anchors`; they are not converted into electrical connectivity and do not replace persisted endpoint references. Anchor coordinates participate in both the review geometry digest and registry fingerprint, so changing a terminal location invalidates the reviewed geometry binding.

`convert_sld_catalogue_primitives()` is a detached mapping adapter for explicit LINE, CIRCLE and RECT source records. RECT bounds `(x, y, width, height)` become a closed four-vertex LWPOLYLINE in the same local coordinate frame; the original rectangle bounds are retained as metadata. The adapter requires an explicit source-unit label. Millimetre input uses factor 1; other units require an explicit positive `unit_to_mm` factor and a unit-mapping reference. The built-in SLD catalogue currently declares logical dimensions, not millimetres, so it cannot be passed through this adapter until an independently reviewed unit mapping is supplied. Text primitives are rejected because the current source text bounding-box alignment cannot be proven equivalent to CAD TEXT baseline placement. Unknown primitive kinds and ambiguous field sets fail closed.

This adapter does not import the UI symbol package, certify the source glyphs, or change a definition's review status. Converted geometry remains unreviewed until the source, standard edition, license terms, review record and exact geometry digest are independently supplied.

## SLD snapshot boundary

The renderer-independent DTOs live in `core.application.sld_export_snapshot`. They contain project/document identity, source revision, coordinate-system and unit labels, stable node/equipment IDs, symbol identity/profile inputs, placement/transforms, engineering attributes/units, explicit connection identity/endpoints, authored route points and persisted annotations.

`ui.canvas.sld_export_snapshot_adapter.SLDExportSnapshotCapture` is the lifecycle-side adapter. It reads the active `SLDDocument` through the existing `DocumentManager`, uses `SLDCanvasProjection` to detach persisted presentation, and checks project/document identity, Application revision and serialized document content before and after capture. The plugin consumes only the detached DTO and does not import UI packages.

**Consistency limitation:** these checks are fail-closed before/after guards, not an atomic snapshot or a lock. Capture must be invoked from the serialized workspace/document lifecycle operation. The current implementation does not prove atomicity against concurrent mutation outside that serialization boundary. If the revision, active document, project, or serialized SLD document changes during capture, export is rejected.

SLD coordinates are captured as `sld-unit` in the `sld-document-local` coordinate system and are never silently treated as millimetres. `SLDProjectionDrawingSnapshotAdapter.capture()` now requires an explicit `SLDCoordinateTransform`. The transform declares the exact source coordinate system and unit, a positive uniform millimetres-per-source-unit factor, world-origin translation, planar rotation, reviewer, ISO review date, review-evidence reference, and an externally pinned SHA-256 review fingerprint. The fingerprint is recomputed when applying the mapping and again during plan validation; it binds the mapping parameters to the reviewed digest but is not a digital signature or authentication of the reviewer/evidence. A source declaration mismatch, missing evidence, non-finite value, or unsupported primitive fails closed. It transforms symbol insertion points and rotations, connection route points, annotation positions/heights, and supported CAD primitive geometry, while recording mapping provenance on every transformed entity. Plan validation independently checks the exact SLD mapping field set, declared source and target frames/units, positive finite scale, finite rotation and origin, review identity/date/reference, the pinned mapping fingerprint, and consistency of the complete mapping across all entities; direct DrawingPlan callers cannot substitute arbitrary coordinate metadata. Symbol INSERT scales remain dimensionless and unchanged; registry block primitives and base points remain local millimetre geometry and are not transformed with the SLD document. The resulting export snapshot is labelled `world` / `mm`; the source SLD document and Core remain unchanged. No site-specific mapping or conversion factor is bundled, so a real reviewed mapping must be supplied by the host before any production SLD export can be enabled. Empty SLD drawings currently fail closed because mapping evidence is attached to emitted entities; plan-level mapping provenance for a zero-entity drawing is not yet modeled.

## Separate SLD and Control drawings

A `DrawingPlan` and its source snapshot represent exactly one drawing type. An SLD plan is explicitly labelled `sld`; an SLD source snapshot cannot be relabelled as Control. A Control source snapshot is explicitly labelled `control`; it cannot be relabelled as SLD. SLD and Control are never combined in one plan, DWG, or manifest. The two outputs may share project/revision provenance and be delivered together by a package coordinator, but they remain independent drawings.

`ControlProjectionDrawingSnapshotAdapter` captures the authoritative `Application.read_control()` / `ControlProgramReadModel` contract. That model is produced from the persisted project-owned `ControlConfiguration` and carries ordered/enabled rungs, component identities/types/configuration and ports, logical signal connections, explicit execution dependencies, action bindings, interlocks, and dynamic associations. The adapter checks active project identity, Application revision, and project activation generation before and after capture. Its entity-builder callback receives only the Control read model and selected symbol profile; the adapter never reads `ControlCanvas`, UI graphics coordinates, or SLD topology.

`ControlDrawingEntityBuilder` converts persisted rung order, component positions and logical signal connections into a separate ladder drawing. Its `ControlDrawingLayout` is DWG-plugin-owned and explicitly parameterized in millimetres; it does not import the Qt `LadderGeometryPolicy`. Component types require an explicit type-to-symbol mapping, and each reviewed symbol definition must provide named `input:<port>` and `output:<port>` anchors. Missing mappings, definitions or anchors fail closed. Logical connections are rendered as explicitly labelled straight display chords because the Control read model persists connectivity but not authored route bends; these chords are not physical wire-route claims. The builder output is labelled `control-ladder-local` / `mm` before transformation. `ControlProjectionDrawingSnapshotAdapter.capture()` now requires an explicit `ControlCoordinateTransform`; it applies a rigid millimetre-to-millimetre translation and planar rotation and emits only `world` / `mm` snapshots. The mapping requires a stable ID/version, reviewer, ISO review date, evidence reference, and an externally pinned SHA-256 review fingerprint. The fingerprint is recomputed when applying the mapping and again during plan validation; double transformation, mixed mapping fingerprints, missing provenance, and edited provenance fail closed. The transform does not scale geometry or modify symbol-local terminal anchors, block geometry, or dimensionless INSERT scales. This digest binds the recorded mapping data to its review fingerprint; it is not a digital signature or independent authentication of the reviewer/evidence. A production caller must still supply a genuinely reviewed site-specific mapping. Empty Control drawings currently fail closed because transform evidence is bound to emitted entities; plan-level mapping provenance for a zero-entity drawing is not yet modeled.

## Supported CAD primitives

The current backend supports LINE, CIRCLE, ARC, TEXT, LWPOLYLINE and registry-backed INSERT. A drawing plan declares both its coordinate-system identifier and units; the ODA backend currently accepts only coordinate_system=`world` with units=`mm`. Other coordinate systems require an explicit, reviewed transformation before export. Geometry validation is performed before backend writes, including primitive-specific field sets and CAD layer-name constraints. Unsupported primitives and missing symbol definitions fail closed. INSERT geometry.insert is the target location of the symbol definition base point; the registry definition supplies the local block base point, and scale/rotation are applied by the CAD INSERT transform.

Persisted symbol instances are represented as INSERT entities. Explicit persisted SLD connections are represented as polylines. A persisted connection ID establishes the relationship; geometric proximity, overlap and snapping are never used to infer connectivity. Persisted route points are interior bends: the exported polyline includes the source node position, every authored bend in order, and the target node position. Consecutive duplicate coordinates are removed without changing non-consecutive return-path points. If no route points were authored, node positions form an explicitly identified display chord for that already-persisted connection. Transient study-result annotations are not exported as persisted document annotations.

## Symbol profiles and standards

The registry has an explicit schema version and catalogue version; each symbol has a semantic definition version. It supports ANSI/IEEE and IEC 60617 profile keys. Definitions are keyed by profile and stable symbol ID, and their CAD block names are stable for a particular definition version. Export resolution rejects unreviewed definitions. A reviewed definition must carry a reviewer, ISO review date, review-evidence reference and standard reference; both references are recorded provenance only and are not authenticated or certified. SLD INSERT metadata records the definition, registry-schema and catalogue versions; the ODA backend rejects a registry whose versions do not match the versions captured by the builder. Review status does not certify conformance to ANSI/IEEE, IEC 60617 or any other standard. No complete catalogue is shipped and no standards-conformance assessment is claimed. Add definitions only after their source geometry and review evidence are supplied.

## Evidence-gated symbol catalogue ingestion

`plugins.dwg_export.symbol_catalogue` provides a CAD-plugin-owned ingestion boundary; it does not import or depend on the UI symbol package. A caller supplies profile-specific `SymbolDefinition` values and matching immutable `SymbolReviewEvidence` records. Each record binds:

- the canonical symbol ID and ANSI/IEEE or IEC 60617 profile;
- standard authority, identifier, edition and individual symbol reference;
- an HTTPS source URI and explicit license-review reference;
- reviewer, ISO review date and review-record identifier; and
- a SHA-256 digest of the exact local primitive geometry, base point and units.

The builder verifies that evidence and definition agree, rejects geometry drift, duplicate or orphan records, non-canonical IDs, missing provenance and incomplete profile coverage. A complete catalogue requires every supplied canonical ID under both profiles. Partial registries are permitted only when the caller explicitly opts into staged curation; ordinary export still rejects any missing profile/ID pair. The canonical ID inventory is supplied by the caller so the plugin does not create a second authority for SLD equipment identity.

These checks establish traceability and integrity of the supplied records, not the truth of a standard citation, licensing permission, independent engineering approval or standards compliance. The current repository still ships no reviewed profile-specific DWG definitions. Do not populate production catalogue entries with placeholder sources, synthetic review references or copied UI glyphs.

## ODA configuration and limitations

Pass an explicit executable path when constructing `ODAFileConverterBackend`; it does not resolve an arbitrary executable from PATH. The converter is invoked without a shell and with a bounded timeout. A successful exit alone is insufficient: the expected DWG file and version signature are checked before publication.

The multi-drawing `DWGExportWorkflow` stages every selected drawing before publication and records durable recovery-journal states. When a caller supplies `on_published` to commit the Application-owned Drawing Register, it must also supply `on_publish_rollback` for exact compensation if a later journal transition fails. The workflow writes `REGISTER_COMMIT_PENDING` before invoking the commit callback. If any attempted callback or later journal transition fails, the supplied inverse callback is attempted before published files are removed. If compensation is missing or fails, the DWG files are deliberately retained and the journal is marked `RECOVERY_REQUIRED`; new exports remain blocked until an operator reconciles the journal. The callback/compensation pair must be idempotent and scoped only to the corresponding Drawing Register operation, not unrelated project command history. Direct backend calls and workflow publication both refuse to overwrite existing output files.

The implementation currently recognizes target versions ACAD12, ACAD2000, ACAD2004, ACAD2007, ACAD2010, ACAD2013 and ACAD2018. Actual compatibility depends on the separately installed ODA File Converter build and platform. Before publication, the backend converts the generated DWG back to DXF with the same ODA installation and compares a deterministic snapshot of modelspace entity attributes and geometry bound to each GridForge entity ID, block definitions and their geometry, layer records, and `$INSUNITS` with the original DXF. This prevents geometry from being reassigned between otherwise valid entity identities without detection. It separately verifies the drawing manifest and per-entity XDATA provenance. This is a same-tool round-trip regression gate, not an independent DWG parser, standards certification, proof of geometric equivalence in every CAD application, or evidence of compatibility after third-party editing. External CAD interoperability remains unverified.

## Explicitly unsupported

- No complete SLD export workflow is claimed until a reviewed coordinate/unit mapping and a real UI/application caller are supplied. The SLD capture adapter, plugin builder, plan factory and backend are separate contracts; no production user action is wired to orchestrate them yet.
- Control entity construction and the reviewed local-to-world transform contract are implemented from the authoritative `ControlProgramReadModel`; production export still requires the host to supply a genuinely reviewed site-specific mapping and wire a production caller. Control logic/interlocks are never inferred from SLD wiring.
- Protection drawing plans remain deferred. The root currently exposes relay state and relay input-channel read models, plus persisted protection-function, measurement-binding and differential-scheme configuration. The DWG snapshot does not yet capture those authorities together with CT/PT terminal-source associations, scheme membership and action-target identities in one consistent immutable Protection drawing contract. No relationship is inferred from drawing proximity.
- No physical wiring, logical control relationship, protection relationship, junction or terminal is invented.
- No complete standards catalogue, DWG round-trip compatibility or production readiness is claimed.

DXF is only the intermediate representation used by the ODA backend. A DXF file is never reported as a DWG deliverable.


## Plugin boundary

All CAD-specific implementation lives under `plugins.dwg_export`. `core.application.sld_export_snapshot` remains the renderer-independent Application DTO contract, and `ui.canvas.sld_export_snapshot_adapter` remains the lifecycle-side capture adapter. Core does not import the DWG plugin. The plugin does not import Qt or infer electrical meaning from graphics.


### SLD symbol placement and terminal anchors

SLD INSERT placement follows the canonical EquipmentItem transform: local
reflection, uniform scale, then rotation. The DXF block reference preserves
the reviewed block base point; the document-to-world transform applies its
rotated millimetre offset after mapping the node origin, so symbol dimensions
are not accidentally multiplied by the SLD document-unit conversion.

For equipment-to-equipment connections, the builder resolves each explicit
SLD endpoint's terminal role against the reviewed symbol definition. The
connection polyline endpoint is moved from the node origin to that terminal's
instance-transformed local-millimetre anchor. The document mapping rotates
these offsets without applying document-unit scale and records the resolved
world-millimetre anchor positions. Missing or ambiguous terminal roles fail
closed; bus endpoints retain their separate attachment identity and are not
treated as equipment terminals.

The reviewed local anchor map, instance offsets, and resolved world positions
remain export provenance/display geometry only. They do not create or infer
electrical connectivity.

## Export journal recovery

Multi-drawing publication writes schema-version-2 recovery journals under
`.gridforge-export-journal`. The journal retains each staged/final file name,
size, SHA-256 digest, and the complete `ExportResult` provenance needed to
reconstruct the Application callback payload after a process restart.

Recovery is explicit and never runs automatically during plugin activation or
the next export:

```python
from plugins.dwg_export import DWGExportWorkflow

inspections = DWGExportWorkflow.inspect_recovery(output_directory)
for inspection in inspections:
    if not inspection.recoverable:
        # Preserve mismatched, missing, unsupported or ambiguous artifacts.
        continue

    # Complete only after confirming the callback is idempotent by export_id.
    DWGExportWorkflow.recover_journal(
        inspection.journal_path,
        action="complete",
        on_published=idempotent_drawing_register_commit,
    )
```

Use `action="rollback"` to remove only files whose regular-file type, size and
SHA-256 still match the journal. If a Drawing Register commit may have been
attempted, rollback requires an idempotent `on_publish_rollback` Application
compensation callback before any published file is removed. A
`REGISTER_COMMIT_PENDING` journal is inherently ambiguous after interruption:
completion replays the idempotent commit callback, while rollback replays the
idempotent compensation callback. Operators must choose the intended action;
the workflow does not guess.

Schema-version-1 journals do not contain sufficient export-result provenance
for safe callback reconstruction. They remain blocked for manual reconciliation
and are never silently upgraded or automatically deleted. Unknown staging
artifacts, symlinks, missing files and hash mismatches are retained for review.
A completed or rolled-back journal remains as an audit record; only the verified
staging files and an empty staging directory are cleaned up.


## Detached drawing-plan revision comparison

`compare_drawing_plans(before, after)` produces a deterministic, immutable
entity-level difference between two already-captured `DrawingPlan` revisions.
It matches entities only by stable `entity_id`, reports additions/removals and
exact field changes, and separately reports title-block/schema/profile changes.
The comparison rejects different project/source/document/drawing identities
and different coordinate systems or units. Geometry is compared exactly:
there is no tolerance-based matching, geometric snapping, connectivity
inference, or automatic merge.

This is a source-snapshot comparison primitive, not a DWG/DXF file importer or
a persistent multi-page drawing editor. It does not create or mutate Core or
Application engineering state. A later import workflow must first define its
approved parser, provenance, trust and reconciliation boundary.


### Recovery state transition safeguards

Recovery now rejects COMPLETE and ROLLED_BACK journals before invoking callbacks or touching files. It validates the journal state against the Drawing Register commit/compensation flags and per-drawing publication flags. A completed compensation is durably recorded as RECOVERY_REQUIRED before artifact deletion, allowing rollback to resume after interruption without replaying the compensation callback. A journal with completed compensation cannot be switched back to completion. These safeguards are source-reviewed only; tests and runtime checks remain pending under the source-only restriction.

## Drawing Manager UI integration

The composition root registers **Tools → General → CAD Export → Drawing Manager…**
through the canonical `UIActionRouter`. The action opens the project-scoped
Application Drawing Register manager; it does not create a second register,
write project files directly, or infer source-document identity.

The manager exposes a **New DWG Export…** action only when the host injects a
configured `dwg_export_workflow` resource. The UI request is immutable and
limited to one drawing type per issue, with a separate drawing number/revision
history for SLD and Control. Only `Preliminary` and `For Review` may be
selected; export publication is not an approval or As-Built transition.

The UI workflow adapter binds `DWGExportWorkflow.execute()` to
`ApplicationDrawingRegisterAdapter.callbacks()`, supplying both the
Application commit and exact compensation callbacks. The workflow remains
responsible for staging/publication and recovery journaling; the Application
command remains the sole Drawing Register mutation boundary.

The export button intentionally remains disabled when the host has not
provided a configured workflow. A production host must supply the validated
ODA backend, reviewed CAD symbol registry, and approved SLD/Control projection
builders before export can be enabled. The GUI and source wiring are
source-reviewed only; no Qt runtime, export, ODA, persistence or engineering
acceptance is claimed here.

The original 18 DWG foundation regression modules from Madhuri PR #19 are
restored under `tests/` on the current continuation baseline. Two compatibility
updates reflect the current contracts: the Application network read model is
not assumed to expose a `project_id` field (project/lifecycle identity and
activation-generation fencing remain authoritative), and atomic publication
tests now assert that existing user files are never overwritten. Control
snapshot tests provide an explicit fingerprint-reviewed coordinate mapping.
These test sources have not been executed.

## Drawing Manager UI integration

The composition root registers **Tools → General → CAD Export → Drawing Manager…**
through the canonical `UIActionRouter`. The action opens the project-scoped
Application Drawing Register manager; it does not create a second register,
write project files directly, or infer source-document identity.

The manager exposes a **New DWG Export…** action only when the host injects a
configured `dwg_export_workflow` resource. The UI request is immutable and
limited to one drawing type per issue, with a separate drawing number/revision
history for SLD and Control. Only `Preliminary` and `For Review` may be
selected; export publication is not an approval or As-Built transition.

The UI workflow adapter binds `DWGExportWorkflow.execute()` to
`ApplicationDrawingRegisterAdapter.callbacks()`, supplying both the
Application commit and exact compensation callbacks. The workflow remains
responsible for staging/publication and recovery journaling; the Application
command remains the sole Drawing Register mutation boundary.

The export button intentionally remains disabled when the host has not
provided a configured workflow. A production host must supply the validated
ODA backend, reviewed CAD symbol registry, and approved SLD/Control projection
builders before export can be enabled. The original 18 DWG regression modules
from Madhuri PR #19 are restored under `tests/`; the NetworkReadModel adapter
contract and no-overwrite publication expectations were reconciled to the
current source. These tests have not been executed.


## Explicit application-host activation contract

DWG export can now be enabled through an explicit, trusted composition API;
the normal application startup remains fail-closed when no configuration is
provided. The composition root accepts both:

- a `DWGExportConfiguration` containing the exact ODA executable path and a
  `SymbolRegistry` whose symbol definitions have review evidence; and
- a `dwg_plan_builder_factory(application)` callback that returns the
  `plan_builder(drawing_type, symbol_profile)` callable.

The public entry points are `build_application(...)` and `main(...)` in
`main.py`. The factory is called only after the canonical Application exists.
It must bind revision-consistent SLD/Control snapshot providers, explicitly
reviewed coordinate transforms, and the approved entity builders. The
composition root does not guess executable paths, symbol mappings, coordinate
scales/origins, or projection semantics.

Internally, `compose_dwg_export_workflow()` activates `DWGExportPlugin`
through the existing `EngineeringPluginHost`, then creates
`DWGExportWorkflow` using the plugin-owned `DWGExportService.export`.
If plan-builder creation fails, the helper compensates plugin activation
through that same host. Application shutdown and recovery retain the same
configuration/factory and use the canonical host lifecycle.

This is an opt-in host integration point, not proof that production CAD inputs
are already approved. Without both arguments the New DWG Export action remains
disabled. No default ODA path, example registry, guessed coordinate transform,
or synthetic engineering projection is installed. Runtime, ODA, GUI, recovery,
persistence and CAD interoperability acceptance remain outstanding.
