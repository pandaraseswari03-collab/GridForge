from __future__ import annotations

from pathlib import Path
import json

import pytest

from plugins.dwg_export.drawing_plan import DrawingDocumentMetadata, DrawingPlan, SymbolProfile
from plugins.dwg_export.service import ExportResult
from plugins.dwg_export.workflow import DWGExportWorkflow


def _plan(kind: str, revision: str = "r7") -> DrawingPlan:
    return DrawingPlan(
        project_id="plant-project",
        export_id=f"export-{kind}",
        source_revision=revision,
        symbol_profile=SymbolProfile.ANSI_IEEE,
        drawing_types=(kind,),
        entities=(),
    )


def _export(plan: DrawingPlan, destination: Path) -> ExportResult:
    destination.write_bytes(b"ACAD-DWG-placeholder")
    return ExportResult(
        destination=destination,
        format="dwg",
        entity_count=len(plan.entities),
        backend_id="test-backend",
        project_id=plan.project_id,
        source_revision=plan.source_revision,
        source_kind=plan.source_kind,
        source_id=plan.source_id,
        source_document_id=plan.source_document_id,
    )


def test_workflow_publishes_separate_drawings_after_both_are_staged(tmp_path) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    results = workflow.execute(
        drawing_types=("control", "sld"),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="plant_A",
    )

    assert [item.destination.name for item in results] == [
        "plant_A_SLD.dwg", "plant_A_CONTROL.dwg"
    ]
    assert all(item.destination.is_file() for item in results)
    assert not list(tmp_path.glob(".gridforge-dwg-*"))


def test_workflow_refuses_mixed_project_revisions(tmp_path) -> None:
    workflow = DWGExportWorkflow(
        lambda kind, _profile: _plan(kind, "r7" if kind == "sld" else "r8"),
        _export,
    )

    with pytest.raises(RuntimeError, match="one project and revision"):
        workflow.execute(
            drawing_types=("sld", "control"),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
        )
    assert not list(tmp_path.glob("*.dwg"))


def test_workflow_does_not_overwrite_existing_output(tmp_path) -> None:
    existing = tmp_path / "plant_A_SLD.dwg"
    existing.write_bytes(b"keep")
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    with pytest.raises(FileExistsError):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
        )
    assert existing.read_bytes() == b"keep"


def test_workflow_rolls_back_if_later_staged_export_fails(tmp_path) -> None:
    calls = 0

    def exporter(plan: DrawingPlan, destination: Path) -> ExportResult:
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("backend failure")
        return _export(plan, destination)

    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), exporter)
    with pytest.raises(RuntimeError, match="backend failure"):
        workflow.execute(
            drawing_types=("sld", "control"),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
        )
    assert not list(tmp_path.glob("*.dwg"))
    assert not list(tmp_path.glob(".gridforge-dwg-*"))



def test_workflow_attaches_document_metadata_to_each_immutable_plan(tmp_path) -> None:
    captured: list[DrawingPlan] = []

    def builder(kind: str, _profile: SymbolProfile) -> DrawingPlan:
        return _plan(kind)

    def exporter(plan: DrawingPlan, destination: Path) -> ExportResult:
        captured.append(plan)
        return _export(plan, destination)

    metadata = DrawingDocumentMetadata(
        project_name="Nimbol Plant",
        project_id="plant-project",
        drawing_number="GF-EL-SLD-001",
        title="Plant Single Line Diagram",
    )
    workflow = DWGExportWorkflow(builder, exporter)

    workflow.execute(
        drawing_types=("sld",),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="plant_A",
        document_metadata=metadata,
    )

    assert len(captured) == 1
    assert captured[0].schema_version == 2
    assert captured[0].document_metadata == metadata



def test_workflow_compensates_published_files_when_register_commit_fails(tmp_path) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    def fail_register_commit(results) -> None:
        assert len(results) == 1
        assert results[0].destination.is_file()
        raise RuntimeError("Drawing Register command rejected")

    with pytest.raises(RuntimeError, match="Drawing Register command rejected"):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
            on_published=fail_register_commit,
        )

    assert not (tmp_path / "plant_A_SLD.dwg").exists()
    assert not list(tmp_path.glob(".gridforge-dwg-*"))


def test_workflow_commits_register_callback_only_after_all_files_publish(tmp_path) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)
    committed = []

    results = workflow.execute(
        drawing_types=("sld", "control"),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="plant_A",
        on_published=lambda published: committed.extend(published),
    )

    assert len(committed) == 2
    assert all(item.destination.is_file() for item in committed)
    assert tuple(committed) == results




def test_workflow_compensates_register_commit_if_completion_journal_write_fails(tmp_path, monkeypatch) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)
    committed = []
    compensated = []

    def write_journal(path, record) -> None:
        if record["state"] == "COMPLETE":
            raise OSError("simulated completion journal failure")
        DWGExportWorkflow._write_journal_original(path, record)

    monkeypatch.setattr(
        DWGExportWorkflow,
        "_write_journal_original",
        staticmethod(DWGExportWorkflow._write_journal),
        raising=False,
    )
    monkeypatch.setattr(DWGExportWorkflow, "_write_journal", staticmethod(write_journal))

    def commit(results) -> None:
        committed.extend(results)

    def compensate(results) -> None:
        assert tuple(results) == tuple(committed)
        compensated.extend(results)

    with pytest.raises(OSError, match="completion journal failure"):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
            on_published=commit,
            on_publish_rollback=compensate,
        )

    assert len(committed) == 1
    assert compensated == committed
    assert not (tmp_path / "plant_A_SLD.dwg").exists()
    assert not list((tmp_path / ".gridforge-export-journal").glob("*.json"))


def test_workflow_retains_published_files_when_register_compensation_is_unavailable(tmp_path, monkeypatch) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    def write_journal(path, record) -> None:
        if record["state"] == "COMPLETE":
            raise OSError("simulated completion journal failure")
        DWGExportWorkflow._write_journal_original(path, record)

    monkeypatch.setattr(
        DWGExportWorkflow,
        "_write_journal_original",
        staticmethod(DWGExportWorkflow._write_journal),
        raising=False,
    )
    monkeypatch.setattr(DWGExportWorkflow, "_write_journal", staticmethod(write_journal))

    with pytest.raises(RuntimeError, match="files were retained"):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_A",
            on_published=lambda _results: None,
        )

    published = tmp_path / "plant_A_SLD.dwg"
    assert published.is_file()
    journals = list((tmp_path / ".gridforge-export-journal").glob("*.json"))
    assert len(journals) == 1
    record = json.loads(journals[0].read_text(encoding="utf-8"))
    assert record["state"] == "RECOVERY_REQUIRED"
    assert "compensation" in record["register_compensation_error"].lower()


def test_workflow_writes_completed_durable_recovery_journal(tmp_path) -> None:
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    results = workflow.execute(
        drawing_types=("sld",),
        symbol_profile="ansi_ieee",
        output_directory=tmp_path,
        file_stem="plant_A",
    )

    journals = list((tmp_path / ".gridforge-export-journal").glob("*.json"))
    assert len(journals) == 1
    record = json.loads(journals[0].read_text(encoding="utf-8"))
    assert record["schema_version"] == 1
    assert record["project_id"] == "plant-project"
    assert record["state"] == "COMPLETE"
    assert record["register_commit_required"] is False
    assert record["files"][0]["published"] is True
    assert record["files"][0]["final_name"] == results[0].destination.name
    assert record["files"][0]["sha256"]


def test_workflow_keeps_incomplete_journal_and_blocks_new_exports(tmp_path) -> None:
    journal_directory = tmp_path / ".gridforge-export-journal"
    journal_directory.mkdir()
    pending = journal_directory / "interrupted-export.json"
    pending.write_text(json.dumps({
        "schema_version": 1,
        "state": "FILES_PUBLISHED",
        "export_id": "interrupted-export",
        "project_id": "plant-project",
    }), encoding="utf-8")
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    with pytest.raises(RuntimeError, match="incomplete export-recovery journal"):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_B",
        )

    assert pending.is_file()
    assert not (tmp_path / "plant_B_SLD.dwg").exists()


def test_workflow_rejects_corrupt_recovery_journal_without_overwriting(tmp_path) -> None:
    journal_directory = tmp_path / ".gridforge-export-journal"
    journal_directory.mkdir()
    corrupt = journal_directory / "corrupt.json"
    corrupt.write_text("{not-json", encoding="utf-8")
    workflow = DWGExportWorkflow(lambda kind, _profile: _plan(kind), _export)

    with pytest.raises(RuntimeError, match="Cannot safely inspect"):
        workflow.execute(
            drawing_types=("sld",),
            symbol_profile="ansi_ieee",
            output_directory=tmp_path,
            file_stem="plant_C",
        )

    assert corrupt.is_file()
    assert not (tmp_path / "plant_C_SLD.dwg").exists()
