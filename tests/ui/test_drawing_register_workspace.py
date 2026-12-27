from __future__ import annotations

from dataclasses import replace

from core.application.bootstrap import create_application
from core.cad.drawing_register import DrawingRegisterEntry
from core.network.network import Network
from ui.editors.library.library_editor import LibraryEditor
from ui.editors.library.library_workspace_view import LibraryWorkspaceView
from ui.equipment.equipment_registry import EquipmentRegistry


class _ToolManager:
    active_tool_id = None

    def activate(self, tool_id: str, *, cancel_active_creation: bool = False):
        return type("Tool", (), {"tool_id": tool_id})()


def _drawing_entry(project_id: str) -> DrawingRegisterEntry:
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


def test_libraries_workspace_projects_drawing_register_events_and_provenance(qapp):
    application = create_application(Network())
    navigation_calls = []
    surface = LibraryWorkspaceView(
        application=application,
        equipment_registry=EquipmentRegistry.create_default(),
        tool_manager=_ToolManager(),
    )
    surface.set_drawing_source_document_navigation_handler(
        lambda project_id, generation, document_id: navigation_calls.append(
            (project_id, generation, document_id)
        )
    )
    editor = LibraryEditor(surface=surface)
    project_id = application.project_lifecycle.context.project_id

    assert surface._tabs.count() == 5
    assert surface._drawing_register_table.rowCount() == 0

    result = application.drawing_register_service.add_entry(_drawing_entry(project_id))

    assert result.success is True
    assert surface._drawing_register_table.rowCount() == 1
    assert surface._drawing_register_table.item(0, 0).text() == "GF-EL-001"

    surface._drawing_register_table.selectRow(0)
    details = [surface._drawing_register_details.item(i).text()
               for i in range(surface._drawing_register_details.count())]
    assert any("Output artifact: /drawings/GF-EL-001.dwg" in value for value in details)
    assert any(f"SHA-256: {'a' * 64}" in value for value in details)
    assert surface._open_drawing_source_document.isEnabled()

    surface._open_drawing_source_document.click()
    assert navigation_calls == [(
        project_id,
        application.project_lifecycle.activation_generation,
        "SLD-MAIN",
    )]
    assert any(
        "Opened source SLD document: SLD-MAIN" in surface._drawing_register_details.item(i).text()
        for i in range(surface._drawing_register_details.count())
    )

    editor._navigation.setCurrentRow(4)
    assert surface._tabs.currentIndex() == 4

    editor.dispose_editor()
    editor.close()
    surface.close()



def test_drawing_register_source_navigation_is_disabled_without_exact_document_identity(qapp):
    application = create_application(Network())
    surface = LibraryWorkspaceView(
        application=application,
        equipment_registry=EquipmentRegistry.create_default(),
        tool_manager=_ToolManager(),
    )
    surface.set_drawing_source_document_navigation_handler(lambda *_args: None)
    project_id = application.project_lifecycle.context.project_id
    entry = replace(_drawing_entry(project_id), source_document_id=None)

    result = application.drawing_register_service.add_entry(entry)

    assert result.success is True
    surface._drawing_register_table.selectRow(0)
    assert surface._open_drawing_source_document.isEnabled() is False
    assert any(
        "no explicit source_document_id" in surface._drawing_register_details.item(i).text()
        for i in range(surface._drawing_register_details.count())
    )
    surface.close()



def test_drawing_manager_dialog_inspects_and_removes_through_application_command(qapp, monkeypatch):
    from ui.core.qt import QMessageBox
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    assert application.drawing_register_service.add_entry(_drawing_entry(project_id)).success

    dialog = DrawingManagerDialog(application)
    assert dialog._table.rowCount() == 1
    dialog._table.selectRow(0)
    assert "GF-EL-001" in dialog._details.toPlainText()
    assert "SHA-256" in dialog._details.toPlainText()
    assert dialog._remove_button.isEnabled()

    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Yes,
    )
    dialog.remove_selected()

    snapshot = application.read_drawing_register()
    assert snapshot.entries == ()
    assert dialog._table.rowCount() == 0
    assert "left untouched" in dialog._status.text()
    dialog.close()


def test_drawing_manager_dialog_keeps_export_artifact_when_removing_register_record(qapp, monkeypatch):
    from ui.core.qt import QMessageBox
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    entry = _drawing_entry(project_id)
    assert application.drawing_register_service.add_entry(entry).success

    dialog = DrawingManagerDialog(application)
    dialog._table.selectRow(0)
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *_args, **_kwargs: QMessageBox.StandardButton.Yes,
    )
    dialog.remove_selected()

    # Register removal is metadata-only. It must never delete the referenced DWG.
    assert entry.output_location == "/drawings/GF-EL-001.dwg"
    assert application.read_drawing_register().entries == ()
    dialog.close()


def test_drawing_manager_export_button_is_fail_closed_without_host_workflow(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    dialog = DrawingManagerDialog(application)
    assert dialog._export_button.isEnabled() is False
    assert "configured workflow" in dialog._export_button.toolTip()

    configured = DrawingManagerDialog(application, export_handler=lambda _request: None)
    assert configured._export_button.isEnabled() is True
    dialog.close()
    configured.close()


def test_drawing_manager_dialog_clears_stale_rows_after_project_generation_changes(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    assert application.drawing_register_service.add_entry(_drawing_entry(project_id)).success
    dialog = DrawingManagerDialog(application)
    assert dialog._table.rowCount() == 1

    generation = application.project_lifecycle.activation_generation
    dialog._project_scope = (project_id, generation - 1)
    dialog.refresh()

    assert dialog._table.rowCount() == 0
    assert dialog._open_source_button.isEnabled() is False
    assert dialog._remove_button.isEnabled() is False
    assert "project changed" in dialog._status.text().casefold()
    dialog.close()


def test_drawing_manager_clears_visible_records_when_scope_changes_during_search(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    assert application.drawing_register_service.add_entry(_drawing_entry(project_id)).success
    dialog = DrawingManagerDialog(application, export_handler=lambda _request: None)
    dialog._table.selectRow(0)
    assert dialog._remove_button.isEnabled()
    assert dialog._export_button.isEnabled()

    generation = application.project_lifecycle.activation_generation
    dialog._project_scope = (project_id, generation - 1)
    dialog._populate("GF-EL-001")

    assert dialog._table.rowCount() == 0
    assert dialog._entries == {}
    assert dialog._open_source_button.isEnabled() is False
    assert dialog._remove_button.isEnabled() is False
    assert dialog._export_button.isEnabled() is False
    assert "project changed" in dialog._status.text().casefold()
    dialog.close()


def test_drawing_manager_revalidates_project_before_starting_export(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    dialog = DrawingManagerDialog(application, export_handler=lambda _request: None)
    assert dialog._export_button.isEnabled()

    generation = application.project_lifecycle.activation_generation
    dialog._project_scope = (project_id, generation - 1)
    dialog.start_export()

    assert dialog._export_button.isEnabled() is False
    assert "project changed" in dialog._status.text().casefold()
    dialog.close()


def test_libraries_workspace_button_opens_project_scoped_drawing_manager(qapp, monkeypatch):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    surface = LibraryWorkspaceView(
        application=application,
        equipment_registry=EquipmentRegistry.create_default(),
        tool_manager=_ToolManager(),
    )
    opened = []

    def _capture_dialog(dialog):
        opened.append(dialog)
        return 0

    monkeypatch.setattr(DrawingManagerDialog, "exec", _capture_dialog)
    surface._open_drawing_manager.click()

    assert len(opened) == 1
    assert opened[0]._application is application
    assert opened[0]._project_scope == (
        application.project_lifecycle.context.project_id,
        application.project_lifecycle.activation_generation,
    )
    surface.close()


def test_drawing_manager_open_source_invalidates_when_scope_changes_after_selection(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    assert application.drawing_register_service.add_entry(_drawing_entry(project_id)).success
    navigation_calls = []
    dialog = DrawingManagerDialog(
        application,
        source_document_navigation_handler=lambda *args: navigation_calls.append(args),
    )
    dialog._table.selectRow(0)
    assert dialog._open_source_button.isEnabled()

    generation = application.project_lifecycle.activation_generation
    dialog._project_scope = (project_id, generation - 1)
    dialog.open_selected_source()

    assert navigation_calls == []
    assert dialog._table.rowCount() == 0
    assert dialog._open_source_button.isEnabled() is False
    assert dialog._remove_button.isEnabled() is False
    assert len(application.read_drawing_register().entries) == 1
    dialog.close()


def test_drawing_manager_remove_invalidates_when_scope_changes_before_confirmation(qapp):
    from ui.editors.library.drawing_manager_dialog import DrawingManagerDialog

    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    assert application.drawing_register_service.add_entry(_drawing_entry(project_id)).success
    dialog = DrawingManagerDialog(application)
    dialog._table.selectRow(0)
    assert dialog._remove_button.isEnabled()

    generation = application.project_lifecycle.activation_generation
    dialog._project_scope = (project_id, generation - 1)
    dialog.remove_selected()

    assert dialog._table.rowCount() == 0
    assert dialog._remove_button.isEnabled() is False
    assert len(application.read_drawing_register().entries) == 1
    dialog.close()
