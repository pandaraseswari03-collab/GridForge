import pytest

from core.application.drawing_register import DrawingRegister, DrawingRegisterEntry


def _entry(*, record_id="export-1:sld", revision="A", project_id="project-1"):
    return DrawingRegisterEntry(
        record_id=record_id,
        project_id=project_id,
        drawing_type="sld",
        drawing_number="E-001",
        title="Main Single Line Diagram",
        discipline="Electrical",
        revision=revision,
        status="For Review",
        sheet_size="A3",
        scale="NTS",
        export_id="export-1",
        source_revision="project-revision-1",
        source_document_id="sld-document-1",
        output_location="exports/E-001_A.dwg",
        format="dwg",
        entity_count=12,
        backend_id="oda-file-converter",
        source_kind="sld_export_snapshot",
        source_id="sld-document-1",
    )


def test_drawing_register_round_trip_is_canonical_and_project_scoped():
    register = DrawingRegister.empty("project-1").with_entry(_entry())
    restored = DrawingRegister.from_dict(register.to_dict())

    assert restored == register
    assert restored.project_id == "project-1"
    assert restored.entries[0].record_id == "export-1:sld"


def test_drawing_register_recording_is_idempotent_and_conflicts_fail_closed():
    entry = _entry()
    register = DrawingRegister.empty("project-1").with_entry(entry)
    assert register.with_entry(entry) is register
    with pytest.raises(ValueError, match="different content"):
        register.with_entry(_entry(revision="B"))
    with pytest.raises(ValueError, match="duplicate drawing number/revision"):
        register.with_entry(_entry(record_id="export-2:sld"))


def test_drawing_register_rejects_cross_project_and_invalid_artifact_data():
    with pytest.raises(ValueError, match="different project"):
        DrawingRegister("project-1", (_entry(project_id="project-2"),))
    with pytest.raises(ValueError, match="non-negative integer"):
        DrawingRegisterEntry(
            record_id="bad", project_id="project-1", drawing_type="sld",
            drawing_number="E-001", title="Main SLD", discipline="Electrical",
            revision="A", status="For Review", sheet_size="A3", scale="NTS",
            export_id="export-1", source_revision="r1",
            source_document_id="sld-1", output_location="E-001.dwg",
            format="dwg", entity_count=-1, backend_id="oda",
            source_kind="sld_export_snapshot", source_id="sld-1",
        )


def test_drawing_register_compensation_removes_only_the_named_record():
    entry = _entry()
    register = DrawingRegister.empty("project-1").with_entry(entry)
    compensated = register.without_entry(entry.record_id)

    assert compensated.entries == ()
    assert register.entries == (entry,)
    assert compensated.without_entry(entry.record_id) is compensated


def test_project_package_round_trips_the_drawing_register(tmp_path):
    from core.application.project import ProjectContext
    from core.persistence.project_persistence import ProjectPersistenceService
    from core.network import Network

    context = ProjectContext(project_id="project-1", name="Project", path=None)
    register = DrawingRegister.empty("project-1").with_entry(_entry())
    package = tmp_path / "Project.gridforge"

    persistence = ProjectPersistenceService()
    persistence.save(
        context,
        Network(),
        path=package,
        drawing_register=register,
    )

    loaded = persistence.load(package)
    assert loaded.drawing_register == register.to_dict()


def test_project_package_rejects_a_drawing_register_from_another_project(tmp_path):
    from core.application.project import ProjectContext
    from core.persistence.project_persistence import ProjectPersistenceError, ProjectPersistenceService
    from core.network import Network

    context = ProjectContext(project_id="project-1", name="Project", path=None)
    register = DrawingRegister.empty("project-2")

    with pytest.raises(ProjectPersistenceError, match="different project"):
        ProjectPersistenceService().save(
            context,
            Network(),
            path=tmp_path / "Project.gridforge",
            drawing_register=register,
        )
