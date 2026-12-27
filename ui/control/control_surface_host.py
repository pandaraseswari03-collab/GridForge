# ============================================================
# File: ui/control/control_surface_host.py
# GridForge V2 — Engineering Editor Host Compatibility Adapter
# Author: Subhendu Mishra
# ============================================================

"""Compatibility facade over the canonical Area → Editor → Region host."""

from __future__ import annotations

from collections.abc import Mapping
import os
from pathlib import Path
import tempfile
from typing import Any
from uuid import UUID

from ui.core.qt import QFileDialog, QMessageBox, QWidget, QVBoxLayout, Signal
from ui.core.action_router import UIActionRouter
from ui.editors.common.editor_host import EngineeringEditorHost
from ui.editors.common.tool_shelf import ToolShelf
from ui.tools.tool_definition import ToolDefinition
from ui.tools.tool_mode import ToolMode
from ui.tools.tool_settings import ToolSettings
from ui.editors.control.control_editor import ControlEditor
from ui.editors.protection.protection_editor import ProtectionEditor
from ui.editors.sld.sld_editor import SLDEditor
from ui.editors.study.study_editor import StudyEditor
from ui.editors.library.library_editor import LibraryEditor
from ui.editors.library.library_workspace_view import LibraryWorkspaceView
from ui.workspace.engineering_workspace_tabs import MapWorkspaceView, ReportsWorkspaceView, TopologyWorkspaceView


class ControlSurfaceHost(QWidget):
    """Compatibility facade whose actual composition is the canonical editor host."""

    # One canonical alias table is shared by activation and every region API.
    # Reports is a navigation/presentation alias of the Study editor; it must
    # not create a second owner for Study Cases or immutable result projections.
    _EDITOR_ID_ALIASES = {
        "sld": "sld-editor",
        "control": "control-editor",
        "protection": "protection-editor",
        "study": "study-editor",
        "reports": "study-editor",
        "library": "library-editor",
        "libraries": "library-editor",
    }

    @classmethod
    def _canonical_editor_id(cls, editor_type: str) -> str:
        if not isinstance(editor_type, str) or not editor_type.strip():
            raise TypeError("editor_type must be a non-empty string.")
        return cls._EDITOR_ID_ALIASES.get(editor_type, editor_type)

    region_visibility_changed = Signal(str, str, bool)

    def __init__(
        self,
        *,
        surfaces: Mapping[str, QWidget],
        application: Any | None = None,
        tool_definitions: tuple[ToolDefinition, ...] = (),
        tool_activator: Any | None = None,
        action_router: UIActionRouter | None = None,
        tool_activators: Mapping[str, Any] | None = None,
        tool_active_providers: Mapping[str, Any] | None = None,
        tool_settings_provider: Any | None = None,
        icon_provider: Any | None = None,
        study_runtime: Any | None = None,
        equipment_registry: Any | None = None,
        tool_manager: Any | None = None,
        control_explorer: QWidget | None = None,
        control_inspector: QWidget | None = None,
        control_status: QWidget | None = None,
        protection_explorer: QWidget | None = None,
        protection_inspector: QWidget | None = None,
        protection_diagnostics: QWidget | None = None,
        protection_status: QWidget | None = None,
        project_selection_handler: Any | None = None,
        tool_activation_handler: Any | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        if not surfaces:
            raise ValueError("At least one workspace surface is required.")
        if application is None:
            raise ValueError("application is required.")
        normalized = dict(surfaces)
        if any(not isinstance(key, str) or not key.strip() for key in normalized):
            raise TypeError("Workspace surface IDs must be non-empty strings.")
        if any(not isinstance(widget, QWidget) for widget in normalized.values()):
            raise TypeError("All workspace surfaces must be QWidget instances.")
        if any(not isinstance(item, ToolDefinition) for item in tool_definitions):
            raise TypeError("tool_definitions must contain ToolDefinition objects.")
        for name, widget in (
            ("control_explorer", control_explorer),
            ("control_inspector", control_inspector),
            ("control_status", control_status),
            ("protection_explorer", protection_explorer),
            ("protection_inspector", protection_inspector),
            ("protection_diagnostics", protection_diagnostics),
            ("protection_status", protection_status),
        ):
            if widget is not None and not isinstance(widget, QWidget):
                raise TypeError(f"{name} must be a QWidget when supplied.")

        activators = dict(tool_activators or {})
        if tool_activator is not None:
            activators.setdefault("sld", tool_activator)
        providers = dict(tool_active_providers or {})
        self._tool_settings_provider = tool_settings_provider
        self._application = application
        self._study_runtime = study_runtime
        self._study_reports_view: ReportsWorkspaceView | None = None
        self._study_result_export_handler: Any | None = None
        self._library_view: LibraryWorkspaceView | None = None
        self._host = EngineeringEditorHost(parent=self)
        self._shelves: dict[str, ToolShelf] = {}
        self._sld_document: Any | None = None

        if study_runtime is not None:
            previous_study_activator = activators.get("study")

            def activate_study_tool(tool_id: str) -> object:
                if tool_id == "export":
                    return self.export_selected_study_comparison()
                activate = getattr(study_runtime, "activate", None)
                if callable(activate):
                    return activate(tool_id)
                if callable(previous_study_activator):
                    return previous_study_activator(tool_id)
                return None

            if action_router is not None:
                for definition in tuple(getattr(study_runtime, "definitions", ())):
                    action_id = f"tool.study.{definition.tool_id}"
                    if not action_router.has(action_id):
                        action_router.register(
                            action_id,
                            lambda tool_id=definition.tool_id: activate_study_tool(tool_id),
                        )
            else:
                activators["study"] = activate_study_tool

        def make_tool_shelf(editor_type: str, parent: QWidget) -> ToolShelf:
            definitions = (
                tuple(study_runtime.definitions)
                if editor_type == "study" and study_runtime is not None
                else tool_definitions
            )
            shelf = ToolShelf(
                definitions=definitions,
                activate=activators.get(editor_type),
                action_router=action_router,
                editor_type=editor_type,
                icon_provider=icon_provider,
                active_tool_provider=providers.get(editor_type),
                parent=parent,
            )
            self._shelves[editor_type] = shelf
            return shelf

        if "sld" in normalized:
            sld_editor = SLDEditor(
                canvas=normalized["sld"],
                tool_shelf=make_tool_shelf("sld", self._host),
                parent=self._host,
            )
            self._host.register_editor("sld-editor", sld_editor)
            sld_editor.region_visibility_changed.connect(
                lambda region_id, visible: self.region_visibility_changed.emit(
                    "sld", region_id, visible
                )
            )
            sld_editor.set_maximize_callback(
                lambda maximized: self._host.set_area_maximized("main-sld", maximized)
            )
        if "control" in normalized:
            self._host.register_editor(
                "control-editor",
                ControlEditor(
                    surface=normalized["control"],
                    explorer=control_explorer,
                    inspector=control_inspector,
                    status=control_status,
                    tool_shelf=make_tool_shelf("control", self._host),
                    parent=self._host,
                ),
            )
        if "protection" in normalized:
            self._host.register_editor(
                "protection-editor",
                ProtectionEditor(
                    surface=normalized["protection"],
                    explorer=protection_explorer,
                    inspector=protection_inspector,
                    diagnostics=protection_diagnostics,
                    status=protection_status,
                    tool_shelf=make_tool_shelf("protection", self._host),
                    parent=self._host,
                ),
            )

        study_surface = ReportsWorkspaceView(application, parent=self._host)
        self._study_reports_view = study_surface
        study_surface.set_export_handler(self.export_selected_study_comparison)
        study_surface.set_engineering_report_handlers(
            self._export_engineering_report_document,
            self._export_engineering_report_package,
            self._generate_current_sld_report,
            self._generate_selected_study_report,
        )
        if study_runtime is not None:
            study_runtime.bind_reports_view(study_surface)
        self._host.register_editor(
            "study-editor",
            StudyEditor(
                surface=study_surface,
                tool_shelf=make_tool_shelf("study", self._host),
                parent=self._host,
            ),
        )

        if equipment_registry is not None or tool_manager is not None:
            if equipment_registry is None or tool_manager is None:
                raise ValueError("Libraries workspace requires both EquipmentRegistry and ToolManager.")
            self._library_view = LibraryWorkspaceView(
                application=application,
                equipment_registry=equipment_registry,
                tool_manager=tool_manager,
                project_selection_handler=project_selection_handler,
                tool_activation_handler=tool_activation_handler,
                parent=self._host,
            )
            self._host.register_editor(
                "library-editor",
                LibraryEditor(surface=self._library_view, parent=self._host),
            )

        # Secondary historical views remain compatibility-only aliases; they
        # do not define WorkspaceDefinition/EditorDefinition policy.
        self._host.register_editor("topology", TopologyWorkspaceView(application, parent=self._host))
        self._host.register_editor("map", MapWorkspaceView(parent=self._host))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._host)

    def set_drawing_source_document_navigation_handler(self, handler: Any | None) -> None:
        """Bind canonical project-document activation to the Libraries Drawing Register."""
        if handler is not None and not callable(handler):
            raise TypeError("drawing source document navigation handler must be callable or None.")
        view = self._library_view
        if view is None:
            raise RuntimeError("Libraries workspace is not configured.")
        view.set_drawing_source_document_navigation_handler(handler)

    def bind_study_case_panel(self, panel: Any) -> None:
        """Bind Study Case selection and detailed results into the canonical Reports canvas."""
        reports = self._study_reports_view
        if reports is None:
            raise RuntimeError("ReportsWorkspaceView is not configured.")
        bind = getattr(reports, "bind_study_cases_panel", None)
        if not callable(bind):
            raise RuntimeError("ReportsWorkspaceView does not expose Study Cases integration.")
        bind(panel)
        selected_id = getattr(panel, "selected_case_id", None)
        self.select_study_result(selected_id() if callable(selected_id) else None)

    def select_study_result(self, study_id: object | None) -> None:
        """Select the live result corresponding to the current Explorer identity."""
        reports = self._study_reports_view
        if reports is None:
            return
        select = getattr(reports, "select_result_by_study_id", None)
        if callable(select):
            select(study_id)

    def bind_study_result_export_handler(self, handler: Any) -> None:
        """Bind Application read-model export serialization from the composition root."""
        if not callable(handler):
            raise TypeError("Study result export handler must be callable.")
        self._study_result_export_handler = handler

    def _export_published_study_result(self, result: object) -> None:
        handler = self._study_result_export_handler
        if not callable(handler):
            QMessageBox.information(
                self, "Study Result Export",
                "Published Study Result export is not configured.",
            )
            return
        filename, selected_filter = QFileDialog.getSaveFileName(
            self, "Export Study Result", "study-result.json",
            "JSON result (*.json);;Engineering CSV (*.csv)",
        )
        if not filename:
            return
        destination = Path(filename)
        if destination.suffix.lower() not in {".json", ".csv"}:
            suffix = ".csv" if "CSV" in selected_filter.upper() else ".json"
            destination = destination.with_suffix(suffix)
        temporary_path: Path | None = None
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=destination.parent,
                prefix=f".{destination.name}.", suffix=destination.suffix,
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
            handler(result, str(temporary_path))
            os.replace(temporary_path, destination)
            temporary_path = None
        except Exception as exc:
            QMessageBox.critical(self, "Study Result Export Failed", str(exc))
            return
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink()
                except OSError:
                    pass
        QMessageBox.information(
            self, "Study Result Export",
            f"Study export saved to {destination}",
        )

    def publish_engineering_report_document(self, document: object) -> object:
        """Publish a Control/Protection/other discipline report into the Reports catalog."""
        publisher = getattr(self._application, "publish_engineering_report_document", None)
        if not callable(publisher):
            raise RuntimeError("Application engineering report catalog is not configured.")
        published = publisher(document)
        if self._study_reports_view is not None:
            self._study_reports_view.refresh()
        return published

    def _generate_current_sld_report(self) -> None:
        builder = getattr(self._application, "build_sld_report", None)
        if not callable(builder):
            QMessageBox.information(
                self, "SLD Report", "Application SLD report generation is not configured."
            )
            return
        try:
            builder()
        except Exception as exc:
            QMessageBox.critical(self, "SLD Report Generation Failed", str(exc))
            return
        if self._study_reports_view is not None:
            self._study_reports_view.refresh()

    def _generate_selected_study_report(
        self, execution_ref: tuple[str, str]
    ) -> None:
        if (
            not isinstance(execution_ref, tuple)
            or len(execution_ref) != 2
            or execution_ref[0] not in {"live", "archive"}
            or not isinstance(execution_ref[1], str)
        ):
            QMessageBox.information(
                self, "Study Report", "Select one valid live or archived Study execution."
            )
            return
        builder = getattr(self._application, "build_study_report", None)
        if not callable(builder):
            QMessageBox.information(
                self, "Study Report", "Application Study report generation is not configured."
            )
            return
        try:
            builder(UUID(execution_ref[1]), source=execution_ref[0])
        except Exception as exc:
            QMessageBox.critical(self, "Study Report Generation Failed", str(exc))
            return
        if self._study_reports_view is not None:
            self._study_reports_view.refresh()

    def _save_engineering_report_payload(
        self, payload: str, *, title: str, default_filename: str
    ) -> None:
        if not isinstance(payload, str) or not payload:
            QMessageBox.information(self, title, "Application returned an empty report export.")
            return
        filename, _selected_filter = QFileDialog.getSaveFileName(
            self, title, default_filename, "JSON files (*.json)"
        )
        if not filename:
            return
        destination = Path(filename)
        if destination.suffix.lower() != ".json":
            destination = destination.with_suffix(".json")
        temporary_path: Path | None = None
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=destination.parent,
                prefix=f".{destination.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(payload)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            os.replace(temporary_path, destination)
            temporary_path = None
        except Exception as exc:
            QMessageBox.critical(self, f"{title} Failed", str(exc))
            return
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink()
                except OSError:
                    pass
        QMessageBox.information(self, title, f"Report saved to {destination}")

    def _export_engineering_report_document(self, document: object) -> None:
        exporter = getattr(self._application, "export_engineering_report_document", None)
        if not callable(exporter):
            QMessageBox.information(
                self, "Engineering Report Export",
                "Application engineering report export is not configured.",
            )
            return
        try:
            payload = exporter(document)
        except Exception as exc:
            QMessageBox.critical(self, "Engineering Report Export Failed", str(exc))
            return
        self._save_engineering_report_payload(
            payload,
            title="Engineering Report Export",
            default_filename="engineering-report.json",
        )

    def _export_engineering_report_package(self, documents: tuple[object, ...]) -> None:
        exporter = getattr(self._application, "export_engineering_report_package", None)
        if not callable(exporter):
            QMessageBox.information(
                self, "Engineering Report Package",
                "Application engineering report package export is not configured.",
            )
            return
        try:
            payload = exporter(tuple(documents))
        except Exception as exc:
            QMessageBox.critical(self, "Engineering Report Package Failed", str(exc))
            return
        self._save_engineering_report_payload(
            payload,
            title="Engineering Report Package",
            default_filename="engineering-report-package.json",
        )

    def export_selected_study_comparison(
        self, execution_refs: tuple[tuple[str, str], ...]
    ) -> None:
        """Export exactly the live/archive identities supplied by the Reports view."""
        runtime = self._study_runtime
        reports = self._study_reports_view
        if runtime is None or reports is None:
            QMessageBox.information(self, "Study Result Export", "Study result export is not configured.")
            return
        execution_refs = tuple(execution_refs)
        if any(
            not isinstance(reference, tuple)
            or len(reference) != 2
            or reference[0] not in {"live", "archive"}
            or not isinstance(reference[1], str)
            or not reference[1].strip()
            for reference in execution_refs
        ):
            QMessageBox.information(
                self, "Study Result Export",
                "The Reports selection contains an invalid execution identity.",
            )
            return
        activate = getattr(runtime, "activate", None)
        if callable(activate):
            activate("export")
            self.refresh_tool_shelves()

        if len(execution_refs) > 2:
            QMessageBox.information(
                self, "Study Result Export",
                "Select exactly one execution to export or exactly two executions to compare.",
            )
            return
        if len(execution_refs) == 1:
            selected_result = reports.result_for_execution(
                execution_refs[0][0], execution_refs[0][1]
            )
            if selected_result is not None:
                self._export_published_study_result(selected_result)
                return
            QMessageBox.information(
                self, "Study Result Export",
                "The selected live/archive execution is no longer available.",
            )
            return
        if not execution_refs:
            QMessageBox.information(
                self, "Study Result Export",
                "Select a published result or one/two live/archive executions before exporting.",
            )
            return

        filename, _selected_filter = QFileDialog.getSaveFileName(
            self, "Export Study Comparison", "study-comparison.json",
            "JSON files (*.json)",
        )
        if not filename:
            return
        destination = Path(filename)
        if destination.suffix.lower() != ".json":
            destination = destination.with_suffix(".json")
        temporary_path: Path | None = None
        try:
            payload = runtime.export_selected_comparison(
                execution_refs[0][0], execution_refs[0][1],
                execution_refs[1][0], execution_refs[1][1],
            )
            if not isinstance(payload, str) or not payload:
                raise RuntimeError("Application returned an empty Study comparison export.")
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=destination.parent,
                prefix=f".{destination.name}.", suffix=".tmp", delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(payload)
                temporary_file.flush()
                os.fsync(temporary_file.fileno())
            os.replace(temporary_path, destination)
            temporary_path = None
        except Exception as exc:
            QMessageBox.critical(self, "Study Result Export Failed", str(exc))
            return
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink()
                except OSError:
                    pass
        QMessageBox.information(self, "Study Result Export", f"Study export saved to {destination}")

    @property
    def surface_ids(self) -> tuple[str, ...]:
        return self._host.editor_ids

    @property
    def editor_host(self) -> EngineeringEditorHost:
        return self._host

    def widget(self, editor_id: str) -> QWidget | None:
        """Expose canonical editor lookup to WorkspaceRealizer callers."""
        return self._host.widget(editor_id)

    def set_action_router(self, router: UIActionRouter | None) -> None:
        if router is not None and not isinstance(router, UIActionRouter):
            raise TypeError("router must be a UIActionRouter or None.")
        for shelf in self._shelves.values():
            shelf.set_action_router(router)

    def active_tool_id_for(self, editor_type: str) -> str | None:
        provider = getattr(self._shelves.get(editor_type), "_active_tool_provider", None)
        return provider() if callable(provider) else None

    def tool_definition_for(self, editor_type: str, tool_id: str | None) -> ToolDefinition | None:
        if tool_id is None:
            return None
        shelf = self._shelves.get(editor_type)
        if shelf is None:
            return None
        return next((item for item in shelf.definitions if item.tool_id == tool_id), None)

    def activate(
        self,
        surface_id: str,
        *,
        area: Any | None = None,
        region_id: str | None = None,
        context: Any | None = None,
    ) -> None:
        canonical_id = self._canonical_editor_id(surface_id)
        self._host.activate(canonical_id, area=area, region_id=region_id, context=context)
        if canonical_id == "topology":
            widget = self._host.widget("topology")
            if isinstance(widget, TopologyWorkspaceView):
                widget.refresh()
        elif canonical_id == "study-editor":
            self.refresh_study_results()
        elif canonical_id == "map":
            widget = self._host.widget("map")
            if isinstance(widget, MapWorkspaceView):
                widget.set_document(self._sld_document)

    def bind_library_diagnostics(self, widget: QWidget) -> None:
        """Bind an independent Messages/Validation projection to Libraries."""
        editor = self._host.widget("library-editor")
        bind = getattr(editor, "bind_diagnostics_widget", None) if editor is not None else None
        if not callable(bind):
            raise RuntimeError("Libraries editor is not configured.")
        bind(widget)

    def bind_transient_result_provider(self, provider: Any) -> None:
        """Bind Study Cases immutable transient presentation data to Reports."""
        if self._study_reports_view is None:
            raise RuntimeError("Study Reports view is not configured.")
        self._study_reports_view.bind_transient_result_provider(provider)

    def refresh_study_results(self) -> None:
        """Refresh the Study Results projection from the Application read model."""
        reports = self._study_reports_view
        if reports is not None:
            reports.refresh()

    def focus_engineering_report_catalog(self) -> None:
        """Open the unified immutable engineering report catalog."""
        reports = self._study_reports_view
        if reports is None:
            raise RuntimeError("Study Reports view is not configured.")
        focus = getattr(reports, "focus_engineering_report_catalog", None)
        if not callable(focus):
            raise RuntimeError("Study Reports view does not expose its engineering report catalog.")
        focus()

    def focus_reports_catalog(self) -> None:
        """Open the unified Reports catalog in the canonical Study editor."""
        reports = self._study_reports_view
        if reports is None:
            raise RuntimeError("Study Reports view is not configured.")
        focus = getattr(reports, "focus_execution_catalog", None)
        if not callable(focus):
            raise RuntimeError("Study Reports view does not expose its execution catalog.")
        focus()

    def set_editor_context(self, context: object | None) -> None:
        self._host.set_editor_context(context)

    def set_region_visible(
        self,
        editor_type: str,
        region_id: str,
        visible: bool,
        *,
        user: bool = True,
    ) -> None:
        editor_id = self._canonical_editor_id(editor_type)
        editor = self._host.widget(editor_id)
        if editor is None:
            raise KeyError(f"Unknown editor type: {editor_type!r}")
        visible = bool(visible)
        setter = getattr(editor, "set_region_visible", None)
        if callable(setter):
            setter(region_id, visible, user=user)
        else:
            # Control, Protection and Study editors expose canonical Region
            # widgets and preference-change signals but intentionally do not
            # duplicate the SLD-specific visibility controller. Apply the
            # shared structural-region contract here instead.
            frame = getattr(editor, "region_widget", lambda _id: None)(region_id)
            if frame is None:
                raise KeyError(f"Editor {editor_id!r} does not realize Region {region_id!r}.")
            if region_id in {"header", "canvas", "status"} and not visible:
                raise ValueError(f"Structural region {region_id!r} cannot be hidden.")
            was_visible = not frame.isHidden()
            frame.setVisible(visible)
            if user and was_visible != visible:
                preference_signal = getattr(editor, "workspace_preferences_changed", None)
                emit = getattr(preference_signal, "emit", None)
                if callable(emit):
                    emit()
        editor_signal = getattr(editor, "region_visibility_changed", None)
        if not callable(getattr(editor_signal, "connect", None)):
            effective = self.region_visibility(editor_type, region_id)
            if effective is not None:
                self.region_visibility_changed.emit(editor_type, region_id, effective)

    def region_visibility(self, editor_type: str, region_id: str) -> bool | None:
        """Read the owning editor's effective region visibility without adding state."""
        editor_id = self._canonical_editor_id(editor_type)
        editor = self._host.widget(editor_id)
        if editor is None:
            return None
        query = getattr(editor, "region_visibility", None)
        if callable(query):
            value = query(region_id)
            if value is not None:
                return bool(value)
        widget = getattr(editor, "region_widget", lambda _id: None)(region_id)
        return None if widget is None else not widget.isHidden()

    def toggle_region(self, editor_type: str, region_id: str) -> bool:
        editor_id = self._canonical_editor_id(editor_type)
        editor = self._host.widget(editor_id)
        if editor is None:
            raise KeyError(f"Unknown editor type: {editor_type!r}")
        visible = self.region_visibility(editor_type, region_id)
        if visible is None:
            raise KeyError(f"Unknown editor region: {region_id!r}")
        visible = not visible
        self.set_region_visible(editor_type, region_id, visible)
        return visible

    def refresh_selection_context(self, selected_ids: object) -> None:
        context = self._host.editor_context
        if context is None:
            return
        values = tuple(str(value) for value in (selected_ids or ()))
        engineering = context.engineering.with_updates(selected_ids=values)
        self._host.set_editor_context(
            context.with_updates(
                selection_context={"selected_ids": values},
                engineering=engineering,
            )
        )
        editor = self._host.widget(context.editor.editor_id) if getattr(context, "editor", None) is not None else None
        refresh_contextual = getattr(editor, "update_contextual_regions", None)
        if callable(refresh_contextual):
            refresh_contextual()

    def refresh_tool_shelves(self) -> None:
        for shelf in self._shelves.values():
            shelf.refresh_runtime_state()
        context = self._host.editor_context
        editor = getattr(context, "editor", None) if context is not None else None
        if context is None or editor is None:
            return
        editor_type = str(getattr(editor, "editor_type", ""))
        active_tool = self.active_tool_id_for(editor_type)
        definition = self.tool_definition_for(editor_type, active_tool)
        mode = ToolMode.IDLE
        settings = None
        if definition is not None:
            if definition.default_mode:
                try:
                    mode = ToolMode(definition.default_mode)
                except ValueError:
                    mode = ToolMode.IDLE
            retained = self._tool_settings_provider(editor_type, definition.tool_id) if callable(self._tool_settings_provider) else None
            settings = retained if isinstance(retained, ToolSettings) else ToolSettings(definition.tool_id, definitions=definition.settings)
        engineering = getattr(context, "engineering", None)
        if engineering is not None:
            engineering = engineering.with_updates(active_tool=active_tool)
        self._host.set_editor_context(
            context.with_updates(
                active_tool=active_tool,
                tool_mode=mode,
                tool_settings=settings,
                engineering=engineering,
            )
        )

    def set_region_widgets(
        self,
        editor_type: str,
        *,
        explorer: QWidget | None = None,
        inspector: QWidget | None = None,
        diagnostics: QWidget | None = None,
        status: QWidget | None = None,
        tool_settings: QWidget | None = None,
    ) -> None:
        editor_id = self._canonical_editor_id(editor_type)
        editor = self._host.widget(editor_id)
        if editor is None:
            raise KeyError(f"Unknown editor type: {editor_type!r}")
        widgets = {
            "explorer": explorer,
            "sidebar": inspector,
            "diagnostics": diagnostics,
            "status": status,
            "tool_settings": tool_settings,
        }
        for region_id, widget in widgets.items():
            if widget is None:
                continue
            region = getattr(editor, "region_widget", lambda _id: None)(region_id)
            if region is None:
                raise KeyError(f"Editor {editor_id!r} does not realize Region {region_id!r}.")
            region.set_widget(widget)
        if tool_settings is not None:
            # The settings widget is also used by EditorContext propagation.
            setattr(editor, "_tool_settings", tool_settings)

    def validate_required_region_widgets(
        self,
        editor_type: str,
        required_regions: tuple[str, ...],
    ) -> None:
        """Reject a production editor composition that silently mounts empty placeholders."""
        editor_id = self._canonical_editor_id(editor_type)
        editor = self._host.widget(editor_id)
        if editor is None:
            raise KeyError(f"Unknown editor type: {editor_type!r}")
        missing: list[str] = []
        for region_id in required_regions:
            region = getattr(editor, "region_widget", lambda _id: None)(region_id)
            widget = getattr(region, "contained_widget", None) if region is not None else None
            # The canonical editors use a bare QWidget only as a construction
            # fallback. Required production regions must receive real widgets
            # from the composition root before workspace activation.
            if widget is None or type(widget) is QWidget:
                missing.append(str(region_id))
        if missing:
            raise RuntimeError(
                f"Editor {editor_id!r} is missing required populated regions: "
                f"{', '.join(missing)}. Inject their canonical presentation widgets "
                "before activating the workspace."
            )

    def configure_sld_document_lifecycle(
        self,
        document_manager: Any,
        *,
        activate,
        new_document,
        close_document,
    ) -> None:
        editor = self._host.widget("sld-editor")
        if editor is None:
            raise RuntimeError("SLD editor is not configured.")
        setter = getattr(editor, "set_document_lifecycle", None)
        if not callable(setter):
            raise RuntimeError("SLD editor does not expose document lifecycle binding.")
        setter(
            document_manager,
            activate=activate,
            new_document=new_document,
            close_document=close_document,
        )

    def refresh_sld_document_tabs(self) -> None:
        editor = self._host.widget("sld-editor")
        if editor is not None:
            refresh = getattr(editor, "refresh_document_tabs", None)
            if callable(refresh):
                refresh()

    @property
    def sld_document(self) -> Any | None:
        """Return the document currently adopted by the SLD workspace surface."""
        return self._sld_document

    def set_sld_document(self, document: Any | None) -> None:
        self._sld_document = document
        context = self._host.editor_context
        if context is not None and callable(getattr(context, "with_updates", None)):
            engineering = getattr(context, "engineering", None)
            if engineering is not None and callable(getattr(engineering, "with_updates", None)):
                engineering = engineering.with_updates(document_id=getattr(document, "document_id", None))
                context = context.with_updates(document_id=getattr(document, "document_id", None), engineering=engineering)
                self._host.set_editor_context(context)
                editor = self._host.widget("sld-editor")
                setter = getattr(editor, "set_editor_context", None)
                if callable(setter):
                    setter(context)
        map_widget = self._host.widget("map")
        if isinstance(map_widget, MapWorkspaceView):
            map_widget.set_document(document)


__all__ = ["ControlSurfaceHost"]
