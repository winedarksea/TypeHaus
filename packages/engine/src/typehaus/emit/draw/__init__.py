"""2D drawing IR + primitives + assembly card + Nordic palette.

Two IRs live here: the SVG card IR (``ir.py``, M1) that powers the assembly section card,
and the M2 drawing scenegraph (``scene.py``) that feeds the DXF/PDF/raster writers. They are
kept distinct on purpose — the card is a fixed-layout inspector graphic; the scene is a
model-space CAD drawing.

The names below load on first use, like ``cli``'s: Python runs this file before any module in
the package, and importing one drawing helper must not import every sheet.
"""

from __future__ import annotations

import importlib
from typing import Any

_HOMES = {
    "card": ("render_card", "render_card_svg"),
    "ir": ("Drawing", "Line", "Rect", "Text"),
    "scene": ("Scene", "SceneBuilder"),
    "floorplan": ("build_floorplan",),
    "elevation": ("build_elevation",),
    "roofplan": ("build_roof_plan",),
    "siteplan": ("build_site_plan",),
    "foundationplan": ("build_foundation_plan",),
    "framingplan": ("build_framing_plan",),
    "plumbingplan": ("build_plumbing_plan",),
    "hvacplan": ("build_hvac_plan",),
    "electricalplan": ("build_electrical_plan",),
    "section": ("build_annotated_section", "build_center_section", "build_section"),
    "dxf_writer": ("write_dxf",),
    "pdf_writer": ("Underlay", "write_pdf", "write_raster"),
    "render": ("render_plan", "render_views", "resolve_underlays"),
    "sheets": ("build_sheet_index", "write_permit_set", "write_plan_dxfs"),
}
_HOME = {name: module for module, names in _HOMES.items() for name in names}


def __getattr__(name: str) -> Any:
    if name not in _HOME:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(importlib.import_module(f"{__name__}.{_HOME[name]}"), name)


def __dir__() -> list[str]:
    return sorted([*globals(), *_HOME])
