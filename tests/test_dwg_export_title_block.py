from __future__ import annotations

from plugins.dwg_export.drawing_plan import DrawingDocumentMetadata
from plugins.dwg_export.backends.oda_file_converter import ODAFileConverterBackend


class _LayerTable:
    def __init__(self) -> None:
        self.names: set[str] = set()

    def __contains__(self, name: str) -> bool:
        return name in self.names

    def new(self, name: str, **_kwargs):
        self.names.add(name)
        return name


class _Text:
    def __init__(self, value: str) -> None:
        self.value = value
        self.placement = None

    def set_placement(self, point):
        self.placement = point
        return self


class _Layout:
    def __init__(self, name: str) -> None:
        self.name = name
        self.lines = []
        self.texts = []
        self.page_setup_args = None

    def add_line(self, start, end, **kwargs):
        self.lines.append((start, end, kwargs))

    def add_text(self, value, **kwargs):
        entity = _Text(value)
        self.texts.append((entity, kwargs))
        return entity

    def page_setup(self, **kwargs):
        self.page_setup_args = kwargs


class _Layouts:
    def __init__(self) -> None:
        self.items: dict[str, _Layout] = {}

    def __contains__(self, name: str) -> bool:
        return name in self.items

    def new(self, name: str):
        layout = _Layout(name)
        self.items[name] = layout
        return layout


class _Document:
    def __init__(self) -> None:
        self.layers = _LayerTable()
        self.layouts = _Layouts()


def _metadata(sheet_size: str = "A3") -> DrawingDocumentMetadata:
    return DrawingDocumentMetadata(
        project_name="Nimbol Plant",
        project_id="project-01",
        drawing_number="GF-EL-SLD-001",
        title="Plant Single Line Diagram",
        revision="B",
        status="For Review",
        sheet_size=sheet_size,
        scale="NTS",
    )


def test_title_block_is_rendered_in_separate_paper_space_layout():
    document = _Document()

    ODAFileConverterBackend._add_drawing_title_block(document, _metadata())

    assert "GF-TITLE-BLOCK" in document.layers
    layout = document.layouts.items["GRIDFORGE_SHEET"]
    assert len(layout.lines) >= 5
    labels_and_values = {entity.value for entity, _attrs in layout.texts}
    assert {
        "Nimbol Plant",
        "Plant Single Line Diagram",
        "GF-EL-SLD-001",
        "B",
        "Electrical",
        "For Review",
        "A3 / NTS",
        "project-01",
    } <= labels_and_values
    assert layout.page_setup_args["size"] == (420.0, 297.0)


def test_a4_title_block_uses_a4_paper_dimensions():
    document = _Document()

    ODAFileConverterBackend._add_drawing_title_block(document, _metadata("A4"))

    layout = document.layouts.items["GRIDFORGE_SHEET"]
    assert layout.page_setup_args["size"] == (297.0, 210.0)


def test_title_block_is_omitted_for_legacy_plan_without_metadata():
    document = _Document()

    ODAFileConverterBackend._add_drawing_title_block(document, None)

    assert not document.layouts.items
    assert not document.layers.names
