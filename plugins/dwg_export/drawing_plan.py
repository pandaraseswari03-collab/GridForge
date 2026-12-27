"""Immutable backend-neutral drawing-plan DTOs; never engineering authority."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json
import math
from types import MappingProxyType
from typing import Any, Mapping


class SymbolProfile(str, Enum):
    ANSI_IEEE = "ansi_ieee"
    IEC_60617 = "iec_60617"


def _freeze_json(value: Any, *, path: str) -> Any:
    """Freeze JSON-compatible values and reject unsupported objects."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{path} contains a non-finite number")
        return value
    if isinstance(value, Mapping):
        frozen: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str) or not key:
                raise TypeError(f"{path} mapping keys must be non-empty strings")
            frozen[key] = _freeze_json(item, path=f"{path}.{key}")
        return MappingProxyType(frozen)
    if isinstance(value, (tuple, list)):
        return tuple(_freeze_json(item, path=f"{path}[{index}]") for index, item in enumerate(value))
    raise TypeError(f"{path} contains unsupported value type: {type(value).__name__}")


def _plain_json(value: Any) -> Any:
    """Return a deterministic JSON-compatible copy of frozen DTO values."""
    if isinstance(value, Mapping):
        return {key: _plain_json(value[key]) for key in sorted(value)}
    if isinstance(value, (tuple, list)):
        return [_plain_json(item) for item in value]
    if isinstance(value, Enum):
        return value.value
    return value


@dataclass(frozen=True, slots=True)
class DrawingDocumentMetadata:
    """Immutable document identity and title-block inputs captured for one drawing."""

    project_name: str
    project_id: str
    drawing_number: str
    title: str
    discipline: str = "Electrical"
    revision: str = "A"
    status: str = "Preliminary"
    sheet_size: str = "A3"
    scale: str = "NTS"

    def __post_init__(self) -> None:
        for name in ("project_name", "project_id", "drawing_number", "title",
                     "discipline", "revision", "status", "sheet_size", "scale"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if self.status not in {"Preliminary", "For Review", "Approved", "As Built"}:
            raise ValueError("Unsupported drawing issue status")
        if self.sheet_size not in {"A0", "A1", "A2", "A3", "A4"}:
            raise ValueError("Unsupported drawing sheet size")


@dataclass(frozen=True, slots=True)
class DrawingSheet:
    """One explicit paper-space sheet viewing a declared region of shared modelspace."""

    sheet_id: str
    sequence: int
    sheet_number: str
    title: str
    sheet_size: str
    scale: str
    view_center: tuple[float, float]
    view_height: float

    def __post_init__(self) -> None:
        for name in ("sheet_id", "sheet_number", "title", "sheet_size", "scale"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if isinstance(self.sequence, bool) or not isinstance(self.sequence, int) or self.sequence < 1:
            raise ValueError("sequence must be a positive integer")
        size = self.sheet_size.upper()
        if size not in {"A0", "A1", "A2", "A3", "A4"}:
            raise ValueError(f"Unsupported drawing sheet size: {self.sheet_size!r}")
        object.__setattr__(self, "sheet_size", size)
        center = tuple(self.view_center)
        if len(center) != 2 or any(
            isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
            for value in center
        ):
            raise ValueError("view_center must contain two finite world-coordinate values")
        object.__setattr__(self, "view_center", tuple(float(value) for value in center))
        if (
            isinstance(self.view_height, bool)
            or not isinstance(self.view_height, (int, float))
            or not math.isfinite(float(self.view_height))
            or self.view_height <= 0
        ):
            raise ValueError("view_height must be finite and positive")
        object.__setattr__(self, "view_height", float(self.view_height))


@dataclass(frozen=True, slots=True)
class DrawingEntity:
    """One CAD-neutral primitive with a stable GridForge identity."""
    entity_id: str
    kind: str
    layer: str
    geometry: Mapping[str, Any]
    metadata: Mapping[str, Any]

    def __post_init__(self) -> None:
        for name in ("entity_id", "kind", "layer"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        object.__setattr__(self, "kind", self.kind.upper())
        if not isinstance(self.geometry, Mapping) or not isinstance(self.metadata, Mapping):
            raise TypeError("geometry and metadata must be mappings")
        object.__setattr__(self, "geometry", _freeze_json(self.geometry, path="geometry"))
        object.__setattr__(self, "metadata", _freeze_json(self.metadata, path="metadata"))


@dataclass(frozen=True, slots=True)
class DrawingPlan:
    """Versioned immutable CAD snapshot; schema 3 adds explicit multi-page sheets."""
    project_id: str
    export_id: str
    source_revision: str
    symbol_profile: SymbolProfile
    drawing_types: tuple[str, ...]
    entities: tuple[DrawingEntity, ...]
    units: str = "mm"
    schema_version: int = 1
    coordinate_system: str = "world"
    source_kind: str | None = None
    source_id: str | None = None
    source_document_id: str | None = None
    document_metadata: DrawingDocumentMetadata | None = None
    sheets: tuple[DrawingSheet, ...] = ()

    def __post_init__(self) -> None:
        for name in ("project_id", "export_id", "source_revision", "units", "coordinate_system"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        for name in ("source_kind", "source_id", "source_document_id"):
            value = getattr(self, name)
            if value is not None:
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{name} must be a non-empty string when supplied")
                object.__setattr__(self, name, value.strip())
        if self.source_kind == "sld_export_snapshot":
            if self.source_document_id is None:
                raise ValueError("SLD export plans require source_document_id")
            if self.source_id is not None and self.source_id != self.source_document_id:
                raise ValueError("SLD source_id must match source_document_id")
        if self.source_kind == "control_program_read_model":
            if self.source_id is None:
                raise ValueError("Control export plans require source_id as the program identity")
            if self.source_document_id is not None:
                raise ValueError("Control export plans must not carry an SLD document identity")
        if isinstance(self.schema_version, bool) or not isinstance(self.schema_version, int) or self.schema_version not in {1, 2, 3}:
            raise ValueError("schema_version must be 1, 2 or 3")
        if self.document_metadata is not None:
            if not isinstance(self.document_metadata, DrawingDocumentMetadata):
                raise TypeError("document_metadata must be DrawingDocumentMetadata")
            if self.document_metadata.project_id != self.project_id:
                raise ValueError("drawing metadata project_id must match the drawing plan")
            if self.schema_version < 2:
                raise ValueError("document metadata requires drawing plan schema_version 2 or later")
        if not isinstance(self.symbol_profile, SymbolProfile):
            try:
                object.__setattr__(self, "symbol_profile", SymbolProfile(self.symbol_profile))
            except (TypeError, ValueError) as exc:
                raise ValueError("symbol_profile must be ansi_ieee or iec_60617") from exc
        sheets = tuple(self.sheets)
        if any(not isinstance(item, DrawingSheet) for item in sheets):
            raise TypeError("sheets must contain only DrawingSheet values")
        if self.schema_version == 3 and (self.document_metadata is None or not sheets):
            raise ValueError("drawing plan schema_version 3 requires document metadata and at least one sheet")
        if self.schema_version < 3 and sheets:
            raise ValueError("multi-page sheets require drawing plan schema_version 3")
        if sheets:
            sheet_ids = [item.sheet_id.casefold() for item in sheets]
            sheet_numbers = [item.sheet_number.casefold() for item in sheets]
            sequences = [item.sequence for item in sheets]
            if len(sheet_ids) != len(set(sheet_ids)):
                raise ValueError("DrawingPlan contains duplicate sheet_id values")
            if len(sheet_numbers) != len(set(sheet_numbers)):
                raise ValueError("DrawingPlan contains duplicate sheet_number values")
            if len(sequences) != len(set(sequences)):
                raise ValueError("DrawingPlan contains duplicate sheet sequence values")
            sheets = tuple(sorted(sheets, key=lambda item: item.sequence))
            if self.document_metadata is not None:
                primary_sheet = sheets[0]
                if (
                    primary_sheet.sheet_size != self.document_metadata.sheet_size
                    or primary_sheet.scale != self.document_metadata.scale
                ):
                    raise ValueError(
                        "DrawingDocumentMetadata sheet_size and scale must describe the primary sheet"
                    )
        object.__setattr__(self, "sheets", sheets)
        drawing_types = tuple(self.drawing_types)
        if not drawing_types or any(not isinstance(item, str) or not item.strip() for item in drawing_types):
            raise ValueError("drawing_types must contain non-empty names")
        normalized_types = tuple(sorted({item.strip() for item in drawing_types}))
        if len(normalized_types) != len(drawing_types):
            raise ValueError("drawing_types must not contain duplicates")
        if len(normalized_types) != 1:
            raise ValueError(
                "each DrawingPlan must represent exactly one drawing type; "
                "SLD and Control require separate plans and output drawings"
            )
        if self.source_kind == "sld_export_snapshot" and normalized_types != ("sld",):
            raise ValueError("SLD export snapshots must produce an SLD-only drawing plan")
        if self.source_kind == "control_program_read_model" and normalized_types != ("control",):
            raise ValueError("Control program snapshots must produce a Control-only drawing plan")
        entities = tuple(self.entities)
        if any(not isinstance(item, DrawingEntity) for item in entities):
            raise TypeError("entities must contain only DrawingEntity values")
        object.__setattr__(self, "drawing_types", normalized_types)
        # Canonical order is independent of the caller's collection order.
        object.__setattr__(self, "entities", tuple(sorted(entities, key=lambda item: item.entity_id)))


def drawing_plan_to_dict(plan: DrawingPlan) -> dict[str, Any]:
    """Return the canonical, stable representation of a validated plan."""
    if not isinstance(plan, DrawingPlan):
        raise TypeError("plan must be a DrawingPlan")
    result = {
        "schema_version": plan.schema_version,
        "project_id": plan.project_id,
        "export_id": plan.export_id,
        "source_revision": plan.source_revision,
        "source_kind": plan.source_kind,
        "source_id": plan.source_id,
        "source_document_id": plan.source_document_id,
        "document_metadata": (
            {
                "project_name": plan.document_metadata.project_name,
                "project_id": plan.document_metadata.project_id,
                "drawing_number": plan.document_metadata.drawing_number,
                "title": plan.document_metadata.title,
                "discipline": plan.document_metadata.discipline,
                "revision": plan.document_metadata.revision,
                "status": plan.document_metadata.status,
                "sheet_size": plan.document_metadata.sheet_size,
                "scale": plan.document_metadata.scale,
            } if plan.document_metadata is not None else None
        ),
        "symbol_profile": plan.symbol_profile.value,
        "drawing_types": list(plan.drawing_types),
        "coordinate_system": plan.coordinate_system,
        "units": plan.units,
        "entities": [
            {
                "entity_id": entity.entity_id,
                "kind": entity.kind,
                "layer": entity.layer,
                "geometry": _plain_json(entity.geometry),
                "metadata": _plain_json(entity.metadata),
            }
            for entity in plan.entities
        ],
    }
    if plan.schema_version >= 3:
        result["sheets"] = [
            {
                "sheet_id": sheet.sheet_id,
                "sequence": sheet.sequence,
                "sheet_number": sheet.sheet_number,
                "title": sheet.title,
                "sheet_size": sheet.sheet_size,
                "scale": sheet.scale,
                "view_center": list(sheet.view_center),
                "view_height": sheet.view_height,
            }
            for sheet in plan.sheets
        ]
    return result


def serialize_drawing_plan(plan: DrawingPlan) -> str:
    """Serialize a plan deterministically for hashing, review or interchange."""
    return json.dumps(
        drawing_plan_to_dict(plan),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


__all__ = [
    "DrawingDocumentMetadata", "DrawingSheet", "DrawingEntity", "DrawingPlan", "SymbolProfile",
    "drawing_plan_to_dict", "serialize_drawing_plan",
]
