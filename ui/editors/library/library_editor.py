"""Canonical Libraries workspace editor."""
from __future__ import annotations

from ui.core.qt import QLabel, QListWidget, QSplitter, QVBoxLayout, QWidget, Qt, Signal
from ui.editors.common.editor_host import EditorRegionFrame


class LibraryEditor(QWidget):
    """Area → Editor → Region realization for equipment and model libraries."""

    workspace_preferences_changed = Signal()
    region_visibility_changed = Signal(str, bool)
    editor_type = "library"
    DEFAULT_REGION_ID = "canvas"

    def __init__(self, *, surface: QWidget, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        if not isinstance(surface, QWidget):
            raise TypeError("surface must be a QWidget.")
        self._editor_context = None
        self._surface = surface
        header = EditorRegionFrame("Library Header", parent=self)
        header.set_widget(QLabel("Engineering Libraries", header))
        explorer = EditorRegionFrame("Library Explorer", parent=self)
        self._navigation = QListWidget(explorer)
        self._navigation.setObjectName("LibraryWorkspaceNavigation")
        self._navigation.setAccessibleName("Engineering library navigation")
        self._navigation.setAccessibleDescription(
            "Choose Equipment Library, Model Library, Simulation Providers, Project Equipment or Drawing Register. "
            "The selected destination is shown in the main Library workspace."
        )
        self._navigation.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._navigation.addItem("Equipment Library")
        self._navigation.addItem("Model Library")
        self._navigation.addItem("Simulation Providers")
        self._navigation.addItem("Project Equipment")
        self._navigation.addItem("Drawing Register")
        self._navigation.setCurrentRow(0)
        explorer.set_widget(self._navigation)
        canvas = EditorRegionFrame("Library Canvas", parent=self)
        canvas.set_widget(surface)
        diagnostics = EditorRegionFrame("Library Diagnostics", parent=self)
        diagnostics.set_widget(QLabel(
            "Application event and validation projections are shared with the other workspaces.",
            diagnostics,
        ))
        status = EditorRegionFrame("Library Status", parent=self)
        status.set_widget(QLabel("Ready", status))
        body = QSplitter(Qt.Orientation.Horizontal, self)
        body.addWidget(explorer)
        body.addWidget(canvas)
        body.setStretchFactor(0, 0)
        body.setStretchFactor(1, 1)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(header)
        root.addWidget(body, 1)
        root.addWidget(diagnostics)
        root.addWidget(status)
        self._region_widgets = {
            "header": header, "explorer": explorer, "canvas": canvas,
            "diagnostics": diagnostics, "status": status,
        }
        self._region_splitters = {"body": body}
        body.splitterMoved.connect(lambda *_args: self.workspace_preferences_changed.emit())
        activate_tab = getattr(surface, "activate_tab", None)
        if not callable(activate_tab):
            raise TypeError("Libraries surface must provide activate_tab().")
        set_navigation_bar_visible = getattr(surface, "set_navigation_bar_visible", None)
        if not callable(set_navigation_bar_visible):
            raise TypeError(
                "Libraries surface must support one canonical navigation bar."
            )
        # LibraryEditor owns the visible Explorer navigation. The embedded
        # QTabWidget remains the page stack, but its duplicate tab bar is hidden.
        set_navigation_bar_visible(False)
        destinations = ("equipment", "models", "providers", "project", "drawing_register")
        self._navigation.currentRowChanged.connect(
            lambda index: activate_tab(destinations[index])
            if 0 <= index < len(destinations) else None
        )

    def region_widget(self, region_id: str) -> QWidget | None:
        return self._region_widgets.get(region_id)

    def region_visibility(self, region_id: str) -> bool | None:
        frame = self._region_widgets.get(region_id)
        return None if frame is None else not frame.isHidden()

    def set_region_visible(self, region_id: str, visible: bool, *, user: bool = True) -> None:
        if not isinstance(visible, bool):
            raise TypeError("visible must be bool.")
        frame = self._region_widgets.get(region_id)
        if frame is None:
            raise KeyError(f"Unknown Libraries region: {region_id!r}")
        if region_id in {"header", "canvas", "status"} and not visible:
            raise ValueError(f"Structural region {region_id!r} cannot be hidden.")
        was_visible = not frame.isHidden()
        frame.setVisible(visible)
        if user and was_visible != visible:
            self.region_visibility_changed.emit(region_id, visible)

    def workspace_region_visibility(self) -> dict[str, bool]:
        return {key: not value.isHidden() for key, value in self._region_widgets.items()}

    def workspace_splitter_sizes(self) -> dict[str, tuple[int, ...]]:
        return {
            key: tuple(int(value) for value in splitter.sizes())
            for key, splitter in self._region_splitters.items()
            if splitter.count() >= 2 and sum(splitter.sizes()) > 0
        }

    def apply_editor_definition(self, definition: object) -> None:
        preferred: dict[str, int] = {}
        for region in getattr(definition, "regions", ()) or ():
            region_id = getattr(region, "region_id", "")
            frame = self._region_widgets.get(region_id)
            if frame is not None:
                frame.setVisible(bool(getattr(region, "visible", True)))
                minimum = int(getattr(region, "minimum_size", 0) or 0)
                if region_id in {"explorer", "canvas"}:
                    frame.setMinimumWidth(minimum)
                elif region_id in {"header", "diagnostics", "status"}:
                    frame.setMinimumHeight(minimum)
                value = getattr(region, "preferred_size", None)
                if value is not None:
                    preferred[region_id] = int(value)
        body = self._region_splitters["body"]
        if body.width() > 0:
            explorer_width = preferred.get("explorer", 220)
            body.setSizes([explorer_width, max(1, body.width() - explorer_width)])

    def reset_workspace_preferences(self, definition: object) -> None:
        self.apply_editor_definition(definition)

    def apply_workspace_preferences(self, *, region_visibility: object = None, splitter_sizes: object = None) -> None:
        if region_visibility is not None:
            if not isinstance(region_visibility, dict):
                raise TypeError("region_visibility must be a mapping.")
            for region_id, visible in region_visibility.items():
                if type(visible) is not bool or region_id not in self._region_widgets:
                    raise ValueError(f"Invalid library region preference: {region_id!r}.")
                if region_id in {"header", "canvas", "status"} and not visible:
                    raise ValueError(f"Structural region {region_id!r} cannot be hidden.")
                self._region_widgets[region_id].setVisible(visible)
        if splitter_sizes is not None:
            if not isinstance(splitter_sizes, dict):
                raise TypeError("splitter_sizes must be a mapping.")
            for splitter_id, values in splitter_sizes.items():
                splitter = self._region_splitters.get(splitter_id)
                if splitter is None or not isinstance(values, (tuple, list)) or len(values) != splitter.count():
                    raise ValueError(f"Invalid library splitter preference: {splitter_id!r}.")
                if any(type(value) is not int or value < 0 for value in values) or sum(values) <= 0:
                    raise ValueError("Library splitter dimensions must be non-negative with positive extent.")
                splitter.setSizes(list(values))

    def bind_diagnostics_widget(self, widget: QWidget) -> None:
        """Mount an independent Messages projection in this editor's Diagnostics Region."""
        if not isinstance(widget, QWidget):
            raise TypeError("diagnostics widget must be a QWidget.")
        self._region_widgets["diagnostics"].set_widget(widget)

    def set_editor_context(self, context: object | None) -> None:
        self._editor_context = context
        refresh = getattr(self._surface, "set_editor_context", None)
        if callable(refresh):
            refresh(context)

    def dispose_editor(self) -> None:
        """Release the Library surface's owned Application subscriptions."""
        dispose = getattr(self._surface, "dispose", None)
        if callable(dispose):
            dispose()
        self._editor_context = None

    def deactivate_workspace(self) -> None:
        self._editor_context = None


__all__ = ["LibraryEditor"]
