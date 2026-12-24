"""Every layer a sheet emits must be styled by both writers.

An unstyled layer does not fail loudly — it silently falls back to the writer's default
pen, so a drawing exports with the wrong lineweight and colour and nobody notices until
someone reads the sheet. That is exactly how ``A-STAIR``, ``A-FURN``, ``M-EQPT`` and
``E-POWR`` came to draw as generic strokes, and how ``"alarm"`` came to draw as a window
glass bar. This test walks the real permit set and holds both tables to what it finds, so
adding a layer without styling it fails here instead of on paper.
"""

from __future__ import annotations

import pytest

from typehaus.emit.draw.dxf_writer import _LAYER_STYLE as DXF_LAYER_STYLE
from typehaus.emit.draw.pdf_writer import _LAYER_STYLE as PDF_LAYER_STYLE
from typehaus.emit.draw.sheet_writer import resolve_paper, set_paper
from typehaus.emit.draw.sheets import build_sheet_index


def _layers_emitted_by_the_permit_set(model) -> set[str]:
    """Layer names on every node of every IR-backed sheet in the emitted set."""
    layers: set[str] = set()
    paper = resolve_paper("arch-d")
    for spec in build_sheet_index(model, paper=paper):
        if spec.scene is None:  # cover/schedule pages compose matplotlib tables directly
            continue
        with set_paper(paper):   # a sheet's scale is chosen for the paper it is laid out on
            nodes = spec.scene(model).nodes
        layers |= {layer for node in nodes if (layer := getattr(node, "layer", None))}
    return layers


@pytest.fixture(scope="module")
def catlin_sheet_layers(catlin_model) -> set[str]:
    return _layers_emitted_by_the_permit_set(catlin_model)


def test_pdf_writer_styles_every_emitted_layer(catlin_sheet_layers):
    unstyled = sorted(catlin_sheet_layers - set(PDF_LAYER_STYLE))
    assert not unstyled, f"layers emitted but unstyled in pdf_writer: {unstyled}"


def test_dxf_writer_styles_every_emitted_layer(catlin_sheet_layers):
    unstyled = sorted(catlin_sheet_layers - set(DXF_LAYER_STYLE))
    assert not unstyled, f"layers emitted but unstyled in dxf_writer: {unstyled}"


def test_the_two_writer_tables_cover_the_same_layers():
    """A layer styled for print but not for CAD exports wrong, and vice versa."""
    assert sorted(set(PDF_LAYER_STYLE) - set(DXF_LAYER_STYLE)) == []
    assert sorted(set(DXF_LAYER_STYLE) - set(PDF_LAYER_STYLE)) == []


def test_the_c101_zoning_layers_are_styled_before_a_house_authors_them():
    """C-101's easement / erosion / table / benchmark layers draw only when the site data
    exists, so the census above cannot see them until a house authors one. They are still
    layers both writers must know, and a house authoring a silt fence must not be the
    moment anyone finds out."""
    for layer in ("C-PROP-EASE", "C-EROS", "C-ANNO-TABL", "C-ANNO-BMRK"):
        assert layer in PDF_LAYER_STYLE, layer
        assert layer in DXF_LAYER_STYLE, layer

pytestmark = pytest.mark.slow
