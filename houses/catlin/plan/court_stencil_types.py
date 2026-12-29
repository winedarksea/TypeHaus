"""The court face's painted stencils (notes/court_face_lp_panel.md, section 2b).

NOT editable (a type is never written back by a UI drag). The instances are `court_stencil.py`.
Paint, not products: the 1/8" depth is only what the viewer needs to draw it.
"""
from typehaus import ModelRepresentation
from typehaus.model import FurnitureType, Mount, MountKind, PlacementStrategy, inch


def _stencil(tag, name, symbol, width, height):
    return FurnitureType(
        tag=tag, name=name, footprint=(width, inch(0.125)), height=height,
        placement=PlacementStrategy.WALL_ATTACHED, plan_symbol=symbol,
        model_representation=ModelRepresentation(
            symbol=symbol, material_refs={"painted-finish": "court-stencil-paint"}),
        mount=Mount(kind=MountKind.WALL), bid_trade="paint",
        source="Owner, 2026-12-28: columns + folk crest, work/court-paint-study.html")


COURT_STENCIL_TYPES = (
    _stencil("FT-STENCIL-COLUMN", 'Painted stencil, fluted column, 10" x 85 1/4"',
             "stencil-fluted-column", inch(10), inch(85.25)),
    # The study draws the crest 168 x 43 units at 4.08845 units per inch.
    _stencil("FT-STENCIL-CREST", 'Painted stencil, folk crest, 41 1/8" x 10 1/2"',
             "stencil-folk-crest", inch(41.125), inch(10.5)),
)
