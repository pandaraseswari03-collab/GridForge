"""Project-scoped, immutable Electrical CAD Drawing Register contract.

The register records issued drawing artifacts and their source provenance. It is
Application-owned project data; SLDDocument remains presentation-only and the
DWG plugin remains an exporter rather than a persistence authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


DRAWING_REGISTER_SCHEMA_VERSION = 1
_DRAWING_STATUSES = frozenset({"Preliminary", "For Review", "Approved", "As Built"})


def _text(value: Any, field_name: str, *, optional: bool = False) -> str | None:
    if optional and value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value.strip()


@dataclass(frozen=True, slots=True)
class DrawingRegisterEntry:
    """One exported drawing issue with immutable source and artifact provenance."""

    record_id: str
    project_id: str
    drawing_type: str
    drawing_number: str
    title: str
    discipline: str
    revision: str
    status: str
    sheet_size: str
    scale: str
    export_id: str
    source_revision: str
    output_location: str
    format: str
    entity_count: int
    backend_id: str
    source_kind: str | None = None
    source_id: str | None = None
    source_document_id: str | None = None

    def __post_init__(self) -> None:
        for name in (
            "record_id", "project_id", "drawing_type", "drawing_number", "title",
            "discipline", "revision", "status", "sheet_size", "scale", "export_id",
            "source_revision", "output_location", "format", "backend_id",
        ):
            object.__setattr__(self, name, _text(getattr(self, name), name))
        for name in ("source_kind", "source_id", "source_document_id"):
            object.__setattr__(self, name, _text(getattr(self, name), name, optional=True))
        if self.status not in _DRAWING_STATUSES:
            raise ValueError(f"Unsupported drawing issue status: {self.status!r}")
        if self.sheet_size not in {"A0", "A1", "A2", "A3", "A4"}:
            raise ValueError(f"Unsupported drawing sheet size: {self.sheet_size!r}")
        if isinstance(self.entity_count, bool) or not isinstance(self.entity_count, int):
            raise TypeError("entity_count must be a non-negative integer")
        if self.entity_count < 0:
            raise ValueError("entity_count must be a non-negative integer")
        if self.drawing_type == "sld" and self.source_document_id is None:
            raise ValueError("SLD drawing register entries require source_document_id")
        if self.drawing_type == "control" and self.source_id is None:
            raise ValueError("Control drawing register entries require source_id")


@dataclass(frozen=True, slots=True)
class DrawingRegister:
    """Deterministically ordered issued-drawing records for one GridForge project."""

    project_id: str
    entries: tuple[DrawingRegisterEntry, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "project_id", _text(self.project_id, "project_id"))
        entries = tuple(self.entries)
        if any(not isinstance(item, DrawingRegisterEntry) for item in entries):
            raise TypeError("entries must contain DrawingRegisterEntry values")
        if any(item.project_id != self.project_id for item in entries):
            raise ValueError("Drawing Register entry belongs to a different project")
        record_ids = [item.record_id for item in entries]
        drawing_revisions = [
            (item.drawing_type, item.drawing_number, item.revision) for item in entries
        ]
        if len(record_ids) != len(set(record_ids)):
            raise ValueError("Drawing Register contains duplicate record_id values")
        if len(drawing_revisions) != len(set(drawing_revisions)):
            raise ValueError("Drawing Register contains duplicate drawing number/revision identities")
        object.__setattr__(
            self,
            "entries",
            tuple(sorted(entries, key=lambda item: (
                item.drawing_number, item.drawing_type, item.revision, item.record_id
            ))),
        )

    @classmethod
    def empty(cls, project_id: str) -> "DrawingRegister":
        return cls(project_id=project_id)

    def with_entry(self, entry: DrawingRegisterEntry) -> "DrawingRegister":
        if not isinstance(entry, DrawingRegisterEntry):
            raise TypeError("entry must be a DrawingRegisterEntry")
        if entry.project_id != self.project_id:
            raise ValueError("Drawing Register entry belongs to a different project")
        existing = next((item for item in self.entries if item.record_id == entry.record_id), None)
        if existing is not None:
            if existing == entry:
                return self
            raise ValueError("Drawing Register record_id already exists with different content")
        return DrawingRegister(self.project_id, self.entries + (entry,))

    def without_entry(self, record_id: str) -> "DrawingRegister":
        normalized = _text(record_id, "record_id")
        remaining = tuple(item for item in self.entries if item.record_id != normalized)
        if len(remaining) == len(self.entries):
            return self
        return DrawingRegister(self.project_id, remaining)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": DRAWING_REGISTER_SCHEMA_VERSION,
            "project_id": self.project_id,
            "entries": [
                {
                    "record_id": item.record_id,
                    "project_id": item.project_id,
                    "drawing_type": item.drawing_type,
                    "drawing_number": item.drawing_number,
                    "title": item.title,
                    "discipline": item.discipline,
                    "revision": item.revision,
                    "status": item.status,
                    "sheet_size": item.sheet_size,
                    "scale": item.scale,
                    "export_id": item.export_id,
                    "source_revision": item.source_revision,
                    "source_kind": item.source_kind,
                    "source_id": item.source_id,
                    "source_document_id": item.source_document_id,
                    "output_location": item.output_location,
                    "format": item.format,
                    "entity_count": item.entity_count,
                    "backend_id": item.backend_id,
                }
                for item in self.entries
            ],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "DrawingRegister":
        if not isinstance(data, Mapping):
            raise TypeError("Drawing Register must be an object")
        if set(data) != {"schema", "project_id", "entries"}:
            raise ValueError("Drawing Register has an invalid field set")
        schema = data["schema"]
        if isinstance(schema, bool) or not isinstance(schema, int) or schema != DRAWING_REGISTER_SCHEMA_VERSION:
            raise ValueError(f"Unsupported Drawing Register schema: {schema!r}")
        raw_entries = data["entries"]
        if not isinstance(raw_entries, (list, tuple)):
            raise TypeError("Drawing Register entries must be an array")
        fields = {
            "record_id", "project_id", "drawing_type", "drawing_number", "title",
            "discipline", "revision", "status", "sheet_size", "scale", "export_id",
            "source_revision", "source_kind", "source_id", "source_document_id",
            "output_location", "format", "entity_count", "backend_id",
        }
        entries = []
        for index, raw in enumerate(raw_entries):
            if not isinstance(raw, Mapping) or set(raw) != fields:
                raise ValueError(f"Drawing Register entry {index} has an invalid field set")
            entries.append(DrawingRegisterEntry(**dict(raw)))
        return cls(project_id=data["project_id"], entries=tuple(entries))


__all__ = [
    "DRAWING_REGISTER_SCHEMA_VERSION",
    "DrawingRegisterEntry",
    "DrawingRegister",
]
