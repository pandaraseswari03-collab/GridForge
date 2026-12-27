"""CAD Drawing Register command, undo/redo and persistence regression coverage."""
from __future__ import annotations

from dataclasses import replace

import pytest

from core.application.bootstrap import create_application
from core.application.errors import ExecutionError
from core.application.commands.drawing_register_commands import SetDrawingRegisterCommand
from core.cad.drawing_register import DrawingRegister, DrawingRegisterEntry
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
    with pytest.raises(ExecutionError):
        application.execute(stale)

    assert service.register.entries == (entry,)
    assert len(service.register.entries) == 1



@pytest.mark.parametrize("status", ("Approved", "As Built"))
def test_generic_drawing_register_command_cannot_assign_governed_status(status):
    application = create_application(Network())
    service = application.drawing_register_service
    proposed = replace(_entry(service.register.project_id), status=status)

    with pytest.raises(ValueError, match="governed approval/sign-off workflow"):
        service.create_add_entry_command(proposed)

    assert service.register.entries == ()


@pytest.mark.parametrize("operation", ("remove", "modify"))
def test_generic_drawing_register_command_cannot_rewrite_approved_records(operation):
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    approved = replace(_entry(project_id), status="Approved")
    expected = DrawingRegister(project_id=project_id, entries=(approved,))
    if operation == "remove":
        replacement = DrawingRegister.empty(project_id)
    else:
        replacement = DrawingRegister(
            project_id=project_id,
            entries=(replace(approved, title="Changed after approval"),),
        )

    with pytest.raises(ValueError, match="Approved and As Built.*immutable"):
        SetDrawingRegisterCommand(
            expected_register=expected,
            replacement_register=replacement,
        )


def test_generic_drawing_register_command_can_preserve_approved_record_while_adding_review_record():
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    approved = replace(_entry(project_id), status="Approved")
    review = replace(
        _entry(project_id),
        record_id="DRAWING-RECORD-002",
        drawing_number="GF-SLD-002",
        status="For Review",
    )
    expected = DrawingRegister(project_id=project_id, entries=(approved,))
    replacement = DrawingRegister(project_id=project_id, entries=(approved, review))

    command = SetDrawingRegisterCommand(
        expected_register=expected,
        replacement_register=replacement,
    )

    assert command.payload["replacement_register"] == replacement
