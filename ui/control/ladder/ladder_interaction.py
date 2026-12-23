"""Transient Ladder interaction boundary.

Author: Subhendu Mishra

Preview and selection state are presentation-only. Persistent mutations are
immutable Application commands executed through Application.execute().
"""

from __future__ import annotations

from uuid import uuid4
from typing import Any, Callable

from core.application.errors import ApplicationError
from core.application.commands.control_commands import (
    AddControlComponent,
    ConnectControlSignals,
    DisconnectControlSignals,
    MoveLadderElement,
    MoveLadderRung,
    RemoveControlComponent,
)
from ui.control.control_tool_palette import ControlToolDescriptor
from ui.items.control_items import ControlPortDirection, ControlPortPresentation
from ui.control.ladder.ladder_geometry import LadderGeometryPolicy
from ui.canvas.canvas_framework import CanvasInteractionState, CanvasStateMachine
from ui.canvas.engineering_canvas_contract import CanvasInteractionAdapter
from ui.core.selection_manager import SelectionManager


_EXECUTION_REJECTED = object()


class LadderInteraction:
    def __init__(
        self,
        *,
        application: Any,
        canvas: Any,
        on_rung_selected: Callable[[str | None], None] | None = None,
        on_component_selected: Callable[[str | None], None] | None = None,
        on_connection_selected: Callable[[tuple[str, str, str, str] | None], None] | None = None,
        on_status: Callable[[str], None] | None = None,
        selection_manager: SelectionManager | None = None,
    ) -> None:
        self._application = application
        self._canvas = canvas
        self._active: ControlToolDescriptor | None = None
        self._signal_source: ControlPortPresentation | None = None
        self._signal_source_instance_id: str | None = None
        self._move_source: str | None = None
        self._move_source_instance_id: str | None = None
        self._rung_move_source: str | None = None
        self._rung_move_target: int | None = None
        self._selected_rung_id: str | None = None
        self._selected_component_id: str | None = None
        self._selected_component_instance_id: str | None = None
        self._selected_connection: tuple[str, str, str, str] | None = None
        self._selected_connection_instance_ids: tuple[str, str] | None = None
        self._on_rung_selected = on_rung_selected
        self._on_component_selected = on_component_selected
        self._on_connection_selected = on_connection_selected
        self._on_status = on_status
        self._selection_manager = selection_manager
        self._state_machine = CanvasStateMachine(workspace_id="control")
        self._canvas_contract = CanvasInteractionAdapter(workspace_id="control", discipline="control", on_feedback=lambda _state, message: self._status(message))

    @property
    def state(self) -> CanvasInteractionState:
        return self._state_machine.state

    @property
    def active_tool(self) -> ControlToolDescriptor | None:
        return self._active

    @property
    def selected_rung_id(self) -> str | None:
        return self._selected_rung_id

    @property
    def selected_component_id(self) -> str | None:
        return self._selected_component_id

    @property
    def rung_reorder_active(self) -> bool:
        return self._rung_move_source is not None

    @property
    def selected_component_instance_id(self) -> str | None:
        """Return the exact component incarnation currently selected on canvas."""
        return self._selected_component_instance_id

    @property
    def selected_connection(self) -> tuple[str, str, str, str] | None:
        """Return the selected semantic Control connection identity."""
        return self._selected_connection

    @property
    def selected_connection_instance_ids(self) -> tuple[str, str] | None:
        """Return the exact source/target component incarnations selected on canvas."""
        return self._selected_connection_instance_ids

    def activate(self, descriptor: ControlToolDescriptor) -> None:
        self.cancel()
        self._active = descriptor
        self._canvas_contract.set_tool(descriptor.tool_id)
        target = CanvasInteractionState.WIRE_START if descriptor.tool_id == "signal.connect" else CanvasInteractionState.PLACING_PREVIEW
        self._state_machine.transition(target)
        self._status(f"Tool: {descriptor.display_name}")

    def cancel(self) -> None:
        self._canvas.clear_transient_preview()
        self._active = None
        self._canvas_contract.cancel()
        self._signal_source = None
        self._signal_source_instance_id = None
        self._move_source = None
        self._move_source_instance_id = None
        self._rung_move_source = None
        self._rung_move_target = None
        self._state_machine.cancel()

    def clear_project_state(self) -> None:
        self.cancel()
        self._selected_rung_id = None
        self._selected_component_id = None
        self._selected_component_instance_id = None
        self._selected_connection = None
        self._selected_connection_instance_ids = None
        self._canvas.clear_graphical_selection()
        if self._on_rung_selected:
            self._on_rung_selected(None)
        if self._on_component_selected:
            self._on_component_selected(None)
        if self._on_connection_selected:
            self._on_connection_selected(None)

    def select_at(self, x: float, y: float) -> None:
        component = self._canvas.component_at(x, y)
        if component is not None:
            self._select_connection(None)
            self._select_component(str(component.object_id))
            return
        connection = self._canvas.connection_at(x, y)
        if connection is not None and self._canvas.connection_identity_exists(connection):
            self._select_component(None)
            self._select_rung(None)
            self._select_connection(connection)
            self._status(
                f"Selected connection: {connection[0]}.{connection[1]} -> "
                f"{connection[2]}.{connection[3]}"
            )
            return
        rung = self._canvas.rung_at(y)
        if rung is not None:
            self._select_connection(None)
            self._select_component(None)
            self._select_rung(str(rung.rung_id))
            self._status(f"Selected rung {rung.rung_id}.")
            return
        self._select_connection(None)
        self._select_rung(None)
        self._select_component(None)

    def begin_rung_reorder(self, x: float, y: float) -> bool:
        """Begin a presentation-only drag for the already selected rung."""
        if self._active is not None:
            return False
        if self._canvas.component_at(x, y) is not None or self._canvas.connection_at(x, y) is not None:
            return False
        if self._canvas.rung_at(y) is None:
            return False
        rung_id = self._selected_rung_id
        if rung_id is None:
            return False
        try:
            model = self._application.read_control()
        except RuntimeError:
            return False
        rung = next((item for item in model.rungs if str(item.rung_id) == str(rung_id)), None)
        if rung is None:
            return False
        self._rung_move_source = str(rung_id)
        self._rung_move_target = int(rung.order)
        return True

    def preview_rung_reorder(self, y: float) -> None:
        """Update the transient target marker; no Application command is issued."""
        if self._rung_move_source is None:
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self.cancel()
            return
        rung = LadderGeometryPolicy.snap_rung(y, model.rungs)
        if rung is None:
            self._rung_move_target = None
            self._canvas.clear_transient_preview()
            self._status("Move rung: choose a valid destination row.")
            return
        self._rung_move_target = int(rung.order)
        self._canvas.update_rung_move_preview(self._rung_move_target)
        self._status(f"Move rung {self._rung_move_source} to position {self._rung_move_target + 1}.")

    def commit_rung_reorder(self) -> None:
        """Commit a valid drag destination through one immutable Application command."""
        rung_id = self._rung_move_source
        target = self._rung_move_target
        self._rung_move_source = None
        self._rung_move_target = None
        self._canvas.clear_transient_preview()
        if rung_id is None or target is None:
            self._status("Rung move cancelled; no valid destination was selected.")
            return
        try:
            model = self._application.read_control()
        except RuntimeError:
            self._status("Rung move cancelled; no active Control project.")
            return
        current = next((item for item in model.rungs if str(item.rung_id) == rung_id), None)
        if current is None:
            self._status("Rung move cancelled; the selected rung no longer exists.")
            return
        if int(current.order) == target:
            self._status("Rung order unchanged.")
            return
        result = self._execute_command(
            MoveLadderRung(rung_id=rung_id, order=target),
            operation="rung move",
        )
        if result is not _EXECUTION_REJECTED:
            self._status(f"Rung {rung_id} moved to position {target + 1}.")

    def preview(self, x: float, y: float) -> None:
        descriptor = self._active
        if descriptor is None:
            return

        if descriptor.tool_id == "component.move" and self._move_source is not None:
            model = self._application.read_control()
            source = next(
                (item for item in model.components if item.component_id == self._move_source),
                None,
            )
            if source is None or source.component_instance_id != self._move_source_instance_id:
                self._canvas.clear_transient_preview()
                self._move_source = None
                self._move_source_instance_id = None
                self._status("Move source was removed or replaced. Select the current component again.")
                return
            rung, position, error = self._resolve_move_destination(x, y, model, source)
            if error is not None:
                self._canvas.clear_transient_preview()
                self._status(error)
                return
            self._canvas.create_semantic_preview(source.component_type)
            self._canvas.update_semantic_preview(order=rung.order, position=position)
            self._status(f"Move {source.component_id} to {rung.rung_id}, position {position}.")
            return

        if descriptor.component_type is not None:
            rung = LadderGeometryPolicy.snap_rung(y, self._application.read_control().rungs)
            if rung is None:
                self._canvas.clear_transient_preview()
                self._status("No ladder rung at the cursor.")
                return
            position = LadderGeometryPolicy.snap_position(x)
            self._canvas.create_semantic_preview(descriptor.component_type)
            self._canvas.update_semantic_preview(order=rung.order, position=position)
            self._status(f"Place {descriptor.display_name} on {rung.rung_id}, position {position}.")
            return

        if descriptor.tool_id == "signal.connect" and self._signal_source is not None:
            target = self._canvas.port_at(x, y, direction=ControlPortDirection.INPUT)
            self._canvas.show_connection_preview(self._signal_source.scene_position, (float(x), float(y)))
            if target is None:
                self._status("Connect Signal: hover an INPUT port.")
                return
            valid, reason = self._validate_connection(self._signal_source, target)
            self._status(
                f"Valid target: {target.component_id}.{target.port_name}"
                if valid else f"Invalid target: {reason}"
            )

    def place(self, x: float, y: float) -> Any:
        descriptor = self._active
        if descriptor is None:
            self.select_at(x, y)
            return None

        if descriptor.tool_id == "component.remove":
            item = self._canvas.component_at(x, y)
            if item is None:
                self._status("Select a ladder component.")
                return None
            component_id = str(item.object_id)
            component_instance_id = self._canvas.component_incarnation_identity(component_id)
            if component_instance_id is None or not self._select_component(component_id):
                self._status("Removal rejected: the selected component projection is stale. Refresh the Control canvas.")
                return None
            result = self._execute_command(
                RemoveControlComponent(
                    component_id=component_id,
                    component_instance_id=component_instance_id,
                ),
                operation="component removal",
            )
            if result is _EXECUTION_REJECTED:
                return None
            if getattr(result, "success", True):
                self._state_machine.transition(CanvasInteractionState.EQUIPMENT_COMMITTED)
                self._select_component(None)
            self.cancel()
            return result

        if descriptor.tool_id == "component.move":
            if self._move_source is None:
                item = self._canvas.component_at(x, y)
                if item is None:
                    self._status("Select a ladder component to move.")
                    return None
                self._move_source = str(item.object_id)
                self._move_source_instance_id = self._canvas.component_incarnation_identity(self._move_source)
                if self._move_source_instance_id is None or not self._select_component(self._move_source):
                    self._move_source = None
                    self._move_source_instance_id = None
                    self._status("Move rejected: the selected component projection is stale. Refresh the Control canvas.")
                    return None
                self._status(f"Move source selected: {self._move_source}. Choose a destination on a rung.")
                return None

            source_id = self._move_source
            model = self._application.read_control()
            source = next(
                (item for item in model.components if item.component_id == source_id),
                None,
            )
            if source is None or source.component_instance_id != self._move_source_instance_id:
                self._move_source = None
                self._move_source_instance_id = None
                self._canvas.clear_transient_preview()
                self._status("Move rejected: the selected component was removed or replaced. Select it again.")
                return None

            rung, position, error = self._resolve_move_destination(x, y, model, source)
            if error is not None:
                self._status(error)
                return None

            result = self._execute_command(
                MoveLadderElement(component_id=source_id, rung_id=rung.rung_id, position=position, component_instance_id=self._move_source_instance_id),
                operation="component move",
            )
            if result is _EXECUTION_REJECTED:
                return None
            if getattr(result, "success", False):
                self._state_machine.transition(CanvasInteractionState.EQUIPMENT_COMMITTED)
                self.cancel()
            else:
                self._status(
                    getattr(result, "message", None)
                    or f"Move rejected for {source_id}; choose another destination."
                )
            return result

        if descriptor.tool_id == "signal.disconnect":
            identity = self._canvas.connection_at(x, y)
            if identity is None or not self._canvas.connection_identity_exists(identity):
                self._status("Select an existing Control connection.")
                return None
            self._select_connection(identity)
            current_model = self._application.read_control()
            current_connection = next((item for item in current_model.connections if (item.source_component, item.source_output, item.target_component, item.target_input) == identity), None)
            selected_instance_ids = self._selected_connection_instance_ids
            if current_connection is None or selected_instance_ids != (current_connection.source_component_instance_id, current_connection.target_component_instance_id):
                self._status("Selected connection is stale; refresh the Control canvas.")
                self.cancel()
                return None
            result = self._execute_command(
                DisconnectControlSignals(
                    source_component=identity[0],
                    source_output=identity[1],
                    target_component=identity[2],
                    target_input=identity[3],
                    source_component_instance_id=current_connection.source_component_instance_id,
                    target_component_instance_id=current_connection.target_component_instance_id,
                ),
                operation="signal disconnection",
            )
            if result is _EXECUTION_REJECTED:
                return None
            if getattr(result, "success", True):
                self._state_machine.transition(CanvasInteractionState.CONNECTION_COMMITTED)
            self.cancel()
            return result

        if descriptor.tool_id == "signal.connect":
            if self._signal_source is None:
                source = self._canvas.port_at(x, y, direction=ControlPortDirection.OUTPUT)
                if source is None:
                    self._status("Select an OUTPUT port.")
                    return None
                model = self._application.read_control()
                current_source = next((item for item in model.components if item.component_id == source.component_id), None)
                if current_source is None:
                    self._status("Output selection rejected: component no longer exists in the active Control model.")
                    return None
                self._signal_source = source
                self._signal_source_instance_id = current_source.component_instance_id
                self._state_machine.transition(CanvasInteractionState.WIRE_ROUTING)
                self._select_component(source.component_id)
                self._status(f"Output selected: {source.component_id}.{source.port_name}.")
                return None

            target = self._canvas.port_at(x, y, direction=ControlPortDirection.INPUT)
            if target is None:
                self._status("Select an INPUT port.")
                return None
            valid, reason = self._validate_connection(self._signal_source, target)
            if valid:
                valid, reason = self._validate_current_connection(self._signal_source, target)
            if not valid:
                self._status(f"Connection rejected before command: {reason}")
                self.cancel()
                return None

            source = self._signal_source
            current_model = self._application.read_control()
            source_component = next((item for item in current_model.components if item.component_id == source.component_id), None)
            target_component = next((item for item in current_model.components if item.component_id == target.component_id), None)
            if source_component is None or target_component is None or source_component.component_instance_id != self._signal_source_instance_id:
                self._status("Connection rejected: a selected component was replaced or removed; reselect the ports.")
                self.cancel()
                return None
            result = self._execute_command(
                ConnectControlSignals(
                    source_component=source.component_id,
                    source_output=source.port_name,
                    target_component=target.component_id,
                    target_input=target.port_name,
                    source_component_instance_id=source_component.component_instance_id,
                    target_component_instance_id=target_component.component_instance_id,
                ),
                operation="signal connection",
            )
            if result is _EXECUTION_REJECTED:
                return None
            if getattr(result, "success", True):
                self._state_machine.transition(CanvasInteractionState.CONNECTION_COMMITTED)
            self.cancel()
            return result

        if descriptor.component_type is None:
            self._status(f"{descriptor.display_name} uses configuration/selection workflow.")
            return None

        rung = LadderGeometryPolicy.snap_rung(y, self._application.read_control().rungs)
        if rung is None:
            self._status("Select a ladder rung before placing a component.")
            return None
        self._select_rung(str(rung.rung_id))
        position = LadderGeometryPolicy.snap_position(x)
        result = self._execute_command(
            AddControlComponent(
                component_id=f"control-{uuid4().hex[:12]}",
                component_type=descriptor.component_type,
                rung_id=str(rung.rung_id),
                position=position,
                configuration=dict(descriptor.configuration),
            ),
            operation="component placement",
        )
        if result is _EXECUTION_REJECTED:
            return None
        if getattr(result, "success", True):
            self._state_machine.transition(CanvasInteractionState.EQUIPMENT_COMMITTED)
        self.cancel()
        return result

    def _resolve_move_destination(self, x: float, y: float, model: Any, source: Any):
        """Resolve a snapped destination and enforce contiguous rung insertion bounds."""
        rung = LadderGeometryPolicy.snap_rung(y, model.rungs)
        if rung is None:
            return None, None, "Invalid move target: choose a position on a ladder rung."
        position = LadderGeometryPolicy.snap_position(x)
        existing = tuple(rung.component_ids)
        available = len(existing) - (1 if rung.rung_id == source.rung_id else 0)
        if position < 0 or position > available:
            return (
                rung,
                position,
                f"Invalid move position {position} on {rung.rung_id}; "
                f"valid insertion positions are 0 through {available}.",
            )
        return rung, position, None

    def _execute_command(self, command: Any, *, operation: str) -> Any:
        """Translate structured Application rejection into stable Control feedback."""
        try:
            return self._application.execute(command)
        except ApplicationError as exc:
            self._canvas.clear_transient_preview()
            self._status(f"Control {operation} rejected [{exc.code}]: {exc.message}")
            return _EXECUTION_REJECTED

    def _validate_current_connection(
        self,
        source: ControlPortPresentation,
        target: ControlPortPresentation,
    ) -> tuple[bool, str]:
        """Reject port snapshots that no longer match the Application read model."""
        model = self._application.read_control()
        components = {
            component.component_id: component
            for component in model.components
        }
        source_component = components.get(source.component_id)
        target_component = components.get(target.component_id)
        if source_component is None:
            return False, f"stale source component '{source.component_id}' no longer exists"
        if target_component is None:
            return False, f"stale target component '{target.component_id}' no longer exists"
        if source.port_name not in source_component.outputs:
            return False, f"stale source port '{source.component_id}.{source.port_name}' no longer exists"
        if target.port_name not in target_component.inputs:
            return False, f"stale target port '{target.component_id}.{target.port_name}' no longer exists"
        current_source_type = source_component.output_signal_types.get(source.port_name, "unknown")
        current_target_type = target_component.input_signal_types.get(target.port_name, "unknown")
        if current_source_type != source.signal_type:
            return False, f"source port contract changed from {source.signal_type!r} to {current_source_type!r}"
        if current_target_type != target.signal_type:
            return False, f"target port contract changed from {target.signal_type!r} to {current_target_type!r}"
        return self._validate_connection(source, target)

    def _validate_connection(
        self,
        source: ControlPortPresentation,
        target: ControlPortPresentation,
    ) -> tuple[bool, str]:
        if source.direction is not ControlPortDirection.OUTPUT:
            return False, "source must be an OUTPUT port"
        if target.direction is not ControlPortDirection.INPUT:
            return False, "target must be an INPUT port"
        if source.component_id == target.component_id:
            return False, "self-connections are not allowed"
        source_type = source.signal_type
        target_type = target.signal_type
        supported = {"bool", "int", "float"}
        if source_type not in supported or target_type not in supported:
            return False, (
                f"unsupported or unknown signal type: "
                f"{source_type!r} -> {target_type!r}"
            )
        if source_type == "bool" or target_type == "bool":
            if source_type == target_type:
                return True, ""
            return False, f"{source_type} cannot feed {target_type}"
        if source_type in {"int", "float"} and target_type in {"int", "float"}:
            return True, ""
        return False, f"{source_type} cannot feed {target_type}"

    def _select_rung(self, rung_id: str | None) -> None:
        self._selected_rung_id = rung_id
        if self._on_rung_selected:
            self._on_rung_selected(rung_id)

    def _select_component(self, component_id: str | None) -> bool:
        """Apply selection only after the projected component is verified current.

        Validate before changing local state, shared selection, or Inspector callbacks.
        Otherwise a stale projection can leave a rejected component selected.
        """
        previous = self._selected_component_id
        previous_instance_id = self._selected_component_instance_id
        instance_id = (
            self._canvas.component_incarnation_identity(component_id)
            if component_id is not None else None
        )
        component = None
        if component_id is not None:
            if instance_id is None:
                self._status("Component selection rejected: the projected component is no longer current.")
                return False
            try:
                model = self._application.read_control()
            except RuntimeError:
                self._status("Component selection rejected: there is no active Control project.")
                return False
            component = next(
                (item for item in model.components if str(item.component_id) == str(component_id)),
                None,
            )
            if component is None or str(component.component_instance_id) != str(instance_id):
                self._status("Component selection rejected: the projected component is stale. Refresh the Control canvas.")
                return False

        self._selected_component_id = component_id
        self._selected_component_instance_id = instance_id
        if self._selection_manager is not None:
            if previous is not None and previous_instance_id is not None:
                self._selection_manager.deselect(
                    (previous, previous_instance_id), domain="control.component"
                )
            if component_id is not None and instance_id is not None:
                self._selection_manager.select_single(
                    (component_id, instance_id), domain="control.component"
                )
        if component_id is not None and self._selected_connection is not None:
            self._select_connection(None)
        if self._on_component_selected:
            self._on_component_selected(component_id)
        if component is not None and component.rung_id is not None:
            self._select_rung(str(component.rung_id))
        return True

    def _select_connection(self, identity: tuple[str, str, str, str] | None) -> None:
        previous = self._selected_connection
        previous_instance_ids = self._selected_connection_instance_ids
        self._selected_connection = identity
        self._selected_connection_instance_ids = self._canvas.connection_incarnation_identity(identity) if identity is not None else None
        if identity is not None and self._selected_connection_instance_ids is None:
            self._selected_connection = None
            self._status("Connection selection rejected: the projected connection is no longer current.")
        current = self._selected_connection
        current_instance_ids = self._selected_connection_instance_ids
        if self._selection_manager is not None:
            if current is not None and current_instance_ids is not None:
                self._selection_manager.select_single(
                    (*current, *current_instance_ids), domain="control.connection"
                )
            elif previous is not None and previous_instance_ids is not None:
                self._selection_manager.deselect(
                    (*previous, *previous_instance_ids), domain="control.connection"
                )
        if self._on_connection_selected:
            self._on_connection_selected(current)

    def _status(self, message: str) -> None:
        if self._on_status:
            self._on_status(str(message))


__all__ = ["LadderInteraction"]
