"""Canonical UI action and Application acceptance binding for CAD/DWG export."""
from __future__ import annotations

from typing import Any, Callable

from ui.core.action_definition import ActionDefinition
from ui.core.action_router import UIActionRouter


DWG_EXPORT_ACTION_ID = "tool.dwg_export.open"


def register_dwg_export_action(
    router: UIActionRouter,
    open_drawing_manager: Callable[[], Any],
) -> str:
    """Register the Drawing Manager in the canonical Tools action catalogue."""
    if not isinstance(router, UIActionRouter):
        raise TypeError("router must be a UIActionRouter")
    if not callable(open_drawing_manager):
        raise TypeError("open_drawing_manager must be callable")
    router.register_definition(
        ActionDefinition(
            action_id=DWG_EXPORT_ACTION_ID,
            title="Drawing Manager…",
            description="Open the active project's CAD/DWG Drawing Manager.",
            category="CAD Export",
            scope="global",
            metadata={
                "editor_type": "global",
                "plugin_id": "gridforge.plugin.dwg_export",
                "workflow": "drawing_manager",
            },
        ),
        open_drawing_manager,
    )
    return DWG_EXPORT_ACTION_ID


def create_dwg_export_workflow_handler(
    workflow: Any,
    *,
    application: object,
) -> Callable[[Any], Any]:
    """Bind validated UI intent to the plugin workflow and Application register.

    The workflow owns CAD staging/publication. The adapter owns the single
    Application command and exact compensation callback for register acceptance.
    """
    if not callable(getattr(workflow, "execute", None)):
        raise TypeError("workflow must expose execute()")
    if application is None:
        raise TypeError("application is required")

    def execute(request: Any) -> Any:
        from plugins.dwg_export import ApplicationDrawingRegisterAdapter

        drawing_types = tuple(getattr(request, "drawing_types", ()))
        metadata = getattr(request, "document_metadata", None)
        if len(drawing_types) != 1 or metadata is None:
            raise ValueError("A single drawing type and its immutable metadata are required.")
        adapter = ApplicationDrawingRegisterAdapter(
            application,
            document_metadata=metadata,
        )
        on_published, on_publish_rollback = adapter.callbacks()
        return workflow.execute(
            drawing_types=drawing_types,
            symbol_profile=request.symbol_profile,
            output_directory=request.output_directory,
            file_stem=request.file_stem,
            document_metadata={drawing_types[0]: metadata},
            on_published=on_published,
            on_publish_rollback=on_publish_rollback,
        )

    return execute


__all__ = [
    "DWG_EXPORT_ACTION_ID",
    "register_dwg_export_action",
    "create_dwg_export_workflow_handler",
]
