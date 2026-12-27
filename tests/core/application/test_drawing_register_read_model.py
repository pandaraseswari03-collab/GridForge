from __future__ import annotations

import pytest
from dataclasses import fields, replace

from core.application.bootstrap import create_application
from core.application.events import DrawingRegisterChanged
from core.application.read_models import DrawingRegisterEntryReadModel, DrawingRegisterReadModel
from core.cad.drawing_register import DrawingRegisterEntry
from core.network.network import Network


def _entry(project_id: str) -> DrawingRegisterEntry:
    return DrawingRegisterEntry(
        record_id="export-001:sld",
        project_id=project_id,
        drawing_type="sld",
        drawing_number="GF-EL-001",
        title="Main Single Line Diagram",
        discipline="Electrical",
        revision="A",
        status="For Review",
        sheet_size="A1",
        scale="1:1",
        export_id="export-001",
        source_revision="0",
        output_location="/drawings/GF-EL-001.dwg",
        format="dwg",
        entity_count=12,
        backend_id="test-backend",
        artifact_size=128,
        artifact_sha256="a" * 64,
        source_kind="sld_export_snapshot",
        source_id="SLD-MAIN",
        source_document_id="SLD-MAIN",
    )


def test_application_read_model_and_semantic_event_follow_register_command():
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    received: list[DrawingRegisterChanged] = []
    application.event_bus.subscribe(DrawingRegisterChanged, received.append)

    result = application.drawing_register_service.add_entry(_entry(project_id))

    assert result.success is True
    snapshot = application.read_drawing_register()
    assert snapshot.project_id == project_id
    assert snapshot.activation_generation == application.project_lifecycle.activation_generation
    assert len(snapshot.entries) == 1
    projected = snapshot.entries[0]
    assert isinstance(projected, DrawingRegisterEntryReadModel)
    assert projected.record_id == "export-001:sld"
    assert projected.artifact_size == 128
    assert projected.artifact_sha256 == "a" * 64
    assert len(received) == 1
    assert received[0].event_type == "cad.drawing_register.changed"
    assert received[0].payload["operation"] == "execute"
    assert received[0].payload["project_id"] == project_id
    assert received[0].payload["changed_record_ids"] == ("export-001:sld",)


def test_drawing_register_history_republishes_semantic_event_for_undo_and_redo():
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    received: list[DrawingRegisterChanged] = []
    application.event_bus.subscribe(DrawingRegisterChanged, received.append)

    application.drawing_register_service.add_entry(_entry(project_id))
    undone = application.undo_project()
    redone = application.redo_project()

    assert undone is not None and undone.success is True
    assert redone is not None and redone.success is True
    assert [event.payload["operation"] for event in received] == ["execute", "undo", "redo"]
    assert [event.payload["entry_count"] for event in received] == [1, 0, 1]
    assert application.read_drawing_register().entries[0].record_id == "export-001:sld"


def test_drawing_register_read_model_rejects_cross_project_entries():
    entry = DrawingRegisterEntryReadModel(
        record_id="r1",
        project_id="project-b",
        drawing_type="sld",
        drawing_number="D-1",
        title="Diagram",
        discipline="Electrical",
        revision="A",
        status="For Review",
        sheet_size="A1",
        scale="1:1",
        export_id="e1",
        source_revision="0",
        output_location="/drawing.dwg",
        format="dwg",
        entity_count=1,
        backend_id="backend",
    )
    with pytest.raises(ValueError, match="belong to the snapshot project"):
        DrawingRegisterReadModel(
            project_id="project-a",
            activation_generation=1,
            entries=(entry,),
        )


def test_drawing_register_read_model_requires_deterministic_entry_order():
    first = _entry("project-a")
    second = replace(first, record_id="export-000:sld")

    def project(entry: DrawingRegisterEntry) -> DrawingRegisterEntryReadModel:
        return DrawingRegisterEntryReadModel(
            **{
                name: getattr(entry, name)
                for name in (field.name for field in fields(entry))
            }
        )

    with pytest.raises(ValueError, match="deterministically ordered"):
        DrawingRegisterReadModel(
            project_id="project-a",
            activation_generation=1,
            entries=(project(first), project(second)),
        )
