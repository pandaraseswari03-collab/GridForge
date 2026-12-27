from types import SimpleNamespace

import pytest

from core.plugin_sdk import SUPPORTED_PLUGIN_API_VERSION, EngineeringPluginHost
from plugins.dwg_export import (
    DWGExportConfiguration,
    DWGExportPlugin,
    PLUGIN_DESCRIPTOR,
    SymbolRegistry,
    compose_dwg_export_workflow,
)


def test_dwg_export_plugin_has_stable_engineering_plugin_descriptor():
    assert PLUGIN_DESCRIPTOR.plugin_id == "gridforge.plugin.dwg_export"
    assert PLUGIN_DESCRIPTOR.api_version == SUPPORTED_PLUGIN_API_VERSION
    assert "dwg_export" in PLUGIN_DESCRIPTOR.capabilities


def test_dwg_export_configuration_requires_explicit_symbol_registry():
    with pytest.raises(TypeError, match="SymbolRegistry"):
        DWGExportConfiguration(executable="oda-file-converter", symbol_registry=object())


def test_dwg_export_plugin_fails_closed_without_host_configuration():
    application = object()
    plugin = DWGExportPlugin()
    host = EngineeringPluginHost(application)

    with pytest.raises(RuntimeError, match="dwg_export_configuration"):
        host.activate(plugin, services={})

    assert host.active_plugin_ids == ()
    assert plugin.plugin_id == "gridforge.plugin.dwg_export"
    with pytest.raises(RuntimeError, match="not active"):
        _ = plugin.export_service


def test_dwg_export_plugin_rejects_incompatible_host_api_before_backend_setup():
    plugin = DWGExportPlugin()
    context = SimpleNamespace(
        application=object(),
        services={},
        metadata={"host_supported_plugin_api_versions": frozenset({"V1.0"})},
    )

    with pytest.raises(RuntimeError, match="requires SDK API"):
        plugin.initialize(context)


def test_dwg_export_plugin_shutdown_is_safe_before_activation():
    plugin = DWGExportPlugin()
    plugin.shutdown()
    with pytest.raises(RuntimeError, match="not active"):
        _ = plugin.export_service


def test_dwg_export_plugin_uses_canonical_host_activation_and_teardown(tmp_path):
    executable = tmp_path / "oda-file-converter"
    executable.write_text("configured test executable", encoding="utf-8")
    executable.chmod(0o755)
    registry = SymbolRegistry()
    plugin = DWGExportPlugin()
    host = EngineeringPluginHost(object())

    host.activate(
        plugin,
        services={
            "dwg_export_configuration": DWGExportConfiguration(
                executable=executable,
                symbol_registry=registry,
            )
        },
    )

    assert host.active_plugin_ids == (plugin.plugin_id,)
    assert plugin.configuration.symbol_registry is registry
    assert plugin.export_service is not None

    host.shutdown_all()

    assert host.active_plugin_ids == ()
    with pytest.raises(RuntimeError, match="not active"):
        _ = plugin.export_service



def test_dwg_workflow_composition_uses_explicit_host_configuration_and_builder_factory(tmp_path):
    executable = tmp_path / "oda-file-converter"
    executable.write_text("configured test executable", encoding="utf-8")
    executable.chmod(0o755)
    application = object()
    host = EngineeringPluginHost(application)
    configuration = DWGExportConfiguration(
        executable=executable,
        symbol_registry=SymbolRegistry(),
    )
    received = []

    def factory(actual_application):
        received.append(actual_application)
        return lambda _drawing_type, _profile: None

    plugin, workflow = compose_dwg_export_workflow(
        host,
        application=application,
        configuration=configuration,
        plan_builder_factory=factory,
    )

    assert received == [application]
    assert plugin.plugin_id in host.active_plugin_ids
    assert plugin.configuration is configuration
    assert workflow is not None

    host.shutdown_all()
    assert host.active_plugin_ids == ()


def test_dwg_workflow_composition_compensates_plugin_activation_when_factory_fails(tmp_path):
    executable = tmp_path / "oda-file-converter"
    executable.write_text("configured test executable", encoding="utf-8")
    executable.chmod(0o755)
    host = EngineeringPluginHost(object())

    with pytest.raises(TypeError, match="return a callable plan builder"):
        compose_dwg_export_workflow(
            host,
            application=object(),
            configuration=DWGExportConfiguration(
                executable=executable,
                symbol_registry=SymbolRegistry(),
            ),
            plan_builder_factory=lambda _application: None,
        )

    assert host.active_plugin_ids == ()
