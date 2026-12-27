from __future__ import annotations

from types import SimpleNamespace

from plugins.dwg_export import (
    ApplicationDrawingSnapshot,
    DrawingDocumentMetadata,
    DrawingPlan,
    DrawingPlanFactory,
    DrawingSheet,
    SymbolProfile,
    compare_drawing_plans,
    drawing_plan_to_dict,
    serialize_drawing_plan,
)
from plugins.dwg_export.backends.oda_file_converter import ODAFileConverterBackend


def _metadata() -> DrawingDocumentMetadata:
    return DrawingDocumentMetadata(
        project_name="Plant Unit 01",
        project_id="project-001",
        drawing_number="GF-EL-001",
        title="Main Single Line Diagram",
        sheet_size="A1",
        scale="NTS",
    )


def _sheet(
    sheet_id: str,
    sequence: int,
    sheet_number: str,
    *,
    title: str | None = None,
    center: tuple[float, float] = (0.0, 0.0),
    height: float = 1000.0,
) -> DrawingSheet:
    return DrawingSheet(
        sheet_id=sheet_id,
        sequence=sequence,
        sheet_number=sheet_number,
        title=title or f"Sheet {sheet_number}",
        sheet_size="A1",
        scale="1:1",
        view_center=center,
        view_height=height,
    )


def _plan(sheets: tuple[DrawingSheet, ...], *, revision: str = "R0") -> DrawingPlan:
    return DrawingPlan(
        project_id="project-001",
        export_id=f"export-{revision}",
        source_revision=revision,
        symbol_profile=SymbolProfile.IEC_60617,
        drawing_types=("sld",),
        entities=(),
        schema_version=3,
        document_metadata=_metadata(),
        sheets=sheets,
    )


def test_schema_v3_canonicalizes_sheets_and_serializes_explicit_viewports():
    second = _sheet("sheet-002", 2, "02", center=(500.0, 0.0), height=500.0)
    first = _sheet("sheet-001", 1, "01")
    plan = _plan((second, first))

    assert tuple(sheet.sheet_id for sheet in plan.sheets) == ("sheet-001", "sheet-002")
    payload = drawing_plan_to_dict(plan)
    assert [sheet["sheet_number"] for sheet in payload["sheets"]] == ["01", "02"]
    assert payload["sheets"][1]["view_center"] == [500.0, 0.0]
    assert '"sheets"' in serialize_drawing_plan(plan)
    manifest = ODAFileConverterBackend._build_export_manifest(
        plan,
        SimpleNamespace(schema_version=1, catalogue_version="test-1", fingerprint="a" * 64),
        "ACAD2018",
    )
    assert manifest["manifest_schema_version"] == 2
    assert manifest["drawing_plan_schema_version"] == 3
    assert manifest["sheets"][1]["sheet_id"] == "sheet-002"


def test_legacy_schema_two_serialization_remains_single_sheet_compatible():
    legacy = DrawingPlan(
        project_id="project-001",
        export_id="legacy-export",
        source_revision="R0",
        symbol_profile=SymbolProfile.IEC_60617,
        drawing_types=("sld",),
        entities=(),
        schema_version=2,
        document_metadata=_metadata(),
    )

    assert "sheets" not in drawing_plan_to_dict(legacy)


def test_schema_v3_requires_metadata_and_sheets_and_rejects_duplicate_identity():
    import pytest

    with pytest.raises(ValueError, match="requires document metadata and at least one sheet"):
        DrawingPlan(
            project_id="project-001",
            export_id="invalid",
            source_revision="R0",
            symbol_profile=SymbolProfile.IEC_60617,
            drawing_types=("sld",),
            entities=(),
            schema_version=3,
            document_metadata=_metadata(),
        )

    with pytest.raises(ValueError, match="duplicate sheet_id"):
        _plan((_sheet("same", 1, "01"), _sheet("SAME", 2, "02")))

    with pytest.raises(ValueError, match="duplicate sheet_number"):
        _plan((_sheet("one", 1, "01"), _sheet("two", 2, "01")))


def test_drawing_plan_factory_builds_schema_three_from_detached_snapshot():
    snapshot = ApplicationDrawingSnapshot(
        project_id="project-001",
        export_id="factory-export",
        source_revision="revision-7",
        source_kind="detached_test_snapshot",
        source_id="snapshot-001",
        symbol_profile=SymbolProfile.ANSI_IEEE,
        drawing_types=("sld",),
        entities=(),
    )

    plan = DrawingPlanFactory.from_snapshot(
        snapshot,
        document_metadata=_metadata(),
        sheets=(_sheet("one", 1, "01"), _sheet("two", 2, "02")),
    )

    assert plan.schema_version == 3
    assert len(plan.sheets) == 2
    assert plan.document_metadata == _metadata()


def test_revision_comparison_reports_sheet_layout_changes():
    before = _plan((_sheet("sheet-001", 1, "01"),))
    after = _plan((_sheet("sheet-001", 1, "01", center=(250.0, 0.0)),), revision="R1")

    diff = compare_drawing_plans(before, after)

    assert diff.has_changes
    assert any(change.field_name == "sheets" for change in diff.field_changes)


class _FakeText:
    def __init__(self, value: str):
        self.value = value
        self.placement = None

    def set_placement(self, point):
        self.placement = point


class _FakeLayout:
    def __init__(self, name: str):
        self.name = name
        self.lines = []
        self.texts = []
        self.viewports = []
        self.page = None

    def add_line(self, start, end, *, dxfattribs):
        self.lines.append((start, end, dxfattribs))

    def add_text(self, value, *, dxfattribs):
        item = _FakeText(value)
        self.texts.append((item, dxfattribs))
        return item

    def page_setup(self, *, size, margins):
        self.page = (size, margins)

    def add_viewport(self, **kwargs):
        self.viewports.append(kwargs)


class _FakeLayers:
    def __init__(self):
        self.values = {}

    def __contains__(self, name):
        return name in self.values

    def new(self, name, *, dxfattribs):
        self.values[name] = dxfattribs


class _FakeLayouts:
    def __init__(self):
        self.values = {}

    def __contains__(self, name):
        return name in self.values

    def new(self, name):
        layout = _FakeLayout(name)
        self.values[name] = layout
        return layout


class _FakeDocument:
    def __init__(self):
        self.layers = _FakeLayers()
        self.layouts = _FakeLayouts()


def test_oda_backend_creates_one_layout_viewport_and_title_block_per_sheet():
    document = _FakeDocument()
    sheets = (
        _sheet("sheet-001", 1, "01", center=(0.0, 0.0), height=1200.0),
        _sheet("sheet-002", 2, "02", center=(800.0, 0.0), height=600.0),
    )

    ODAFileConverterBackend._add_drawing_title_block(document, _metadata(), sheets)

    assert set(document.layouts.values) == {
        "GRIDFORGE_SHEET_001",
        "GRIDFORGE_SHEET_002",
    }
    first = document.layouts.values["GRIDFORGE_SHEET_001"]
    second = document.layouts.values["GRIDFORGE_SHEET_002"]
    assert first.page == ((841.0, 594.0), (0, 0, 0, 0))
    assert len(first.viewports) == len(second.viewports) == 1
    assert first.viewports[0]["view_center_point"] == (0.0, 0.0)
    assert first.viewports[0]["view_height"] == 1200.0
    assert second.viewports[0]["view_center_point"] == (800.0, 0.0)
    assert any(item.value == "Sheet 02" for item, _attrs in second.texts)
