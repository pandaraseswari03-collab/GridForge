"""Explicit composition of the trusted DWG plugin and its immutable-plan workflow."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any

from core.plugin_sdk import EngineeringPluginHost

from .drawing_plan import DrawingPlan, SymbolProfile
from .plugin import DWGExportConfiguration, DWGExportPlugin
from .workflow import DWGExportWorkflow


PlanBuilderFactory = Callable[[Any], Callable[[str, SymbolProfile], DrawingPlan]]


def compose_dwg_export_workflow(
    host: EngineeringPluginHost,
    *,
    application: Any,
    configuration: DWGExportConfiguration,
    plan_builder_factory: PlanBuilderFactory,
) -> tuple[DWGExportPlugin, DWGExportWorkflow]:
    """Activate DWG export only from explicit host-approved configuration.

    The caller owns the Application and the plan-builder factory. The factory
    must bind approved SLD/Control snapshot providers, coordinate transforms,
    and entity builders to that Application; this function never infers them.
    If workflow composition fails after plugin activation, activation is
    compensated through the same canonical EngineeringPluginHost.
    """
    if not isinstance(host, EngineeringPluginHost):
        raise TypeError("host must be the canonical EngineeringPluginHost")
    if application is None:
        raise TypeError("application is required")
    if not isinstance(configuration, DWGExportConfiguration):
        raise TypeError("configuration must be DWGExportConfiguration")
    if not callable(plan_builder_factory):
        raise TypeError("plan_builder_factory must be callable")

    plugin = DWGExportPlugin()
    host.activate(
        plugin,
        services={"dwg_export_configuration": configuration},
    )
    try:
        plan_builder = plan_builder_factory(application)
        if not callable(plan_builder):
            raise TypeError("plan_builder_factory must return a callable plan builder")
        workflow = DWGExportWorkflow(
            plan_builder,
            plugin.export_service.export,
        )
    except BaseException as composition_error:
        try:
            host.deactivate(plugin.plugin_id)
        except BaseException as cleanup_error:
            raise BaseExceptionGroup(
                "DWG export workflow composition and plugin rollback both failed",
                [composition_error, cleanup_error],
            ) from composition_error
        raise
    return plugin, workflow


__all__ = ["PlanBuilderFactory", "compose_dwg_export_workflow"]
