# ============================================================
# File: core/persistence/project_persistence.py
# GridForge V2 — Project Persistence Service
# Author: Subhendu Mishra
# ============================================================

"""Canonical ``.gridforge`` project loader/saver."""

from __future__ import annotations
# Author: Subhendu Mishra

import json
import os
import math
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence
from uuid import uuid4

from core.analysis.dynamic_model_association import DynamicMachineModelAssociation
from core.application.project import ProjectContext
from core.application.configuration_review import ConfigurationReviewRecord
from core.application.drawing_register import DrawingRegister
from core.application.instrumentation import ProjectInstrumentationCollection, validate_instrumentation_targets
from core.application.control_fbd_layout import ControlFBDLayout
from core.application.control_runtime_state import ControlRuntimeStateSnapshot
from core.application.ct_commissioning import CTCommissioningEvidence
from core.application.report_document import EngineeringReportDocument
from core.application.revision import ProjectRevision
from core.application.study import StudyCaseDefinition
from core.analysis.power_flow_configuration import PowerFlowStudyConfiguration
from core.analysis.short_circuit_configuration import ShortCircuitStudyConfiguration
from core.analysis.transient_stability import TransientStabilityStudyConfiguration
from core.model.conductor import ConductorThermalEnvironment
from core.solver.short_circuit.fault_types import FaultType
from core.application.control_signal_mapping import ControlSignalMapping
from core.application.draft import DraftNetwork, DraftNetworkCollection
from core.control.configuration import ControlConfiguration
from core.network import Network
from core.protection.project_configuration import ProtectionProjectConfiguration, ProtectionProjectConfigurationSnapshot
from core.application.protection_runtime_state import ProtectionRuntimeStateSnapshot
from core.application.services.validation_service import ValidationService, ValidationSeverity

from .network_serializer import deserialize_network, serialize_network
from .instrument_wiring_serializer import (
    deserialize_instrumentation_wiring,
    serialize_instrumentation_wiring,
)
from .temperature_instrument_serializer import (
    deserialize_temperature_instruments,
    serialize_temperature_instruments,
)
from .acquisition_profile_serializer import (
    deserialize_acquisition_profiles,
    serialize_acquisition_profiles,
)
from .sampling_filter_profile_serializer import (
    deserialize_sampling_filter_profiles,
    serialize_sampling_filter_profiles,
)
from core.model.temperature_instrument import TemperatureInstrumentInventory
from core.model.instrument_wiring import InstrumentationWiringInventory
from core.measurement.ct_saturation import CTExcitationPoint, CTTransientModel
from .migration import ProjectPersistenceMigration, ProjectMigrationError, SLDMigrationError, validate_canonical_sld
from .project_history import ProjectHistoryArchive, ProjectHistoryRecord, ProjectHistorySnapshot
from .project_package import (
    MANIFEST_NAME,
    PACKAGE_VERSION,
    PROJECT_SCHEMA_VERSION,
    PRESENTATION_SCHEMA_VERSION,
    SLD_SCHEMA_VERSION,
    CORE_SERIALIZATION_VERSION,
    CONNECTIVITY_SERIALIZATION_VERSION,
    manifest_path,
    normalize_package_path,
    project_path,
)


@dataclass(frozen=True)
class LoadedProject:
    """Explicit in-memory representation of a loaded project package."""
    context: ProjectContext
    network: Network
    presentation: Mapping[str, Any] | None = None
    presentation_collection: Mapping[str, Any] | None = None
    dynamic_models: tuple[DynamicMachineModelAssociation, ...] = ()
    protection_configuration: ProtectionProjectConfiguration | None = None
    measurement_definitions: tuple[Mapping[str, Any], ...] = ()
    control_configuration: ControlConfiguration | None = None
    control_fbd_layout: Mapping[str, Any] | None = None
    draft_network: DraftNetwork | None = None
    draft_network_collection: DraftNetworkCollection | None = None
    protection_presentation: Mapping[str, Any] | None = None
    control_signal_mapping: ControlSignalMapping | None = None
    study_cases: tuple[StudyCaseDefinition, ...] = ()
    instrumentation_wiring: InstrumentationWiringInventory = InstrumentationWiringInventory()
    temperature_instruments: TemperatureInstrumentInventory = TemperatureInstrumentInventory()
    instrumentation: ProjectInstrumentationCollection | None = None
    configuration_reviews: tuple[ConfigurationReviewRecord, ...] = ()
    acquisition_profiles: tuple[Mapping[str, Any], ...] = ()
    sampling_filter_profiles: tuple[Mapping[str, Any], ...] = ()
    ct_transient_models: tuple[CTTransientModel, ...] = ()
    ct_commissioning_evidence: tuple[CTCommissioningEvidence, ...] = ()
    protection_runtime_state: tuple[Mapping[str, Any], ...] = ()
    engineering_report_documents: tuple[EngineeringReportDocument, ...] = ()
    project_history: ProjectHistoryRecord | None = None
    project_history_archive: ProjectHistoryArchive | None = None
    control_runtime_state: Mapping[str, Any] | None = None
    drawing_register: DrawingRegister | None = None


def _reject_duplicate_json_object_members(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object while rejecting repeated member names at every depth."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object member {key!r}")
        result[key] = value
    return result


class ProjectPersistenceError(RuntimeError):
    """Raised when a project package is invalid or cannot be persisted."""


class ProjectPersistenceService:
    """Load and save the canonical GridForge engineering project package.

    The temporary-directory replacement strategy writes a complete candidate
    package before installation. An interrupted directory replacement leaves
    the previous package in a recoverable sibling backup; load-time recovery
    restores that checkpoint before parsing. File contents are fsync'd before
    replacement. Directory-entry durability remains platform-specific.
    """

    def __init__(self, migration: ProjectPersistenceMigration | None = None) -> None:
        self._migration = migration or ProjectPersistenceMigration()

    def load(self, path: str | Path) -> LoadedProject:
        package = normalize_package_path(path)
        self._recover_interrupted_save(package)
        if not package.is_dir():
            raise ProjectPersistenceError(f"Project package does not exist: {package}")
        manifest = self._read_json(manifest_path(package))
        package_version = manifest.get("package_version")
        if package_version != PACKAGE_VERSION:
            raise ProjectPersistenceError(
                f"Unsupported GridForge package version: {package_version!r}; "
                f"supported package version is {PACKAGE_VERSION}."
            )
        if manifest.get("format") != "GridForgeProject":
            raise ProjectPersistenceError("Invalid GridForge project manifest.")

        raw_project = self._read_json(project_path(package))
        raw_project_schema = raw_project.get("schema", 1)
        try:
            raw_history_data = raw_project.get("history")
            project_history = ProjectHistoryRecord.from_dict(raw_history_data) if raw_history_data is not None else None
            if project_history is not None:
                project_history.verify_snapshot(raw_project)
            raw_archive_data = raw_project.get("history_archive")
            project_history_archive = ProjectHistoryArchive.from_dict(raw_archive_data) if raw_archive_data is not None else None
            if project_history_archive is not None:
                if project_history is None or project_history_archive.head != project_history:
                    raise ValueError("Project history archive head does not match the current history record.")
                project_history_archive.head.verify_snapshot(raw_project)
            elif project_history is not None:
                if project_history.parent_revision_ids:
                    raise ValueError("Project history references parent revisions but the package does not contain their snapshots.")
                legacy_snapshot = {key: value for key, value in raw_project.items() if key not in {"history", "history_archive"}}
                project_history_archive = ProjectHistoryArchive(
                    head_revision_id=project_history.revision_id,
                    revisions=(ProjectHistorySnapshot(project_history, legacy_snapshot),),
                )
            project = self._migration.migrate_project(raw_project)
            migrated_history = raw_project_schema != project.get("schema")
            self._validate_canonical_project_data(project, verify_history=not migrated_history)
            # The history record and archive were verified against the original
            # on-disk snapshot above. A schema migration is a transformed view,
            # not a new authored revision; the next save appends the migrated
            # representation as a new child revision.
            if not migrated_history and project_history is not None:
                project_history.verify_snapshot(project)
            if not migrated_history and project_history_archive is not None:
                project_history_archive.head.verify_snapshot(project)
        except (ProjectMigrationError, SLDMigrationError, TypeError, ValueError) as exc:
            raise ProjectPersistenceError(f"Project migration/validation failed: {exc}") from exc

        context_data = project["project"]
        project_id, name = context_data["project_id"], context_data["name"]
        try:
            drawing_register = DrawingRegister.from_dict(
                project.get("drawing_register", DrawingRegister.empty(project_id).to_dict())
            )
            if drawing_register.project_id != project_id:
                raise ValueError("Drawing Register project_id does not match project metadata.")
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted Drawing Register: {exc}") from exc
        try:
            network = deserialize_network(project["network"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted Network: {exc}") from exc

        presentation_collection = self._normalize_presentation_collection(
            project["presentations"], project_id
        )
        active_id = presentation_collection["active_document_id"]
        documents = presentation_collection["documents"]
        presentation = next(
            (item for item in documents if item["document_id"] == active_id),
            documents[0] if documents else None,
        )
        try:
            dynamic_models = tuple(
                DynamicMachineModelAssociation.from_dict(item, project_id=project_id)
                for item in project["dynamic_models"]
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid dynamic machine model association: {exc}") from exc

        measurement_definitions = project["measurement"]["channels"]
        document_ids = tuple(
            str(item.get("document_id", "")).strip()
            for item in presentation_collection.get("documents", ())
            if isinstance(item, Mapping) and item.get("document_id")
        )
        default_document_id = f"{project_id}:sld"
        if not document_ids:
            document_ids = (default_document_id,)
        active_document_id = presentation_collection.get("active_document_id") or document_ids[0]
        draft_collection_data = project.get("draft_networks")
        legacy_draft_data = project.get("draft_network")
        try:
            if draft_collection_data is not None and legacy_draft_data is not None:
                raise ValueError("Project cannot contain both draft_networks and legacy draft_network.")
            draft_network_collection = DraftNetworkCollection.from_dict(
                draft_collection_data if draft_collection_data is not None else legacy_draft_data,
                project_id=project_id,
                activation_generation=1,
                document_ids=document_ids,
                legacy_document_id=active_document_id,
            )
            active_draft = draft_network_collection.get(active_document_id)
            draft_network = active_draft or DraftNetwork.empty(project_id, 1)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted DraftNetworkCollection: {exc}") from exc

        control_data = project.get("control")
        try:
            raw_fbd_layout = project.get("control_fbd_layout")
            control_fbd_layout = (
                ControlFBDLayout.from_dict(raw_fbd_layout)
                if raw_fbd_layout is not None
                else ControlFBDLayout.from_legacy_control_data(control_data)
            )
            control_fbd_layout.validate_for_control_data(control_data)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted Control FBD layout: {exc}") from exc
        try:
            control_configuration = (
                ControlConfiguration.from_dict(control_data)
                if control_data is not None else ControlConfiguration.empty(project_id)
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid Control configuration: {exc}") from exc
        if control_configuration.project_id != project_id:
            raise ProjectPersistenceError("Control configuration project_id does not match project metadata.")
        control_configuration.validate()
        raw_control_runtime_state = project.get("control_runtime_state")
        try:
            control_runtime_state = (
                ControlRuntimeStateSnapshot.from_dict(raw_control_runtime_state)
                if raw_control_runtime_state is not None else None
            )
            if control_runtime_state is not None:
                control_runtime_state.validate_for_configuration(
                    control_configuration, project_id=project_id
                )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted Control runtime state: {exc}") from exc

        mapping_data = project.get("control_signal_mapping")
        try:
            control_signal_mapping = (
                ControlSignalMapping.from_dict(mapping_data)
                if mapping_data is not None else None
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid Control signal mapping: {exc}") from exc

        protection_data = project.get("protection")
        protection_presentation = project.get("protection_presentation")
        runtime_state_data = project.get("protection_runtime_state", ())
        if not isinstance(runtime_state_data, Sequence) or isinstance(runtime_state_data, (str, bytes)):
            raise ProjectPersistenceError("Protection runtime state must be an array of typed snapshots.")
        try:
            protection_runtime_state = tuple(
                ProtectionRuntimeStateSnapshot.from_dict(item).to_dict()
                for item in runtime_state_data
            )
            if any(item["identity"]["project_id"] != project_id for item in protection_runtime_state):
                raise ValueError("Protection runtime snapshot belongs to a different project.")
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid Protection runtime state: {exc}") from exc
        protection_configuration = None
        if protection_data is not None:
            try:
                protection_configuration = ProtectionProjectConfiguration.from_dict(protection_data)
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(f"Invalid protection configuration: {exc}") from exc

        if protection_runtime_state:
            if protection_configuration is None:
                raise ProjectPersistenceError("Protection runtime state cannot be loaded without its Protection configuration.")
            configured_elements = {item.element_id: item for item in protection_configuration.elements}
            for snapshot_data in protection_runtime_state:
                identity = ProtectionRuntimeStateSnapshot.from_dict(snapshot_data).identity
                configured = configured_elements.get(identity.element_id)
                expected_revision = protection_configuration.create_snapshot(identity.activation_generation).content_identity
                settings = configured.settings if configured is not None else {}
                if (
                    identity.configuration_revision != expected_revision
                    or configured is None
                    or configured.relay_id != identity.relay_id
                    or configured.function_code != identity.function_code
                    or settings.get("generator_id") != identity.generator_id
                ):
                    raise ProjectPersistenceError("Protection runtime snapshot identity does not match the persisted Protection configuration.")

        try:
            study_cases = tuple(
                self._deserialize_study_case(item, project_id=project_id, network=network)
                for item in project.get("study_cases", [])
            )
        except (TypeError, ValueError, KeyError, ProjectPersistenceError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted Study Case definition: {exc}") from exc
        if len({case.study_id for case in study_cases}) != len(study_cases):
            raise ProjectPersistenceError("Persisted Study Cases contain duplicate study identities.")

        try:
            instrumentation_wiring = deserialize_instrumentation_wiring(project["instrumentation_wiring"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted instrumentation wiring inventory: {exc}") from exc
        try:
            temperature_instruments = deserialize_temperature_instruments(project["temperature_instruments"])
            self._validate_temperature_instrument_channels(temperature_instruments, measurement_definitions)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted temperature instrument inventory: {exc}") from exc

        try:
            instrumentation = ProjectInstrumentationCollection.from_mapping(
                project["instrumentation"], project_id=project_id
            )
            validate_instrumentation_targets(instrumentation, network)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted physical instrumentation inventory: {exc}") from exc

        try:
            acquisition_profile_data = deserialize_acquisition_profiles(project["acquisition_profiles"])
            self._validate_acquisition_profile_channels(
                acquisition_profile_data["profiles"], measurement_definitions
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted acquisition profiles: {exc}") from exc

        try:
            sampling_filter_data = deserialize_sampling_filter_profiles(
                project.get("sampling_filter_profiles", {"schema": 1, "bindings": []})
            )
            self._validate_sampling_filter_profile_channels(
                sampling_filter_data["bindings"], measurement_definitions
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted sampling-filter profiles: {exc}") from exc

        try:
            configuration_reviews = tuple(
                ConfigurationReviewRecord.from_dict(item)
                for item in project.get("configuration_reviews", [])
            )
            if any(item.project_id != project_id for item in configuration_reviews):
                raise ValueError("Configuration review record belongs to a different project.")
            record_ids = [item.record_id for item in configuration_reviews]
            element_ids = [item.element_id for item in configuration_reviews]
            if len(record_ids) != len(set(record_ids)) or len(element_ids) != len(set(element_ids)):
                raise ValueError("Configuration review register contains duplicate record or element identities.")
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted configuration review register: {exc}") from exc

        raw_engineering_reports = project.get("engineering_reports", [])
        if not isinstance(raw_engineering_reports, list):
            raise ProjectPersistenceError("Persisted engineering_reports must be an array.")
        try:
            engineering_report_documents = tuple(
                EngineeringReportDocument.from_dict(item)
                for item in raw_engineering_reports
            )
            if any(item.project_id != project_id for item in engineering_report_documents):
                raise ValueError("Engineering report belongs to a different project.")
            report_identities = [item.to_json() for item in engineering_report_documents]
            if len(report_identities) != len(set(report_identities)):
                raise ValueError("Persisted engineering reports contain duplicate identities.")
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid persisted engineering report catalog: {exc}") from exc

        context = ProjectContext(project_id=project_id, name=name, path=package)
        self._validate_project_state(
            context, network, presentation, presentation_collection,
            dynamic_models, protection_configuration, control_configuration,
            measurement_definitions,
        )
        return LoadedProject(
            context=context,
            network=network,
            presentation=presentation,
            presentation_collection=presentation_collection,
            dynamic_models=dynamic_models,
            protection_configuration=protection_configuration,
            measurement_definitions=tuple(dict(item) for item in measurement_definitions),
            control_configuration=control_configuration,
            control_fbd_layout=control_fbd_layout.to_dict(),
            control_runtime_state=(control_runtime_state.to_dict() if control_runtime_state is not None else None),
            control_signal_mapping=control_signal_mapping,
            draft_network=draft_network,
            draft_network_collection=draft_network_collection,
            protection_presentation=protection_presentation,
            study_cases=study_cases,
            instrumentation_wiring=instrumentation_wiring,
            temperature_instruments=temperature_instruments,
            instrumentation=instrumentation,
            configuration_reviews=configuration_reviews,
            acquisition_profiles=tuple(dict(item) for item in acquisition_profile_data["profiles"]),
            sampling_filter_profiles=tuple(dict(item) for item in sampling_filter_data["bindings"]),
            ct_transient_models=self._deserialize_ct_transient_models(
                project.get("ct_transient_models", [])
            ),
            ct_commissioning_evidence=self._deserialize_ct_commissioning_evidence(
                project.get("ct_commissioning_evidence", []), project_id
            ),
            protection_runtime_state=protection_runtime_state,
            engineering_report_documents=engineering_report_documents,
            drawing_register=drawing_register,
            project_history=project_history,
            project_history_archive=project_history_archive,
        )

    def duplicate_project(
        self,
        source_path: str | Path,
        target_path: str | Path,
        *,
        mode: str = "clone",
        name: str | None = None,
        project_id: str | None = None,
    ) -> ProjectContext:
        """Create a detached, validated project-package clone or independent fork.

        A clone preserves Control component incarnation UUIDs. A fork delegates
        one atomic Control-owned UUID remap to ControlConfiguration.fork_for_project.
        All explicit project_id provenance in the canonical package is rebound to
        the new project identity. The source package is never modified and an
        existing destination is never overwritten.
        """
        if mode not in {"clone", "fork"}:
            raise ValueError("mode must be 'clone' or 'fork'.")
        source = normalize_package_path(source_path)
        target = normalize_package_path(target_path)
        if source == target or source in target.parents:
            raise ProjectPersistenceError("Project duplication target must be outside the source package.")
        if target.exists():
            raise ProjectPersistenceError(f"Project duplication target already exists: {target}")

        loaded = self.load(source)
        new_project_id = str(uuid4() if project_id is None else project_id).strip()
        if not new_project_id or new_project_id == loaded.context.project_id:
            raise ValueError("A duplicated project requires a distinct non-empty project_id.")
        new_name = str(name if name is not None else f"{loaded.context.name} Copy").strip()
        if not new_name:
            raise ValueError("Duplicated project name must be non-empty.")

        canonical = self._migration.migrate_project(self._read_json(project_path(source)))
        self._validate_canonical_project_data(
            canonical, verify_history=False
        )
        control_data = canonical.get("control")
        control_copy = None
        if control_data is not None:
            try:
                source_control = ControlConfiguration.from_dict(control_data)
                control_copy = (
                    source_control.clone_for_project(new_project_id)
                    if mode == "clone"
                    else source_control.fork_for_project(new_project_id)
                )
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(f"Unable to duplicate Control configuration: {exc}") from exc

        def rebind_project_identity(value: Any) -> Any:
            if isinstance(value, Mapping):
                return {
                    str(key): (
                        new_project_id if str(key) == "project_id"
                        else rebind_project_identity(item)
                    )
                    for key, item in value.items()
                }
            if isinstance(value, list):
                return [rebind_project_identity(item) for item in value]
            if isinstance(value, tuple):
                return [rebind_project_identity(item) for item in value]
            return value

        duplicated = rebind_project_identity(canonical)
        duplicated["project"]["project_id"] = new_project_id
        duplicated["project"]["name"] = new_name
        # Protection timer snapshots are bound to the source project's
        # configuration digest and acquisition incarnation. They are runtime
        # state, not reusable engineering configuration, so a clone/fork must
        # reinitialize them rather than carry source-project execution identity.
        duplicated.pop("protection_runtime_state", None)
        # FBD RETAIN values are project-scoped runtime state, not cloneable configuration.
        duplicated.pop("control_runtime_state", None)
        # Historical report evidence belongs to the source project, not its clone/fork.
        duplicated.pop("engineering_reports", None)
        # Revision ancestry is project-identity scoped and must not cross clone/fork boundaries.
        duplicated.pop("history", None)
        duplicated.pop("history_archive", None)
        # Dynamic model associations are authored model bindings, but their
        # activation_generation is a lifecycle fencing token. A duplicated
        # package starts a new project-local activation epoch; never inherit
        # the source project runtime generation.
        for association in duplicated.get("dynamic_models", ()):
            if not isinstance(association, dict):
                raise ProjectPersistenceError(
                    "Duplicated dynamic model associations must be canonical objects."
                )
            association["activation_generation"] = 1
        # Study Cases retain authored inputs, but their source revision belongs
        # to the source project revision namespace. Rebind the case to the
        # new project initial revision rather than carrying stale freshness
        # provenance across the project identity boundary.
        # Pending DraftNetwork content is authored project work, but its
        # activation_generation is a runtime fence and validation_state is a
        # cached projection of the source Core Network. Rebase every document
        # snapshot to the new project's initial activation and force validation
        # to be recomputed against the duplicated Network.
        draft_collection = duplicated.get("draft_networks")
        if draft_collection is not None:
            if not isinstance(draft_collection, dict):
                raise ProjectPersistenceError("Duplicated DraftNetworkCollection must be a canonical object.")
            draft_documents = draft_collection.get("documents")
            if not isinstance(draft_documents, list):
                raise ProjectPersistenceError("Duplicated DraftNetworkCollection documents must be an array.")
            draft_collection["activation_generation"] = 1
            for entry in draft_documents:
                if not isinstance(entry, dict):
                    raise ProjectPersistenceError("Duplicated DraftNetworkCollection entries must be objects.")
                draft_network = entry.get("draft_network")
                if not isinstance(draft_network, dict):
                    raise ProjectPersistenceError("Duplicated DraftNetwork entry must contain a canonical snapshot.")
                draft_network["activation_generation"] = 1
                draft_network["validation_state"] = {}

        for study_case in duplicated.get("study_cases", ()):
            if not isinstance(study_case, dict):
                raise ProjectPersistenceError("Duplicated Study Cases must be canonical objects.")
            revision = study_case.get("source_revision")
            if not isinstance(revision, dict):
                raise ProjectPersistenceError("Duplicated Study Case source_revision must be an object.")
            for revision_name in (
                "model_revision", "topology_revision", "presentation_revision",
                "persisted_revision", "instrumentation_revision",
                "protection_equipment_revision", "protection_configuration_revision",
            ):
                revision[revision_name] = 0
        if control_copy is not None:
            duplicated["control"] = control_copy.to_dict()
        self._validate_canonical_project_data(duplicated)

        target.parent.mkdir(parents=True, exist_ok=True)
        temporary: Path | None = Path(tempfile.mkdtemp(prefix=f".{target.name}.", dir=target.parent))
        try:
            self._write_json(temporary / MANIFEST_NAME, {
                "format": "GridForgeProject",
                "package_version": PACKAGE_VERSION,
            })
            self._write_json(temporary / "project.json", duplicated)
            if target.exists():
                raise ProjectPersistenceError(f"Project duplication target already exists: {target}")
            os.replace(temporary, target)
            temporary = None
        except Exception:
            if temporary is not None and temporary.exists():
                shutil.rmtree(temporary, ignore_errors=True)
            raise
        return ProjectContext(project_id=new_project_id, name=new_name, path=target)

    def save(self, context: ProjectContext, network: Network,
             presentation: Mapping[str, Any] | str | Path | None = None,
             path: str | Path | None = None,
             *, dynamic_models: Sequence[DynamicMachineModelAssociation] = (),
             protection_configuration: ProtectionProjectConfigurationSnapshot | None = None,
             measurement_definitions: Sequence[Mapping[str, Any]] = (),
             control_configuration: ControlConfiguration | None = None,
             control_runtime_state: ControlRuntimeStateSnapshot | Mapping[str, Any] | None = None,
             control_signal_mapping: ControlSignalMapping | None = None,
             draft_network: DraftNetwork | None = None,
             draft_network_collection: DraftNetworkCollection | None = None,
             protection_presentation: Mapping[str, Any] | None = None,
             presentation_collection: Mapping[str, Any] | None = None,
             study_cases: Sequence[StudyCaseDefinition] = (),
             instrumentation_wiring: InstrumentationWiringInventory | None = None,
             temperature_instruments: TemperatureInstrumentInventory | None = None,
             instrumentation: ProjectInstrumentationCollection | None = None,
             configuration_reviews: Sequence[ConfigurationReviewRecord] = (),
             acquisition_profiles: Sequence[Mapping[str, Any]] = (),
             sampling_filter_profiles: Sequence[Mapping[str, Any]] = (),
             ct_transient_models: Sequence[CTTransientModel] = (),
             ct_commissioning_evidence: Sequence[CTCommissioningEvidence] = (),
             protection_runtime_state: Sequence[Mapping[str, Any]] = (),
             engineering_report_documents: Sequence[EngineeringReportDocument] = (),
             drawing_register: DrawingRegister | Mapping[str, Any] | None = None,
             control_fbd_layout: Mapping[str, Any] | None = None,
             project_history: ProjectHistoryRecord | None = None,
             project_history_archive: ProjectHistoryArchive | None = None,
             history_parent_revision_ids: tuple[str, ...] | None = None) -> ProjectHistoryArchive:
        if path is None:
            path = presentation
            presentation = None
        if path is None:
            raise TypeError("path is required.")
        if not isinstance(context, ProjectContext):
            raise TypeError("context must be a ProjectContext.")
        if drawing_register is None:
            drawing_register = DrawingRegister.empty(context.project_id)
        elif isinstance(drawing_register, Mapping):
            drawing_register = DrawingRegister.from_dict(drawing_register)
        if not isinstance(drawing_register, DrawingRegister):
            raise TypeError("drawing_register must be a DrawingRegister or canonical mapping.")
        if drawing_register.project_id != context.project_id:
            raise ProjectPersistenceError("Drawing Register project_id does not match the project being saved.")
        if not isinstance(engineering_report_documents, Sequence) or isinstance(engineering_report_documents, (str, bytes)):
            raise TypeError("engineering_report_documents must be a sequence of EngineeringReportDocument values.")
        if any(not isinstance(item, EngineeringReportDocument) for item in engineering_report_documents):
            raise TypeError("engineering_report_documents contains an invalid report document.")
        if any(item.project_id != context.project_id for item in engineering_report_documents):
            raise ProjectPersistenceError("engineering_report_documents contains a report for a different project.")
        report_identities = [item.to_json() for item in engineering_report_documents]
        if len(report_identities) != len(set(report_identities)):
            raise ProjectPersistenceError("engineering_report_documents contains duplicate report identities.")
        if not isinstance(network, Network):
            raise TypeError("network must be a Network.")
        if instrumentation is None:
            instrumentation = ProjectInstrumentationCollection(context.project_id)
        if not isinstance(instrumentation, ProjectInstrumentationCollection):
            raise TypeError("instrumentation must be a ProjectInstrumentationCollection.")
        if instrumentation.project_id != context.project_id:
            raise ProjectPersistenceError("Physical instrumentation project_id does not match the project.")
        try:
            validate_instrumentation_targets(instrumentation, network)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid physical instrumentation targets: {exc}") from exc
        if draft_network is not None and draft_network_collection is not None:
            raise TypeError("Pass draft_network_collection or legacy draft_network, not both.")
        if draft_network is not None:
            if not isinstance(draft_network, DraftNetwork):
                raise TypeError("draft_network must be DraftNetwork or None.")
            if draft_network.project_id != context.project_id:
                raise ProjectPersistenceError("DraftNetwork project_id does not match the project.")
        if draft_network_collection is not None:
            if not isinstance(draft_network_collection, DraftNetworkCollection):
                raise TypeError("draft_network_collection must be DraftNetworkCollection or None.")
            if draft_network_collection.project_id != context.project_id:
                raise ProjectPersistenceError("DraftNetworkCollection project_id does not match the project.")
        if not isinstance(configuration_reviews, Sequence) or any(
            not isinstance(item, ConfigurationReviewRecord) for item in configuration_reviews
        ):
            raise TypeError("configuration_reviews must be a sequence of ConfigurationReviewRecord values.")
        if any(item.project_id != context.project_id for item in configuration_reviews):
            raise ProjectPersistenceError("configuration_reviews contains a record for a different project.")
        review_record_ids = [item.record_id for item in configuration_reviews]
        review_element_ids = [item.element_id for item in configuration_reviews]
        if len(review_record_ids) != len(set(review_record_ids)) or len(review_element_ids) != len(set(review_element_ids)):
            raise ProjectPersistenceError("configuration_reviews contains duplicate record or element identities.")
        if not isinstance(ct_commissioning_evidence, Sequence) or isinstance(ct_commissioning_evidence, (str, bytes)) or any(
            not isinstance(item, CTCommissioningEvidence) for item in ct_commissioning_evidence
        ):
            raise TypeError("ct_commissioning_evidence must be a sequence of CTCommissioningEvidence values.")
        if any(item.project_id != context.project_id for item in ct_commissioning_evidence):
            raise ProjectPersistenceError("ct_commissioning_evidence contains evidence for a different project.")
        evidence_ids = [item.evidence_id for item in ct_commissioning_evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ProjectPersistenceError("ct_commissioning_evidence contains duplicate evidence identities.")
        if presentation is not None and not isinstance(presentation, Mapping):
            raise TypeError("presentation must be a mapping or None.")
        if presentation_collection is not None and not isinstance(presentation_collection, Mapping):
            raise TypeError("presentation_collection must be a mapping or None.")
        if protection_presentation is not None and not isinstance(protection_presentation, Mapping):
            raise TypeError("protection_presentation must be a mapping or None.")
        if not isinstance(dynamic_models, Sequence):
            raise TypeError("dynamic_models must be a sequence.")
        if any(not isinstance(item, DynamicMachineModelAssociation) for item in dynamic_models):
            raise TypeError("dynamic_models contains an invalid association.")
        if any(item.project_id != context.project_id for item in dynamic_models):
            raise ProjectPersistenceError("dynamic_models contains an association for a different project.")
        if len({(item.project_id, item.activation_generation) for item in dynamic_models}) > 1:
            raise ProjectPersistenceError("dynamic_models contains mixed project-generation provenance.")
        protection_snapshot = protection_configuration
        if protection_snapshot is not None:
            if not isinstance(protection_snapshot, ProtectionProjectConfigurationSnapshot):
                raise TypeError("protection_configuration must be an immutable ProtectionProjectConfigurationSnapshot or None.")
            if protection_snapshot.project_id != context.project_id:
                raise ProjectPersistenceError("Protection snapshot project_id does not match the project.")
            # Rehydrate only the detached snapshot payload for cross-domain
            # validation. Never serialize or inspect the live aggregate here.
            try:
                protection_configuration = ProtectionProjectConfiguration.from_dict(protection_snapshot.to_dict())
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(f"Invalid Protection snapshot payload: {exc}") from exc
        if canonical_protection_runtime_state:
            if protection_configuration is None:
                raise ProjectPersistenceError("Protection runtime state cannot be saved without its Protection configuration.")
            configured_elements = {item.element_id: item for item in protection_configuration.elements}
            for snapshot_data in canonical_protection_runtime_state:
                identity = ProtectionRuntimeStateSnapshot.from_dict(snapshot_data).identity
                configured = configured_elements.get(identity.element_id)
                expected_revision = protection_configuration.create_snapshot(identity.activation_generation).content_identity
                settings = configured.settings if configured is not None else {}
                if (
                    identity.configuration_revision != expected_revision
                    or configured is None
                    or configured.relay_id != identity.relay_id
                    or configured.function_code != identity.function_code
                    or settings.get("generator_id") != identity.generator_id
                ):
                    raise ProjectPersistenceError("Protection runtime snapshot identity does not match the saved Protection configuration.")
        if not isinstance(measurement_definitions, Sequence) or any(
            not isinstance(item, Mapping) for item in measurement_definitions
        ):
            raise TypeError("measurement_definitions must be a sequence of mappings.")
        if not isinstance(protection_runtime_state, Sequence) or isinstance(protection_runtime_state, (str, bytes)):
            raise TypeError("protection_runtime_state must be a sequence of typed snapshot mappings.")
        canonical_protection_runtime_state = tuple(
            ProtectionRuntimeStateSnapshot.from_dict(item).to_dict()
            for item in protection_runtime_state
        )
        if any(item["identity"]["project_id"] != context.project_id for item in canonical_protection_runtime_state):
            raise ProjectPersistenceError("Protection runtime state contains a snapshot for another project.")
        if control_configuration is not None:
            if not isinstance(control_configuration, ControlConfiguration):
                raise TypeError("control_configuration must be ControlConfiguration or None.")
            if control_configuration.project_id != context.project_id:
                raise ProjectPersistenceError("Control configuration project_id does not match the project.")
            control_configuration.validate()
        canonical_control_runtime_state = None
        if control_runtime_state is not None:
            try:
                canonical_control_runtime_state = (
                    control_runtime_state
                    if isinstance(control_runtime_state, ControlRuntimeStateSnapshot)
                    else ControlRuntimeStateSnapshot.from_dict(control_runtime_state)
                )
                canonical_control_runtime_state.validate_for_configuration(
                    control_configuration, project_id=context.project_id
                )
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(f"Invalid Control runtime state for persistence: {exc}") from exc
        try:
            canonical_fbd_layout = (
                ControlFBDLayout.from_dict(control_fbd_layout)
                if control_fbd_layout is not None
                else ControlFBDLayout.from_legacy_control_data(
                    control_configuration.to_dict() if control_configuration is not None else None
                )
            )
            canonical_fbd_layout.validate_for_control_data(
                control_configuration.to_dict() if control_configuration is not None else None
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid Control FBD layout for persistence: {exc}") from exc
        if control_signal_mapping is not None and not isinstance(control_signal_mapping, ControlSignalMapping):
            raise TypeError("control_signal_mapping must be ControlSignalMapping or None.")
        if instrumentation_wiring is not None and not isinstance(instrumentation_wiring, InstrumentationWiringInventory):
            raise TypeError("instrumentation_wiring must be an InstrumentationWiringInventory or None.")
        if instrumentation_wiring is None:
            instrumentation_wiring = InstrumentationWiringInventory()
        if temperature_instruments is not None and not isinstance(temperature_instruments, TemperatureInstrumentInventory):
            raise TypeError("temperature_instruments must be a TemperatureInstrumentInventory or None.")
        if temperature_instruments is None:
            temperature_instruments = TemperatureInstrumentInventory()
        if not isinstance(study_cases, Sequence) or any(
            not isinstance(item, StudyCaseDefinition) for item in study_cases
        ):
            raise TypeError("study_cases must be a sequence of StudyCaseDefinition values.")
        if any(item.project_id != context.project_id for item in study_cases):
            raise ProjectPersistenceError("study_cases contains a definition for a different project.")
        if len({item.study_id for item in study_cases}) != len(study_cases):
            raise ProjectPersistenceError("study_cases contains duplicate study identities.")

        self._validate_temperature_instrument_channels(temperature_instruments, measurement_definitions)
        try:
            acquisition_profile_data = serialize_acquisition_profiles(acquisition_profiles)
            self._validate_acquisition_profile_channels(
                acquisition_profile_data["profiles"], measurement_definitions
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid acquisition profiles: {exc}") from exc

        try:
            sampling_filter_data = serialize_sampling_filter_profiles(sampling_filter_profiles)
            self._validate_sampling_filter_profile_channels(
                sampling_filter_data["bindings"], measurement_definitions
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid sampling-filter profiles: {exc}") from exc

        target = normalize_package_path(path)
        parent = target.parent
        parent.mkdir(parents=True, exist_ok=True)
        try:
            if network.topology_dirty:
                network.rebuild_topology()
            network.validate()
        except Exception as exc:
            raise ProjectPersistenceError(
                f"Project Network failed the persistence validation gate: {exc}"
            ) from exc

        if presentation_collection is not None:
            canonical_collection = self._normalize_presentation_collection(
                presentation_collection, context.project_id
            )
        elif presentation is not None:
            canonical_collection = self._normalize_presentation_collection(
                {
                    "schema": PRESENTATION_SCHEMA_VERSION,
                    "documents": [dict(presentation)],
                    "active_document_id": presentation.get("document_id"),
                },
                context.project_id,
            )
        else:
            canonical_collection = {
                "schema": PRESENTATION_SCHEMA_VERSION,
                "documents": [],
                "active_document_id": None,
            }

        active_id = canonical_collection["active_document_id"]
        documents = canonical_collection["documents"]
        active_presentation = next(
            (item for item in documents if item["document_id"] == active_id),
            documents[0] if documents else None,
        )
        self._validate_project_state(
            context, network, active_presentation, canonical_collection,
            tuple(dynamic_models), protection_configuration, control_configuration,
            measurement_definitions,
        )
        document_ids = tuple(item["document_id"] for item in documents)
        if not document_ids:
            document_ids = (f"{context.project_id}:sld",)
        active_draft_document_id = active_id or document_ids[0]
        if draft_network_collection is not None:
            canonical_draft_collection = DraftNetworkCollection.from_dict(
                draft_network_collection.to_dict(),
                project_id=context.project_id,
                activation_generation=draft_network_collection.activation_generation,
                document_ids=document_ids,
            )
        else:
            legacy_draft_data = draft_network.to_dict() if draft_network is not None else None
            canonical_draft_collection = DraftNetworkCollection.from_dict(
                legacy_draft_data,
                project_id=context.project_id,
                activation_generation=(
                    draft_network.activation_generation if draft_network is not None else 1
                ),
                document_ids=document_ids,
                legacy_document_id=active_draft_document_id,
            )

        project: dict[str, Any] = {
            "schema": PROJECT_SCHEMA_VERSION,
            "project": {"project_id": context.project_id, "name": context.name},
            "network": serialize_network(network),
            "presentations": canonical_collection,
            "dynamic_models": [item.to_dict() for item in dynamic_models],
            "measurement": {"channels": [dict(item) for item in measurement_definitions]},
            "study_cases": [self._serialize_study_case(item) for item in study_cases],
            "instrumentation_wiring": serialize_instrumentation_wiring(instrumentation_wiring),
            "temperature_instruments": serialize_temperature_instruments(temperature_instruments),
            "instrumentation": instrumentation.to_mapping(),
            "acquisition_profiles": acquisition_profile_data,
            "sampling_filter_profiles": sampling_filter_data,
            "configuration_reviews": [item.to_dict() for item in configuration_reviews],
            "ct_transient_models": self._serialize_ct_transient_models(ct_transient_models),
            "ct_commissioning_evidence": [
                item.to_dict() for item in sorted(ct_commissioning_evidence, key=lambda item: item.evidence_id)
            ],
            "engineering_reports": [
                item.to_dict() for item in sorted(engineering_report_documents, key=lambda item: item.to_json())
            ],
            "drawing_register": drawing_register.to_dict(),
        }
        if protection_snapshot is not None:
            project["protection"] = protection_snapshot.to_dict()
        if canonical_protection_runtime_state:
            project["protection_runtime_state"] = [dict(item) for item in canonical_protection_runtime_state]
        if protection_presentation is not None:
            project["protection_presentation"] = dict(protection_presentation)
        if control_configuration is not None:
            project["control"] = control_configuration.to_dict()
        if canonical_control_runtime_state is not None:
            project["control_runtime_state"] = canonical_control_runtime_state.to_dict()
        project["control_fbd_layout"] = canonical_fbd_layout.to_dict()
        if control_signal_mapping is not None:
            project["control_signal_mapping"] = control_signal_mapping.to_dict()
        project["draft_networks"] = canonical_draft_collection.to_dict()

        if project_history is not None:
            if not isinstance(project_history, ProjectHistoryRecord) or project_history.project_id != context.project_id:
                raise ProjectPersistenceError("Project history identity does not match the project being saved.")
        if project_history_archive is not None:
            if not isinstance(project_history_archive, ProjectHistoryArchive):
                raise TypeError("project_history_archive must be ProjectHistoryArchive or None.")
            if project_history_archive.project_id != context.project_id:
                raise ProjectPersistenceError("Project history archive identity does not match the project being saved.")
            if project_history is not None and project_history_archive.head != project_history:
                raise ProjectPersistenceError("Project history archive head does not match the loaded history record.")
        if history_parent_revision_ids is not None:
            if not isinstance(history_parent_revision_ids, tuple) or not history_parent_revision_ids:
                raise TypeError("history_parent_revision_ids must be a non-empty tuple or None.")
            if len(set(history_parent_revision_ids)) != len(history_parent_revision_ids) or any(not isinstance(item, str) or not item.strip() for item in history_parent_revision_ids):
                raise ValueError("history_parent_revision_ids must contain unique non-empty revision IDs.")
            if project_history_archive is None:
                raise ProjectPersistenceError("A merge revision requires a complete project history archive.")
        # Compare the caller's immutable history token with the package currently
        # installed at the target. This is an optimistic concurrency guard against
        # another process advancing the archive after this project was loaded.
        if target.is_dir() and project_path(target).is_file():
            try:
                previous_raw = self._read_json(project_path(target))
                previous_record_data = previous_raw.get("history")
                previous_record = ProjectHistoryRecord.from_dict(previous_record_data) if previous_record_data is not None else None
                previous_archive_data = previous_raw.get("history_archive")
                previous_archive = ProjectHistoryArchive.from_dict(previous_archive_data) if previous_archive_data is not None else None
                if previous_record is not None:
                    previous_record.verify_snapshot(previous_raw)
                if previous_archive is None and previous_record is not None:
                    if previous_record.parent_revision_ids:
                        raise ValueError("Existing project history references unavailable ancestor snapshots.")
                    legacy_snapshot = {key: value for key, value in previous_raw.items() if key not in {"history", "history_archive"}}
                    previous_archive = ProjectHistoryArchive(
                        head_revision_id=previous_record.revision_id,
                        revisions=(ProjectHistorySnapshot(previous_record, legacy_snapshot),),
                    )
                if previous_archive is not None:
                    if previous_record is None or previous_archive.head != previous_record:
                        raise ValueError("Existing project history archive head is inconsistent.")
                    previous_archive.head.verify_snapshot(previous_raw)
                archive_extension = False
                if previous_archive is not None and project_history_archive is not None:
                    current_by_id = {item.record.revision_id: item for item in project_history_archive.revisions}
                    archive_extension = all(
                        current_by_id.get(item.record.revision_id) == item
                        for item in previous_archive.revisions
                    )
                    if archive_extension:
                        ancestors: set[str] = set()
                        pending = [project_history_archive.head_revision_id]
                        current_records = {item.record.revision_id: item.record for item in project_history_archive.revisions}
                        while pending:
                            revision_id = pending.pop()
                            if revision_id in ancestors:
                                continue
                            ancestors.add(revision_id)
                            record = current_records.get(revision_id)
                            if record is not None:
                                pending.extend(record.parent_revision_ids)
                        archive_extension = previous_archive.head_revision_id in ancestors
                same_archive = previous_record == project_history and previous_archive == project_history_archive
                if not same_archive and not archive_extension:
                    raise ProjectPersistenceError("Project history changed since it was loaded; refusing a stale save.")
                existing_metadata = previous_raw.get("project")
                if not isinstance(existing_metadata, Mapping) or existing_metadata.get("project_id") != context.project_id:
                    raise ProjectPersistenceError("Refusing to replace a package belonging to a different project identity.")
            except (TypeError, ValueError, KeyError) as exc:
                if isinstance(exc, ProjectPersistenceError):
                    raise
                raise ProjectPersistenceError(f"Existing project history cannot be verified before save: {exc}") from exc
        if project_history_archive is None:
            if project_history is not None:
                raise ProjectPersistenceError("A loaded project history record requires its complete archive.")
            history_archive = ProjectHistoryArchive.create_root(project)
        else:
            parent_ids = history_parent_revision_ids or (project_history_archive.head_revision_id,)
            history_archive = project_history_archive.append(project, parent_ids)
        history_record = history_archive.head
        project["history"] = history_record.to_dict()
        project["history_archive"] = history_archive.to_dict()

        manifest = {"format": "GridForgeProject", "package_version": PACKAGE_VERSION}
        temp_dir = Path(tempfile.mkdtemp(prefix=f".{target.name}.", dir=parent))
        backup_dir: Path | None = None
        replacement_installed = False
        try:
            self._write_json(temp_dir / MANIFEST_NAME, manifest)
            self._write_json(temp_dir / "project.json", project)
            if target.exists():
                backup_dir = Path(tempfile.mkdtemp(prefix=f".{target.name}.backup.", dir=parent))
                backup_dir.rmdir()
                os.replace(target, backup_dir)
            os.replace(temp_dir, target)
            replacement_installed = True
            temp_dir = Path()
            if backup_dir is not None:
                shutil.rmtree(backup_dir)
                backup_dir = None
        except Exception as exc:
            if temp_dir and temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
            if backup_dir is not None and backup_dir.exists():
                if replacement_installed and target.exists():
                    shutil.rmtree(target, ignore_errors=True)
                if not target.exists():
                    os.replace(backup_dir, target)
            raise ProjectPersistenceError(
                f"Unable to save GridForge project to {target}: {exc}"
            ) from exc
        return history_archive

    @staticmethod
    def _normalize_presentation_collection(data: Mapping[str, Any], project_id: str) -> dict[str, Any]:
        if not isinstance(data, Mapping):
            raise ProjectPersistenceError("Persistent presentation collection must be a mapping.")
        if data.get("schema") != PRESENTATION_SCHEMA_VERSION:
            raise ProjectPersistenceError(
                f"Non-canonical presentation collection schema: {data.get('schema')!r}; "
                f"expected {PRESENTATION_SCHEMA_VERSION}."
            )
        documents = data.get("documents")
        if not isinstance(documents, list):
            raise ProjectPersistenceError("Presentation collection documents must be an array.")

        normalized: list[dict[str, Any]] = []
        seen: set[str] = set()
        for item in documents:
            if not isinstance(item, Mapping):
                raise ProjectPersistenceError("Every persisted presentation document must be an object.")
            document_id = item.get("document_id")
            if not isinstance(document_id, str) or not document_id.strip():
                raise ProjectPersistenceError("Persisted presentation document_id must be a non-empty string.")
            if item.get("document_type") != "sld":
                raise ProjectPersistenceError(
                    f"Unsupported persisted presentation document_type: {item.get('document_type')!r}"
                )
            if item.get("schema") != SLD_SCHEMA_VERSION:
                raise ProjectPersistenceError(
                    f"Non-canonical SLD schema in document {document_id!r}: "
                    f"{item.get('schema')!r}; expected {SLD_SCHEMA_VERSION}."
                )
            item_project_id = item.get("project_id")
            if item_project_id != project_id:
                raise ProjectPersistenceError(
                    f"Presentation document {document_id!r} belongs to another project or has no canonical project_id."
                )
            try:
                validate_canonical_sld(item, project_id=project_id)
            except (SLDMigrationError, TypeError, ValueError) as exc:
                raise ProjectPersistenceError(
                    f"Malformed SLD document {document_id!r}: {exc}"
                ) from exc
            if document_id in seen:
                raise ProjectPersistenceError(f"Duplicate persisted document_id: {document_id}")
            seen.add(document_id)
            normalized.append(dict(item))

        active_id = data.get("active_document_id")
        if active_id is not None and not isinstance(active_id, str):
            raise ProjectPersistenceError("active_document_id must be a string or null.")
        if active_id is not None and active_id not in seen:
            raise ProjectPersistenceError(
                f"active_document_id {active_id!r} does not reference a persisted SLD document."
            )
        return {
            "schema": PRESENTATION_SCHEMA_VERSION,
            "documents": normalized,
            "active_document_id": active_id,
        }

    @staticmethod
    def _json_safe_study_value(value: Any) -> Any:
        """Convert immutable JSON-compatible Study Case values to canonical data."""
        from enum import Enum
        if value is None or isinstance(value, (str, int, bool)):
            return value
        if isinstance(value, float):
            if not math.isfinite(value):
                raise ProjectPersistenceError("Study Case floating-point values must be finite.")
            return value
        if isinstance(value, Enum):
            return value.value
        if isinstance(value, complex):
            return {"__complex__": [value.real, value.imag]}
        if isinstance(value, Mapping):
            return {str(key): ProjectPersistenceService._json_safe_study_value(item) for key, item in value.items()}
        if isinstance(value, (tuple, list)):
            return [ProjectPersistenceService._json_safe_study_value(item) for item in value]
        if isinstance(value, (set, frozenset)):
            return sorted((ProjectPersistenceService._json_safe_study_value(item) for item in value), key=repr)
        raise ProjectPersistenceError(
            f"Study Case contains a non-persistable runtime value of type {type(value).__name__}."
        )

    @staticmethod
    def _restore_study_value(value: Any) -> Any:
        """Restore explicitly tagged complex values in persisted Study Case options."""
        if isinstance(value, Mapping):
            if set(value) == {"__complex__"}:
                parts = value["__complex__"]
                if not isinstance(parts, (list, tuple)) or len(parts) != 2:
                    raise ProjectPersistenceError("Malformed persisted complex Study Case value.")
                return complex(float(parts[0]), float(parts[1]))
            return {
                key: ProjectPersistenceService._restore_study_value(item)
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [ProjectPersistenceService._restore_study_value(item) for item in value]
        return value

    @classmethod
    def _serialize_power_flow_configuration(
        cls, configuration: PowerFlowStudyConfiguration
    ) -> dict[str, Any]:
        return {
            "bus_types": {key: value.value for key, value in configuration.bus_types.items()},
            "base_mva": configuration.base_mva,
            "tolerance": configuration.tolerance,
            "max_iterations": configuration.max_iterations,
            "voltage_bases_kv": dict(configuration.voltage_bases_kv),
            "numerical_options": cls._json_safe_study_value(configuration.numerical_options),
        }

    @staticmethod
    def _deserialize_power_flow_configuration(
        payload: Mapping[str, Any]
    ) -> PowerFlowStudyConfiguration:
        return PowerFlowStudyConfiguration.from_mapping(
            payload["bus_types"],
            base_mva=payload["base_mva"],
            tolerance=payload.get("tolerance", 1e-8),
            max_iterations=payload.get("max_iterations", 50),
            voltage_bases_kv=payload.get("voltage_bases_kv", {}),
            numerical_options=payload.get("numerical_options", {}),
        )

    @classmethod
    def _serialize_short_circuit_study_configuration(
        cls, configuration: ShortCircuitStudyConfiguration
    ) -> dict[str, Any]:
        return {
            "fault_type": configuration.fault_type.value,
            "fault_bus_id": configuration.fault_bus_id,
            "fault_impedance": cls._json_safe_study_value(configuration.fault_impedance),
            "element_ids": list(configuration.element_ids),
            "metadata": cls._json_safe_study_value(configuration.metadata),
            "base_mva": configuration.base_mva,
        }

    @staticmethod
    def _deserialize_short_circuit_study_configuration(
        payload: Mapping[str, Any]
    ) -> ShortCircuitStudyConfiguration:
        impedance = payload.get("fault_impedance", {"__complex__": [0.0, 0.0]})
        if isinstance(impedance, Mapping) and "__complex__" in impedance:
            impedance = complex(*impedance["__complex__"])
        return ShortCircuitStudyConfiguration(
            fault_type=FaultType.from_value(payload["fault_type"]),
            fault_bus_id=str(payload["fault_bus_id"]),
            fault_impedance=complex(impedance),
            element_ids=tuple(payload.get("element_ids", ())),
            metadata=ProjectPersistenceService._restore_study_value(payload.get("metadata", {})),
            base_mva=payload.get("base_mva"),
        )

    @classmethod
    def _serialize_protection_study_configuration(cls, configuration: Any) -> dict[str, Any]:
        from core.application.protection_study import ProtectionStudyConfiguration
        if not isinstance(configuration, ProtectionStudyConfiguration):
            raise TypeError("configuration must be ProtectionStudyConfiguration.")
        scenarios = []
        for scenario in configuration.fault_scenarios:
            scenarios.append({
                "scenario_id": scenario.scenario_id,
                "configuration": cls._serialize_short_circuit_study_configuration(scenario.configuration),
                "coordination_timing_envelopes": [
                    {
                        "function_id": item.function_id,
                        "current_a": item.current_a,
                        "minimum_time_s": item.minimum_time_s,
                        "maximum_time_s": item.maximum_time_s,
                        "evidence_reference": item.evidence_reference,
                    }
                    for item in scenario.coordination_timing_envelopes
                ],
                "transient_event_id": scenario.transient_event_id,
                "transient_current_traces": [
                    {
                        "function_id": trace.function_id,
                        "measurement_binding_id": trace.measurement_binding_id,
                        "samples": [
                            {"time_s": sample.time_s, "current_a": sample.current_a}
                            for sample in trace.samples
                        ],
                        "normalized_progress_model_confirmed": trace.normalized_progress_model_confirmed,
                    }
                    for trace in scenario.transient_current_traces
                ],
                "transient_dynamic_evidence": [
                    {
                        "function_id": evidence.function_id,
                        "reset_memory_curves": [
                            {
                                "pre_dropout_current_multiple": curve.pre_dropout_current_multiple,
                                "points": [
                                    {
                                        "interruption_duration_s": point.interruption_duration_s,
                                        "retained_fraction": point.retained_fraction,
                                    }
                                    for point in curve.points
                                ],
                                "evidence_reference": curve.evidence_reference,
                            }
                            for curve in evidence.reset_memory_curves
                        ],
                        "overshoot_envelopes": [
                            {
                                "current_multiple": item.current_multiple,
                                "minimum_overshoot_time_s": item.minimum_overshoot_time_s,
                                "maximum_overshoot_time_s": item.maximum_overshoot_time_s,
                                "evidence_reference": item.evidence_reference,
                            }
                            for item in evidence.overshoot_envelopes
                        ],
                    }
                    for evidence in scenario.transient_dynamic_evidence
                ],
            })
        return {
            "evaluation_time": configuration.evaluation_time,
            "timestep": configuration.timestep,
            "event_id": configuration.event_id,
            "event_type": configuration.event_type,
            "scenario_id": configuration.scenario_id,
            "protection_configuration": cls._json_safe_study_value(configuration.protection_configuration),
            "supervision": cls._json_safe_study_value(configuration.supervision),
            "metadata": cls._json_safe_study_value(configuration.metadata),
            "fault_scenarios": scenarios,
            "coordination_pairs": [
                {
                    "downstream_element_id": pair.downstream_element_id,
                    "upstream_element_id": pair.upstream_element_id,
                    "downstream_binding_id": pair.downstream_binding_id,
                    "upstream_binding_id": pair.upstream_binding_id,
                    "downstream_breaker_clearing_time_s": pair.downstream_breaker_clearing_time_s,
                    "required_cti_s": pair.required_cti_s,
                    "downstream_breaker_clearing_time_max_s": pair.downstream_breaker_clearing_time_max_s,
                }
                for pair in configuration.coordination_pairs
            ],
        }

    @classmethod
    def _deserialize_protection_study_configuration(cls, payload: Mapping[str, Any]) -> Any:
        from core.application.protection_study import (
            ProtectionCoordinationPairConfiguration,
            ProtectionCoordinationTimingEnvelopeConfiguration,
            ProtectionFaultScenario,
            ProtectionStudyConfiguration,
            ProtectionTransientCurrentTraceConfiguration,
        )
        from core.protection.relay_dynamic_characteristics import (
            RelayDynamicEvidence,
            RelayOvershootEnvelope,
            RelayResetMemoryCurve,
            RelayResetMemoryPoint,
        )
        from core.protection.transient_coordination import RelayCurrentSample

        if not isinstance(payload.get("protection_configuration"), Mapping):
            raise TypeError("Protection Study project configuration snapshot must be an object.")
        scenarios = []
        raw_scenarios = payload.get("fault_scenarios", ())
        if not isinstance(raw_scenarios, (list, tuple)):
            raise TypeError("Protection Study fault_scenarios must be an array.")
        for raw in raw_scenarios:
            if not isinstance(raw, Mapping) or not isinstance(raw.get("configuration"), Mapping):
                raise TypeError("Protection fault scenario payload must contain a typed short-circuit configuration.")
            envelopes = tuple(
                ProtectionCoordinationTimingEnvelopeConfiguration(**item)
                for item in raw.get("coordination_timing_envelopes", ())
            )
            traces = []
            for trace in raw.get("transient_current_traces", ()):
                if not isinstance(trace, Mapping):
                    raise TypeError("Protection transient current trace must be an object.")
                traces.append(ProtectionTransientCurrentTraceConfiguration(
                    function_id=str(trace["function_id"]),
                    measurement_binding_id=str(trace["measurement_binding_id"]),
                    samples=tuple(RelayCurrentSample(**sample) for sample in trace.get("samples", ())),
                    normalized_progress_model_confirmed=trace.get("normalized_progress_model_confirmed", False),
                ))
            dynamic_evidence = []
            for evidence in raw.get("transient_dynamic_evidence", ()):
                if not isinstance(evidence, Mapping):
                    raise TypeError("Protection transient dynamic evidence must be an object.")
                curves = tuple(
                    RelayResetMemoryCurve(
                        pre_dropout_current_multiple=item["pre_dropout_current_multiple"],
                        points=tuple(RelayResetMemoryPoint(**point) for point in item.get("points", ())),
                        evidence_reference=item["evidence_reference"],
                    )
                    for item in evidence.get("reset_memory_curves", ())
                )
                overshoots = tuple(
                    RelayOvershootEnvelope(**item)
                    for item in evidence.get("overshoot_envelopes", ())
                )
                dynamic_evidence.append(RelayDynamicEvidence(
                    function_id=str(evidence["function_id"]),
                    reset_memory_curves=curves,
                    overshoot_envelopes=overshoots,
                ))
            scenarios.append(ProtectionFaultScenario(
                scenario_id=str(raw["scenario_id"]),
                configuration=cls._deserialize_short_circuit_study_configuration(raw["configuration"]),
                coordination_timing_envelopes=envelopes,
                transient_event_id=raw.get("transient_event_id"),
                transient_current_traces=tuple(traces),
                transient_dynamic_evidence=tuple(dynamic_evidence),
            ))
        pairs = tuple(
            ProtectionCoordinationPairConfiguration(**item)
            for item in payload.get("coordination_pairs", ())
        )
        return ProtectionStudyConfiguration(
            evaluation_time=payload["evaluation_time"],
            timestep=payload.get("timestep"),
            event_id=payload.get("event_id"),
            event_type=payload.get("event_type", "STUDY"),
            scenario_id=payload.get("scenario_id"),
            protection_configuration=cls._restore_study_value(payload["protection_configuration"]),
            supervision=cls._restore_study_value(payload.get("supervision", {})),
            metadata=cls._restore_study_value(payload.get("metadata", {})),
            fault_scenarios=tuple(scenarios),
            coordination_pairs=pairs,
        )

    @classmethod
    def _serialize_study_case(cls, case: StudyCaseDefinition) -> dict[str, Any]:
        from core.application.protection_study import ProtectionStudyConfiguration

        configuration = case.configuration.get("configuration")
        if isinstance(configuration, PowerFlowStudyConfiguration):
            typed = {
                "kind": "power_flow",
                **cls._serialize_power_flow_configuration(configuration),
            }
        elif isinstance(configuration, ShortCircuitStudyConfiguration):
            typed = {
                "kind": "short_circuit",
                "fault_type": configuration.fault_type.value,
                "fault_bus_id": configuration.fault_bus_id,
                "fault_impedance": cls._json_safe_study_value(configuration.fault_impedance),
                "element_ids": list(configuration.element_ids),
                "metadata": cls._json_safe_study_value(configuration.metadata),
                "base_mva": configuration.base_mva,
            }
        elif isinstance(configuration, ProtectionStudyConfiguration):
            typed = {
                "kind": "protection",
                **cls._serialize_protection_study_configuration(configuration),
            }
        elif isinstance(configuration, TransientStabilityStudyConfiguration):
            typed = {
                "kind": "transient_stability",
                "start_time": configuration.start_time,
                "end_time": configuration.end_time,
                "dt": configuration.dt,
                "metadata": cls._json_safe_study_value(configuration.metadata),
                "thermal_environment": None if configuration.thermal_environment is None else {
                    "ambient_temperature_c": configuration.thermal_environment.ambient_temperature_c,
                    "convective_heat_transfer_w_m2_c": configuration.thermal_environment.convective_heat_transfer_w_m2_c,
                    "solar_irradiance_w_m2": configuration.thermal_environment.solar_irradiance_w_m2,
                },
                "power_flow_configuration": (
                    cls._serialize_power_flow_configuration(configuration.power_flow_configuration)
                    if configuration.power_flow_configuration is not None else None
                ),
            }
        else:
            raise ProjectPersistenceError(
                f"Unsupported typed Study Case configuration: {type(configuration).__name__}."
            )
        runtime_only_keys = {"prepared_power_flow", "power_flow_result"}
        if (
            isinstance(configuration, TransientStabilityStudyConfiguration)
            and configuration.power_flow_configuration is None
        ):
            raise ProjectPersistenceError(
                "Transient Stability Study Case must define power_flow_configuration "
                "to remain runnable after project reload."
            )
        extras = {
            key: cls._json_safe_study_value(value)
            for key, value in case.configuration.items()
            if key != "configuration" and key not in runtime_only_keys
        }
        revision = case.source_revision
        return {
            "schema": 1,
            "study_id": str(case.study_id),
            "study_type": case.study_type,
            "display_name": case.display_name,
            "case_revision": case.case_revision,
            "source_revision": {
                "model_revision": revision.model_revision,
                "topology_revision": revision.topology_revision,
                "presentation_revision": revision.presentation_revision,
                "persisted_revision": revision.persisted_revision,
                "instrumentation_revision": revision.instrumentation_revision,
                "protection_equipment_revision": revision.protection_equipment_revision,
                "protection_configuration_revision": revision.protection_configuration_revision,
            },
            "configuration": typed,
            "options": extras,
        }

    @classmethod
    def _deserialize_study_case(
        cls, data: Mapping[str, Any], *, project_id: str, network: Network
    ) -> StudyCaseDefinition:
        if data.get("schema") != 1:
            raise ProjectPersistenceError(f"Unsupported Study Case schema {data.get('schema')!r}.")
        try:
            from uuid import UUID
            study_id = UUID(str(data["study_id"]))
            study_type = str(data["study_type"])
            payload = data["configuration"]
            if not isinstance(payload, Mapping):
                raise TypeError("Study Case configuration must be an object.")
            kind = payload.get("kind")
            if kind == "power_flow":
                typed = cls._deserialize_power_flow_configuration(payload)
            elif kind == "short_circuit":
                impedance = payload.get("fault_impedance", {"__complex__": [0.0, 0.0]})
                if isinstance(impedance, Mapping) and "__complex__" in impedance:
                    impedance = complex(*impedance["__complex__"])
                typed = ShortCircuitStudyConfiguration(
                    fault_type=FaultType.from_value(payload["fault_type"]),
                    fault_bus_id=str(payload["fault_bus_id"]),
                    fault_impedance=complex(impedance),
                    element_ids=tuple(payload.get("element_ids", ())),
                    metadata=payload.get("metadata", {}),
                    base_mva=payload.get("base_mva"),
                )
            elif kind == "protection":
                typed = cls._deserialize_protection_study_configuration(payload)
                if study_type != "protection":
                    raise ProjectPersistenceError("Protection Study configuration kind does not match its Study Case type.")
            elif kind == "transient_stability":
                initial_power_flow = payload.get("power_flow_configuration")
                if initial_power_flow is not None and not isinstance(initial_power_flow, Mapping):
                    raise TypeError("Transient Stability Power Flow initialization must be an object or null.")
                typed = TransientStabilityStudyConfiguration(
                    start_time=payload.get("start_time", 0.0),
                    end_time=payload.get("end_time", 10.0),
                    dt=payload.get("dt", 0.01),
                    metadata=payload.get("metadata", {}),
                    thermal_environment=(ConductorThermalEnvironment(**payload["thermal_environment"]) if payload.get("thermal_environment") is not None else None),
                    power_flow_configuration=(
                        cls._deserialize_power_flow_configuration(initial_power_flow)
                        if initial_power_flow is not None else None
                    ),
                )
            else:
                raise ProjectPersistenceError(f"Unsupported persisted Study Case configuration kind: {kind!r}.")
            revision_data = data.get("source_revision", {})
            revision = ProjectRevision(
                model_revision=revision_data.get("model_revision", 0),
                topology_revision=revision_data.get("topology_revision", 0),
                presentation_revision=revision_data.get("presentation_revision", 0),
                persisted_revision=revision_data.get("persisted_revision", 0),
                instrumentation_revision=revision_data.get("instrumentation_revision", 0),
                protection_equipment_revision=revision_data.get("protection_equipment_revision", 0),
                protection_configuration_revision=revision_data.get("protection_configuration_revision", 0),
            )
            options = data.get("options", {})
            if not isinstance(options, Mapping):
                raise TypeError("Study Case options must be an object.")
            config = {"configuration": typed, **cls._restore_study_value(dict(options))}
            case = StudyCaseDefinition(
                study_id=study_id,
                project_id=project_id,
                activation_generation=1,
                source_revision=revision,
                study_type=study_type,
                configuration=config,
                display_name=str(data.get("display_name", "")),
                case_revision=data.get("case_revision", 1),
            )
        except ProjectPersistenceError:
            raise
        except (TypeError, ValueError, KeyError, OverflowError) as exc:
            raise ProjectPersistenceError(f"Malformed Study Case payload: {exc}") from exc

        bus_ids = {
            str(getattr(bus, "id", getattr(bus, "object_id", "")))
            for bus in getattr(network, "buses", ())
            if str(getattr(bus, "id", getattr(bus, "object_id", ""))).strip()
        }
        typed = case.configuration.get("configuration")
        referenced = set()
        power_flow_configuration = None
        if isinstance(typed, PowerFlowStudyConfiguration):
            power_flow_configuration = typed
        elif isinstance(typed, TransientStabilityStudyConfiguration):
            # Transient Stability can carry a persisted Power Flow initialization
            # contract. Validate its bus references at load time as well; otherwise
            # a malformed Study Case can survive project activation and fail much
            # later during numerical preparation.
            power_flow_configuration = typed.power_flow_configuration
        if power_flow_configuration is not None:
            referenced.update(power_flow_configuration.bus_types)
            referenced.update(power_flow_configuration.voltage_bases_kv)
        if isinstance(typed, ShortCircuitStudyConfiguration):
            referenced.add(typed.fault_bus_id)
        from core.application.protection_study import ProtectionStudyConfiguration
        if isinstance(typed, ProtectionStudyConfiguration):
            protection_data = typed.protection_configuration
            if str(protection_data.get("project_id", "")).strip() != project_id:
                raise ProjectPersistenceError(
                    "Protection Study configuration snapshot belongs to a different project."
                )
            for scenario in typed.fault_scenarios:
                referenced.add(scenario.configuration.fault_bus_id)
            configured_functions = {
                str(item.get("element_id", "")).strip()
                for item in protection_data.get("elements", ())
                if isinstance(item, Mapping)
            }
            configured_bindings = {
                str(item.get("binding_id", "")).strip(): item
                for item in protection_data.get("measurement_bindings", ())
                if isinstance(item, Mapping)
            }
            for pair in typed.coordination_pairs:
                if pair.downstream_element_id not in configured_functions or pair.upstream_element_id not in configured_functions:
                    raise ProjectPersistenceError(
                        "Persisted Protection coordination pair references an unknown function."
                    )
                downstream = configured_bindings.get(pair.downstream_binding_id)
                upstream = configured_bindings.get(pair.upstream_binding_id)
                if (
                    not isinstance(downstream, Mapping)
                    or str(downstream.get("protection_element_id", "")).strip() != pair.downstream_element_id
                    or str(downstream.get("measurement_type", "")).strip().lower() != "current"
                ):
                    raise ProjectPersistenceError(
                        "Persisted downstream Protection CT binding does not match its configured function."
                    )
                if (
                    not isinstance(upstream, Mapping)
                    or str(upstream.get("protection_element_id", "")).strip() != pair.upstream_element_id
                    or str(upstream.get("measurement_type", "")).strip().lower() != "current"
                ):
                    raise ProjectPersistenceError(
                        "Persisted upstream Protection CT binding does not match its configured function."
                    )
        unknown = sorted(item for item in referenced if item not in bus_ids)
        if unknown:
            raise ProjectPersistenceError(
                "Study Case references Bus identities absent from the persisted Network: "
                + ", ".join(unknown)
            )
        return case

    @staticmethod
    def _deserialize_control_configuration(data: Mapping[str, Any], project_id: str) -> ControlConfiguration:
        configuration = ControlConfiguration.from_dict(data)
        if configuration.project_id != project_id:
            raise ValueError("Control configuration project_id does not match the project.")
        configuration.validate()
        return configuration

    @staticmethod
    def _deserialize_ct_commissioning_evidence(data: Any, project_id: str) -> tuple[CTCommissioningEvidence, ...]:
        """Restore validated, project-scoped CT commissioning observations."""
        if not isinstance(data, list) or any(not isinstance(item, Mapping) for item in data):
            raise ProjectPersistenceError("ct_commissioning_evidence must be an array of objects.")
        try:
            records = tuple(CTCommissioningEvidence.from_dict(item) for item in data)
            if any(item.project_id != project_id for item in records):
                raise ValueError("CT commissioning evidence belongs to a different project.")
            identities = [item.evidence_id for item in records]
            if len(identities) != len(set(identities)):
                raise ValueError("CT commissioning evidence contains duplicate identities.")
            return tuple(sorted(records, key=lambda item: item.evidence_id))
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid CT commissioning evidence: {exc}") from exc

    @staticmethod
    def _serialize_ct_transient_models(models: Sequence[CTTransientModel]) -> list[dict[str, Any]]:
        """Serialize engineer-authored CT transient configurations deterministically."""
        if not isinstance(models, Sequence) or isinstance(models, (str, bytes)):
            raise TypeError("ct_transient_models must be a sequence.")
        if any(not isinstance(model, CTTransientModel) for model in models):
            raise TypeError("ct_transient_models contains an invalid model.")
        identities = [model.ct_id for model in models]
        if len(identities) != len(set(identities)):
            raise ProjectPersistenceError("ct_transient_models contains duplicate CT identities.")
        return [
            {
                "ct_id": model.ct_id,
                "primary_to_secondary_ratio": model.primary_to_secondary_ratio,
                "total_secondary_resistance_ohm": model.total_secondary_resistance_ohm,
                "total_secondary_inductance_h": model.total_secondary_inductance_h,
                "initial_flux_linkage_vs": model.initial_flux_linkage_vs,
                "revision": model.revision,
                "excitation_curve": [
                    {
                        "flux_linkage_vs": point.flux_linkage_vs,
                        "magnetizing_current_a": point.magnetizing_current_a,
                    }
                    for point in model.excitation_curve
                ],
            }
            for model in sorted(models, key=lambda item: item.ct_id)
        ]

    @staticmethod
    def _deserialize_ct_transient_models(data: Any) -> tuple[CTTransientModel, ...]:
        """Restore validated engineer-authored CT configurations; no result samples are persisted."""
        if not isinstance(data, list) or any(not isinstance(item, Mapping) for item in data):
            raise ProjectPersistenceError("ct_transient_models must be an array of objects.")
        models: list[CTTransientModel] = []
        for index, item in enumerate(data):
            try:
                allowed = {
                    "ct_id", "primary_to_secondary_ratio",
                    "total_secondary_resistance_ohm", "total_secondary_inductance_h",
                    "initial_flux_linkage_vs", "revision", "excitation_curve",
                }
                unknown = set(item) - allowed
                if unknown:
                    raise ValueError("unknown fields: " + ", ".join(sorted(str(key) for key in unknown)))
                points_data = item["excitation_curve"]
                if not isinstance(points_data, list) or any(not isinstance(point, Mapping) for point in points_data):
                    raise ValueError("excitation_curve must be an array of objects")
                points = tuple(
                    CTExcitationPoint(
                        flux_linkage_vs=point["flux_linkage_vs"],
                        magnetizing_current_a=point["magnetizing_current_a"],
                    )
                    for point in points_data
                )
                models.append(CTTransientModel(
                    ct_id=item["ct_id"],
                    primary_to_secondary_ratio=item["primary_to_secondary_ratio"],
                    total_secondary_resistance_ohm=item["total_secondary_resistance_ohm"],
                    total_secondary_inductance_h=item["total_secondary_inductance_h"],
                    excitation_curve=points,
                    initial_flux_linkage_vs=item.get("initial_flux_linkage_vs", 0.0),
                    revision=item.get("revision", 1),
                ))
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(
                    f"Invalid persisted CT transient model at index {index}: {exc}"
                ) from exc
        identities = [model.ct_id for model in models]
        if len(identities) != len(set(identities)):
            raise ProjectPersistenceError("Persisted CT transient models contain duplicate CT identities.")
        return tuple(sorted(models, key=lambda model: model.ct_id))

    @staticmethod
    def _validate_canonical_project_data(
        project: Mapping[str, Any], *, verify_history: bool = True
    ) -> None:
        """Validate the current persistence representation before deserialization."""
        if not isinstance(project, Mapping):
            raise ProjectPersistenceError("Canonical project representation must be an object.")
        allowed = {
            "schema", "project", "network", "presentations", "dynamic_models",
            "measurement", "control", "control_signal_mapping", "protection", "protection_presentation",
            "draft_network", "draft_networks", "study_cases", "instrumentation_wiring", "temperature_instruments",
            "instrumentation",
            "configuration_reviews", "acquisition_profiles", "sampling_filter_profiles",
            "ct_transient_models", "ct_commissioning_evidence", "protection_runtime_state",
            "control_fbd_layout", "control_runtime_state", "engineering_reports", "drawing_register", "history", "history_archive",
        }
        unknown = sorted(set(project) - allowed)
        if unknown:
            raise ProjectPersistenceError(
                "Unknown canonical project fields are rejected to prevent silent data loss: "
                + ", ".join(str(item) for item in unknown)
            )
        history_data = project.get("history")
        archive_data = project.get("history_archive")
        if history_data is not None:
            try:
                history_record = ProjectHistoryRecord.from_dict(history_data)
                if verify_history:
                    history_record.verify_snapshot(project)
                if archive_data is not None:
                    archive = ProjectHistoryArchive.from_dict(archive_data)
                    if archive.head != history_record:
                        raise ValueError("History archive head does not match current history record.")
                    if verify_history:
                        archive.head.verify_snapshot(project)
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(f"Invalid canonical project history: {exc}") from exc
        elif archive_data is not None:
            raise ProjectPersistenceError("Canonical history_archive requires a current history record.")

        ProjectPersistenceService._deserialize_ct_transient_models(
            project.get("ct_transient_models", [])
        )
        metadata_for_evidence = project.get("project", {})
        evidence_project_id = metadata_for_evidence.get("project_id", "") if isinstance(metadata_for_evidence, Mapping) else ""
        ProjectPersistenceService._deserialize_ct_commissioning_evidence(
            project.get("ct_commissioning_evidence", []), evidence_project_id
        )
        configuration_reviews = project.get("configuration_reviews")
        if not isinstance(configuration_reviews, list) or any(not isinstance(item, Mapping) for item in configuration_reviews):
            raise ProjectPersistenceError("Canonical configuration_reviews must be an array of objects.")
        for index, item in enumerate(configuration_reviews):
            try:
                ConfigurationReviewRecord.from_dict(item)
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(
                    f"Invalid canonical configuration review record at index {index}: {exc}"
                ) from exc

        if project.get("schema") != PROJECT_SCHEMA_VERSION:
            raise ProjectPersistenceError(
                f"Canonical project schema must be {PROJECT_SCHEMA_VERSION}, got {project.get('schema')!r}."
            )
        metadata = project.get("project")
        if not isinstance(metadata, Mapping):
            raise ProjectPersistenceError("Canonical project metadata must be an object.")
        project_id, name = metadata.get("project_id"), metadata.get("name")
        if not isinstance(project_id, str) or not project_id.strip():
            raise ProjectPersistenceError("project_id must be a non-empty string.")
        if not isinstance(name, str) or not name.strip():
            raise ProjectPersistenceError("project name must be a non-empty string.")
        try:
            ProjectInstrumentationCollection.from_mapping(
                project["instrumentation"], project_id=project_id
            )
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid canonical physical instrumentation collection: {exc}") from exc

        engineering_reports = project.get("engineering_reports")
        if not isinstance(engineering_reports, list):
            raise ProjectPersistenceError("Canonical engineering_reports must be an array.")
        for index, item in enumerate(engineering_reports):
            try:
                report = EngineeringReportDocument.from_dict(item)
                if report.project_id != project_id:
                    raise ValueError("report project_id does not match the canonical project.")
            except (TypeError, ValueError, KeyError) as exc:
                raise ProjectPersistenceError(
                    f"Invalid canonical engineering report at index {index}: {exc}"
                ) from exc


        network = project.get("network")
        if not isinstance(network, Mapping) or network.get("schema") != CORE_SERIALIZATION_VERSION:
            raise ProjectPersistenceError(
                f"Canonical Core serialization schema must be {CORE_SERIALIZATION_VERSION}."
            )
        if not isinstance(network.get("elements"), list):
            raise ProjectPersistenceError("Canonical network elements must be an array.")
        connectivity = network.get("connectivity")
        if not isinstance(connectivity, Mapping) or connectivity.get("schema") != CONNECTIVITY_SERIALIZATION_VERSION:
            raise ProjectPersistenceError(
                f"Canonical connectivity serialization schema must be {CONNECTIVITY_SERIALIZATION_VERSION}."
            )
        if not isinstance(connectivity.get("simple_wires"), list):
            raise ProjectPersistenceError("Canonical simple_wires must be an array.")
        if not isinstance(connectivity.get("phase_domain_nodes"), list) or not isinstance(connectivity.get("phase_domain_connections"), list):
            raise ProjectPersistenceError("Canonical phase-domain conductor graph collections must be arrays.")

        collection = project.get("presentations")
        if not isinstance(collection, Mapping):
            raise ProjectPersistenceError("Canonical presentations collection is required.")
        ProjectPersistenceService._normalize_presentation_collection(collection, project_id)

        dynamic_models = project.get("dynamic_models")
        if not isinstance(dynamic_models, list):
            raise ProjectPersistenceError("Canonical dynamic_models must be an array.")
        measurement = project.get("measurement")
        if not isinstance(measurement, Mapping):
            raise ProjectPersistenceError("Canonical measurement must be an object.")
        channels = measurement.get("channels")
        if not isinstance(channels, list) or any(not isinstance(item, Mapping) for item in channels):
            raise ProjectPersistenceError("Canonical measurement.channels must be an array of objects.")
        for key in ("control", "protection", "protection_presentation", "draft_network", "draft_networks"):
            if key in project and project[key] is not None and not isinstance(project[key], Mapping):
                raise ProjectPersistenceError(f"Canonical {key} payload must be an object.")
        if "draft_network" in project and "draft_networks" in project:
            raise ProjectPersistenceError("Canonical project cannot contain both draft_network and draft_networks.")
        wiring = project.get("instrumentation_wiring")
        if not isinstance(wiring, Mapping):
            raise ProjectPersistenceError("Canonical instrumentation_wiring payload must be an object.")
        temperature_instruments = project.get("temperature_instruments")
        if not isinstance(temperature_instruments, Mapping):
            raise ProjectPersistenceError("Canonical temperature_instruments payload must be an object.")
        acquisition_profiles = project.get("acquisition_profiles")
        if not isinstance(acquisition_profiles, Mapping):
            raise ProjectPersistenceError("Canonical acquisition_profiles payload must be an object.")
        try:
            deserialize_acquisition_profiles(acquisition_profiles)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid canonical acquisition_profiles: {exc}") from exc
        sampling_filter_profiles = project.get(
            "sampling_filter_profiles", {"schema": 1, "bindings": []}
        )
        try:
            deserialize_sampling_filter_profiles(sampling_filter_profiles)
        except (TypeError, ValueError, KeyError) as exc:
            raise ProjectPersistenceError(f"Invalid canonical sampling_filter_profiles: {exc}") from exc
        study_cases = project.get("study_cases", [])
        if not isinstance(study_cases, list) or any(not isinstance(item, Mapping) for item in study_cases):
            raise ProjectPersistenceError("Canonical study_cases must be an array of objects.")


    @staticmethod
    def _validate_sampling_filter_profile_channels(
        bindings: Sequence[Mapping[str, Any]],
        measurement_definitions: Sequence[Mapping[str, Any]],
    ) -> None:
        """Reject sampling-filter bindings to channels outside this project."""
        channel_ids = {
            str(item.get("channel_id", item.get("id", ""))).strip()
            for item in measurement_definitions
        }
        channel_ids.discard("")
        for binding in bindings:
            channel_id = binding["channel_id"]
            if channel_id not in channel_ids:
                raise ProjectPersistenceError(
                    f"Sampling-filter profile '{binding['profile']['profile_id']}' references "
                    f"missing MeasurementChannel '{channel_id}'."
                )

    @staticmethod
    def _validate_acquisition_profile_channels(
        profiles: Sequence[Mapping[str, Any]],
        measurement_definitions: Sequence[Mapping[str, Any]],
    ) -> None:
        """Reject profile references to channels outside this project."""
        channel_ids = {
            str(item.get("channel_id", item.get("id", ""))).strip()
            for item in measurement_definitions
        }
        channel_ids.discard("")
        for profile in profiles:
            channel_id = profile["channel_id"]
            if channel_id not in channel_ids:
                raise ProjectPersistenceError(
                    f"Acquisition profile '{profile['profile_id']}' references missing "
                    f"MeasurementChannel '{channel_id}'."
                )

    @staticmethod
    def _validate_temperature_instrument_channels(
        inventory: TemperatureInstrumentInventory,
        measurement_definitions: Sequence[Mapping[str, Any]],
    ) -> None:
        """Ensure declared temperature MeasurementChannel IDs exist in this project."""
        channel_ids = {
            str(item.get("channel_id", item.get("id", ""))).strip()
            for item in measurement_definitions
        }
        channel_ids.discard("")
        for instrument in inventory.instruments:
            channel_id = instrument.measurement_channel_id
            if channel_id is not None and channel_id not in channel_ids:
                raise ProjectPersistenceError(
                    f"Temperature instrument '{instrument.id}' references missing MeasurementChannel '{channel_id}'."
                )
        for interface in inventory.interfaces:
            channel_id = interface.measurement_channel_id
            if channel_id is not None and channel_id not in channel_ids:
                raise ProjectPersistenceError(
                    f"Temperature interface '{interface.id}' references missing MeasurementChannel '{channel_id}'."
                )

    @staticmethod
    def _validate_project_state(context: ProjectContext, network: Network, presentation: Mapping[str, Any] | None, presentation_collection: Mapping[str, Any] | None, dynamic_models: Sequence[DynamicMachineModelAssociation], protection_configuration: ProtectionProjectConfiguration | None, control_configuration: ControlConfiguration | None = None, measurement_definitions: Sequence[Mapping[str, Any]] = ()) -> None:
        """Validate cross-domain project invariants at load/save boundaries."""
        channel_ids: set[str] = set()
        for definition in measurement_definitions:
            channel_id = definition.get("channel_id", definition.get("id"))
            if not isinstance(channel_id, str) or not channel_id.strip():
                raise ProjectPersistenceError("Persisted measurement channel ID must be a non-empty string.")
            channel_id = channel_id.strip()
            if channel_id in channel_ids:
                raise ProjectPersistenceError(f"Duplicate persisted measurement channel ID: {channel_id}")
            channel_ids.add(channel_id)
        if protection_configuration is not None:
            for configuration in protection_configuration.elements:
                for input_name, channel_id in configuration.input_channel_ids.items():
                    if not isinstance(input_name, str) or not input_name.strip():
                        raise ProjectPersistenceError(
                            f"Protection configuration '{configuration.element_id}' has an invalid input name."
                        )
                    if (
                        not isinstance(channel_id, str)
                        or not channel_id.strip()
                        or channel_id != channel_id.strip()
                    ):
                        raise ProjectPersistenceError(
                            f"Protection configuration '{configuration.element_id}' input '{input_name}' "
                            "must reference a canonical, non-empty measurement channel ID."
                        )
                    if channel_id not in channel_ids:
                        raise ProjectPersistenceError(
                            f"Protection configuration '{configuration.element_id}' input '{input_name}' "
                            f"references missing measurement channel '{channel_id}'."
                        )
        if not isinstance(context, ProjectContext) or not isinstance(network, Network):
            raise ProjectPersistenceError("Project context or Network is invalid.")
        if presentation_collection is not None:
            normalized_collection = ProjectPersistenceService._normalize_presentation_collection(
                presentation_collection,
                context.project_id,
            )
            for document in normalized_collection["documents"]:
                document_schema = document.get("schema")
                if document_schema != SLD_SCHEMA_VERSION:
                    raise ProjectPersistenceError(
                        f"Non-canonical SLD representation schema: {document_schema!r}; expected {SLD_SCHEMA_VERSION}"
                    )
                document_validation = ValidationService.validate_sld_associations(
                    context,
                    network,
                    document,
                )
                for issue in document_validation.issues:
                    if issue.severity == ValidationSeverity.ERROR:
                        raise ProjectPersistenceError(issue.message)
        if presentation is not None:
            if not isinstance(presentation, Mapping):
                raise ProjectPersistenceError("Persistent SLD representation must be a mapping.")
            sld_schema = presentation.get("schema")
            if sld_schema != SLD_SCHEMA_VERSION:
                raise ProjectPersistenceError(
                    f"Non-canonical SLD representation schema: {sld_schema!r}; expected {SLD_SCHEMA_VERSION}"
                )
            sld_validation = ValidationService.validate_sld_associations(
                context,
                network,
                presentation,
            )
            for issue in sld_validation.issues:
                # Authored ORPHANED presentation objects remain warnings and
                # are retained; malformed or stale BOUND associations block save.
                if issue.severity == ValidationSeverity.ERROR:
                    raise ProjectPersistenceError(issue.message)
        for association in dynamic_models:
            if association.project_id != context.project_id:
                raise ProjectPersistenceError(f"Dynamic model association '{association.machine_id}' belongs to another project.")
            try:
                machine = network.get_by_identity(association.machine_id)
                bus = network.get_by_identity(association.bus_id)
            except KeyError as exc:
                raise ProjectPersistenceError(f"Dynamic model association references a missing Core object: {exc}") from exc
            if machine.element_type != "SYNCHRONOUS_MACHINE":
                raise ProjectPersistenceError(f"Dynamic model association '{association.machine_id}' does not reference a SynchronousMachine.")
            if bus.element_type != "BUS":
                raise ProjectPersistenceError(f"Dynamic model association '{association.bus_id}' does not reference a Bus.")
        if control_configuration is not None:
            if control_configuration.project_id != context.project_id: raise ProjectPersistenceError("Control configuration project_id does not match active project.")
            try: control_configuration.validate()
            except (TypeError,ValueError) as exc: raise ProjectPersistenceError(f"Invalid Control configuration: {exc}") from exc
        if protection_configuration is not None:
            if protection_configuration.project_id != context.project_id:
                raise ProjectPersistenceError("Protection configuration project_id does not match the active project.")
            for item in protection_configuration.elements:
                try:
                    protected_element = network.get_by_identity(item.element_id)
                    relay = network.get_by_identity(item.relay_id)
                except KeyError as exc:
                    raise ProjectPersistenceError(
                        f"Protection configuration '{item.element_id}' references a missing Core object: {exc}"
                    ) from exc
                if relay.element_type != "RELAY":
                    raise ProjectPersistenceError(
                        f"Protection configuration '{item.element_id}' relay_id does not reference a Relay."
                    )
                if not getattr(protected_element, "id", None):
                    raise ProjectPersistenceError(
                        f"Protection configuration '{item.element_id}' references an invalid protected object."
                    )

    @staticmethod
    def _recover_interrupted_save(package: Path) -> None:
        """Recover a previous valid package after an interrupted replacement."""
        parent = package.parent
        backup_candidates = sorted(
            parent.glob(f".{package.name}.backup.*"),
            key=lambda item: item.stat().st_mtime_ns,
            reverse=True,
        )
        if package.is_dir():
            # A completed replacement may leave its old backup behind if the
            # process stopped before cleanup. The installed package remains
            # authoritative; stale backups are safe to discard.
            for backup in backup_candidates:
                shutil.rmtree(backup, ignore_errors=True)
            return
        if not backup_candidates:
            return

        backup = backup_candidates[0]
        try:
            os.replace(backup, package)
        except OSError as exc:
            raise ProjectPersistenceError(
                f"Unable to recover the previous persisted project package: {package}"
            ) from exc
        for stale in backup_candidates[1:]:
            shutil.rmtree(stale, ignore_errors=True)

    @staticmethod
    def _read_json(path: Path) -> dict[str, Any]:
        if not path.is_file(): raise ProjectPersistenceError(f"Required project file is missing: {path.name}")
        try:
            with path.open("r", encoding="utf-8") as handle:
                value = json.load(
                    handle,
                    object_pairs_hook=_reject_duplicate_json_object_members,
                )
        except (OSError, ValueError) as exc:
            raise ProjectPersistenceError(
                f"Unable to read {path.name}: {exc}"
            ) from exc
        if not isinstance(value, dict): raise ProjectPersistenceError(f"{path.name} must contain a JSON object.")
        return value

    @staticmethod
    def _write_json(path: Path, value: dict[str, Any]) -> None:
        try:
            with path.open("w", encoding="utf-8") as handle:
                json.dump(value, handle, indent=2, sort_keys=True, ensure_ascii=False)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
        except (OSError, TypeError, ValueError) as exc: raise ProjectPersistenceError(f"Unable to write {path.name}: {exc}") from exc


__all__ = ["LoadedProject", "ProjectPersistenceError", "ProjectPersistenceService"]
