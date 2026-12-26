"""CAD Drawing Register command, undo/redo and persistence regression coverage."""
from __future__ import annotations

import pytest

from core.application.bootstrap import create_application
from core.application.errors import ExecutionError
from core.application.drawing_register import DrawingRegister, DrawingRegisterEntry
from core.network import Network


def _entry(project_id: str) -> DrawingRegisterEntry:
    return DrawingRegisterEntry(
        record_id="DRAWING-RECORD-001",
        project_id=project_id,
        drawing_type="sld",
        drawing_number="GF-SLD-001",
        title="Main Single Line Diagram",
        discipline="Electrical",
        revision="A",
        status="For Review",
        sheet_size="A3",
        scale="NTS",
        export_id="EXPORT-001",
        source_revision="project-revision-001",
        output_location="Issued/GF-SLD-001-A.dwg",
        format="dwg",
        entity_count=12,
        backend_id="test-dwg-backend",
        source_kind="sld",
        source_id="SLD-MAIN",
        source_document_id="SLD-MAIN",
    )


def test_drawing_register_command_undo_redo_and_project_round_trip(tmp_path):
    application = create_application(Network())
    service = application.drawing_register_service
    initial = service.register
    entry = _entry(initial.project_id)

    result = service.add_entry(entry)
    assert result.success is True
    assert service.register.entries == (entry,)
    assert application.is_dirty is True

    undone = application.undo(scope_kind="project")
    assert undone is not None and undone.success is True
    assert service.register == initial
    assert application.is_dirty is False

    redone = application.redo(scope_kind="project")
    assert redone is not None and redone.success is True
    assert service.register.entries == (entry,)
    assert application.is_dirty is True

    package = tmp_path / "drawing-register.gridforge"
    application.save_project_as(str(package))
    assert application.is_dirty is False

    application.close_project()
    application.open_project(str(package))
    restored = application.drawing_register_service.register
    assert restored == DrawingRegister(project_id=entry.project_id, entries=(entry,))
    assert application.is_dirty is False


def test_drawing_register_command_rejects_stale_prepared_snapshot():
    application = create_application(Network())
    service = application.drawing_register_service
    entry = _entry(service.register.project_id)
    stale = service.create_add_entry_command(entry)

    assert service.add_entry(entry).success is True
    with pytest.raises(ExecutionError, match="Drawing Register changed since command preparation"):
        application.execute(stale)

    assert service.register.entries == (entry,)
    assert len(service.register.entries) == 1
