"""Canonical reversible Application commands for the project Drawing Register."""
from __future__ import annotations

from uuid import UUID, uuid4
from typing import Any, Callable

from core.application.command import Command
from core.application.reversible import ReversibleCommand
from core.application.results import ApplicationResult
from core.cad.drawing_register import DrawingRegister, DrawingRegisterEntry

SET_DRAWING_REGISTER = "application.drawing_register.replace"
_GOVERNED_DRAWING_STATUSES = frozenset({"Approved", "As Built"})


def _validate_generic_register_transition(
    expected_register: DrawingRegister,
    replacement_register: DrawingRegister,
) -> None:
    """Keep governed issue states outside the generic reversible replacement path.

    Approved/as-built records are immutable through ordinary add/remove/replace
    commands. A future dedicated approval command must supply authenticated
    reviewer authorization and append-only approval evidence.
    """
    expected = {entry.record_id: entry for entry in expected_register.entries}
    replacement = {entry.record_id: entry for entry in replacement_register.entries}

    for record_id, previous in expected.items():
        if previous.status in _GOVERNED_DRAWING_STATUSES:
            if replacement.get(record_id) != previous:
                raise ValueError(
                    "Approved and As Built Drawing Register records are immutable "
                    "through generic replacement; use the governed approval/sign-off workflow."
                )

    for record_id, current in replacement.items():
        if current.status in _GOVERNED_DRAWING_STATUSES:
            if expected.get(record_id) != current:
                raise ValueError(
                    "Generic Drawing Register commands cannot assign Approved or As Built; "
                    "use the governed approval/sign-off workflow."
                )


class SetDrawingRegisterCommand(ReversibleCommand):
    """Replace one immutable project register under the Application command journal."""

    def __init__(
        self,
        *,
        expected_register: DrawingRegister,
        replacement_register: DrawingRegister,
        command_id: UUID | None = None,
        correlation_id: UUID | None = None,
        causation_id: UUID | None = None,
    ) -> None:
        if not isinstance(expected_register, DrawingRegister):
            raise TypeError("expected_register must be a DrawingRegister.")
        if not isinstance(replacement_register, DrawingRegister):
            raise TypeError("replacement_register must be a DrawingRegister.")
        if expected_register == replacement_register:
            raise ValueError("Drawing Register replacement must change the current value.")
        if expected_register.project_id != replacement_register.project_id:
            raise ValueError("Drawing Register replacement cannot change project ownership.")
        _validate_generic_register_transition(expected_register, replacement_register)
        super().__init__(
            command_type=SET_DRAWING_REGISTER,
            payload={
                "expected_register": expected_register,
                "replacement_register": replacement_register,
            },
            command_id=command_id or uuid4(),
            correlation_id=correlation_id,
            causation_id=causation_id,
        )

    def inverse(self) -> Command:
        return SetDrawingRegisterCommand(
            expected_register=self.payload["replacement_register"],
            replacement_register=self.payload["expected_register"],
            correlation_id=self.correlation_id,
            causation_id=self.command_id,
        )


class DrawingRegisterCommandHandlers:
    """Bridge typed Drawing Register commands to the lifecycle-owned project state."""

    def __init__(self, lifecycle: Any) -> None:
        if lifecycle is None:
            raise ValueError("ProjectLifecycleService is required.")
        self._lifecycle = lifecycle

    def handlers(self) -> dict[str, Callable[..., ApplicationResult[Any]]]:
        return {SET_DRAWING_REGISTER: self.execute}

    def execute(self, command: Command, _context: Any, transaction: Any) -> ApplicationResult[Any]:
        if not isinstance(command, SetDrawingRegisterCommand):
            raise TypeError("command must be SetDrawingRegisterCommand.")
        replacement = self._lifecycle.replace_drawing_register(
            command.payload["expected_register"],
            command.payload["replacement_register"],
            transaction,
        )
        return ApplicationResult.success_result(
            value=replacement,
            message="Project Drawing Register updated.",
            metadata={
                "project_id": replacement.project_id,
                "entry_count": len(replacement.entries),
                "atomic": True,
            },
        )


class DrawingRegisterApplicationService:
    """Command-preparation facade; the lifecycle remains the sole state owner."""

    def __init__(self, lifecycle: Any, execute: Callable[[Command], ApplicationResult[Any]]) -> None:
        if lifecycle is None or not callable(execute):
            raise ValueError("lifecycle and Application.execute are required.")
        self._lifecycle = lifecycle
        self._execute = execute

    @property
    def register(self) -> DrawingRegister:
        value = self._lifecycle.drawing_register
        if not isinstance(value, DrawingRegister):
            raise RuntimeError("No active project Drawing Register is available.")
        return value

    def create_replace_command(self, replacement: DrawingRegister) -> SetDrawingRegisterCommand:
        return SetDrawingRegisterCommand(
            expected_register=self.register,
            replacement_register=replacement,
        )

    def create_add_entry_command(self, entry: DrawingRegisterEntry) -> SetDrawingRegisterCommand:
        return self.create_replace_command(self.register.with_entry(entry))

    def create_remove_entry_command(self, record_id: str) -> SetDrawingRegisterCommand:
        current = self.register
        replacement = current.without_entry(record_id)
        if replacement is current:
            raise KeyError(f"Drawing Register record {record_id!r} does not exist.")
        return self.create_replace_command(replacement)

    def add_entry(self, entry: DrawingRegisterEntry) -> ApplicationResult[Any]:
        return self._execute(self.create_add_entry_command(entry))

    def remove_entry(self, record_id: str) -> ApplicationResult[Any]:
        return self._execute(self.create_remove_entry_command(record_id))


__all__ = [
    "SET_DRAWING_REGISTER",
    "SetDrawingRegisterCommand",
    "DrawingRegisterCommandHandlers",
    "DrawingRegisterApplicationService",
]
