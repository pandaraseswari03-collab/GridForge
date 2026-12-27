from __future__ import annotations

from dataclasses import replace

import pytest

from core.application.bootstrap import create_application
from core.network import Network
from plugins.dwg_export.drawing_plan import DrawingDocumentMetadata
from ui.core.action_router import UIActionRouter
from ui.plugins.dwg_export_actions import (
    DWG_EXPORT_ACTION_ID,
    create_dwg_export_workflow_handler,
    register_dwg_export_action,
)
from ui.plugins.dwg_export_dialog import DWGExportRequest


def _metadata(project_id: str) -> DrawingDocumentMetadata:
    return DrawingDocumentMetadata(
        project_name="GridForge test project",
        project_id=project_id,
        drawing_number="GF-SLD-001",
        title="Main Single Line Diagram",
        discipline="Electrical",
        revision="A",
        status="For Review",
        sheet_size="A3",
        scale="NTS",
    )


def test_dwg_export_action_is_registered_in_canonical_tools_catalogue():
    router = UIActionRouter()
    calls = []

    action_id = register_dwg_export_action(router, lambda: calls.append("opened"))

    assert action_id == DWG_EXPORT_ACTION_ID
    definition = router.definition(action_id)
    assert definition.title == "Drawing Manager…"
    assert definition.category == "CAD Export"
    assert definition.scope == "global"
    assert definition.metadata["editor_type"] == "global"
    router.dispatch(action_id)
    assert calls == ["opened"]


def test_export_request_requires_one_drawing_and_existing_destination(tmp_path):
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    request = DWGExportRequest(
        drawing_types=("sld",),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="main_sld",
        document_metadata=_metadata(project_id),
    )

    assert request.drawing_types == ("sld",)
    assert request.output_directory == tmp_path
    assert request.document_metadata.project_id == project_id

    with pytest.raises(ValueError, match="exactly one drawing type"):
        DWGExportRequest(
            drawing_types=("sld", "control"),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="combined",
            document_metadata=_metadata(project_id),
        )


def test_export_request_cannot_claim_approval_or_as_built(tmp_path):
    application = create_application(Network())
    project_id = application.project_lifecycle.context.project_id
    approved = replace(_metadata(project_id), status="Approved")

    with pytest.raises(ValueError, match="cannot assign Approved or As Built"):
        DWGExportRequest(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="approved",
            document_metadata=approved,
        )


def test_export_handler_supplies_application_commit_and_compensation_callbacks(tmp_path):
    application = create_application(Network())

    class Workflow:
        kwargs = None

        def execute(self, **kwargs):
            self.kwargs = kwargs
            return ("workflow-result",)

    workflow = Workflow()
    request = DWGExportRequest(
        drawing_types=("sld",),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="main_sld",
        document_metadata=_metadata(application.project_lifecycle.context.project_id),
    )

    result = create_dwg_export_workflow_handler(
        workflow,
        application=application,
    )(request)

    assert result == ("workflow-result",)
    assert workflow.kwargs["drawing_types"] == ("sld",)
    assert workflow.kwargs["document_metadata"] == {"sld": request.document_metadata}
    assert callable(workflow.kwargs["on_published"])
    assert callable(workflow.kwargs["on_publish_rollback"])
