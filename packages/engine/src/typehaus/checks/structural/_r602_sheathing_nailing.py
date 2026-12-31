"""How a braced panel's sheathing is nailed, where the house authors no schedule of its own.

IRC 2018 Table R602.10.4: exterior WSP and CS-WSP sheathing fastens per Table R602.3(3), 6 in.
at the edges and 12 in. in the field. Both tables read on UpCodes (Minnesota Residential Code
2020 = IRC 2018), 2026-12-23. A foam-backed panel is outside them: ICC-ES ESR-3373 (reissued
June 2025, revised 2026-11-10), Table 1, for Huber ZIP System R-Sheathing, read the same day.

Table 1 is WSP on Douglas fir-larch and gives nothing for another wood. Table 2, the engineered
one, does: note 3 multiplies the shear by 1 - (0.50 - SG), never over 1 (read 2026-12-24). This
engine's own reading carries that factor to the panel's length: 0.92 on SPF at SG 0.42.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from typehaus.quantities import M_PER_IN
from typehaus.resolve.sheet_layout_backing import through_foam
from typehaus.resolve.sheet_stock import wall_layer
from typehaus.wind import wind_basis

TABLE = "IRC Table R602.3(3)"
REPORT = "ICC-ES ESR-3373, Table 1"

_6D, _8D = '6d common, 2" x 0.113"', '8d common, 2 1/2" x 0.131"'
#: thinnest panel, span rating, widest stud spacing, nail, penetration, and the fastest ultimate
#: wind in Exposure B, C and D; 6 in. edges and 12 in. field in every row.
_ROWS = (
    (0.375, "24/0", 16.0, _6D, 1.5, {"B": 140, "C": 115, "D": 110}),
    (0.4375, "24/16", 16.0, _8D, 1.75, {"B": 170, "C": 140, "D": 135}),
    (0.4375, "24/16", 24.0, _8D, 1.75, {"B": 140, "C": 115, "D": 110}),
)
#: Foam thickness: least nail length and edge spacing. 0.131 in. nails, 12 in. field, studs at
#: 24 in. or less, 1 1/2 in. into the framing.
_FOAM_ROWS = {0.5: ('2 1/2"', 4.0), 1.0: ('3"', 4.0), 1.5: ('3 1/2"', 3.0), 2.0: ('4"', 3.0)}
_FOAM_PENETRATION_IN = 1.5
#: The report's foam layers, by library material.
_REPORT_FOAM = frozenset({"zip-r3-foam", "zip-r6-foam"})
_FIR = ("douglas", "dfl", "df-l")
_FACE_TOL_IN = 0.02
_SPACING_IN = 16.0        #: what the framing solver lays an unspaced wall at


@dataclass(frozen=True)
class PanelNailing:
    """One wall's braced-panel sheathing and its nails. ``gap``: why no nail is given."""

    material_ref: str
    thickness_in: float
    foam_in: float = 0.0
    span_rating: str = ""
    part: str = ""            #: an authored nail, by catalog model
    nail: str = ""            #: a table's nail, in words
    penetration_in: float | None = None
    edge_in: float = 0.0
    field_in: float = 0.0
    source: str = ""
    gap: str = ""
    #: The report's row is for Douglas fir-larch framing: the wood these studs are instead, and
    #: how much of a panel's length counts on it (``_specific_gravity_factor``).
    other_framing: str = ""
    framing_factor: float = 1.0


def panel_nailing(model, wall, method: str) -> PanelNailing | None:
    """The nails of ``wall``'s bracing panels; ``None`` for a wall with no sheathing."""
    sheet = next((ly for ly in wall.layers if ly.function == "sheathing"), None)
    frame = next((ly for ly in wall.layers
                  if ly.function == "structure" and not ly.is_cavity), None)
    if sheet is None or frame is None:
        return None
    foam = through_foam(wall, sheet, frame) / M_PER_IN
    facts = {"material_ref": sheet.material_ref, "thickness_in": sheet.thickness_m / M_PER_IN,
             "foam_in": foam}
    layer, studs = (wall_layer(model.plan, wall, ly.name) for ly in (sheet, frame))
    spec = getattr(layer, "nailing", None)
    framing = getattr(studs, "framing", None)
    if framing is None:
        return PanelNailing(**facts, gap="the framing behind it is not given")
    spacing = framing.spacing.inches if framing.spacing else _SPACING_IN
    if spec is not None:
        own = PanelNailing(**facts, part=spec.part, edge_in=spec.edge_oc_in,
                           field_in=spec.field_oc_in, source=spec.code_row or spec.source)
        return _as_cited(model, own, facts, spacing)
    if foam > _FACE_TOL_IN:
        return _foam_backed(model, wall, method, facts, frame.material_ref, spacing)
    return _span_rated(model, facts, spacing)


def _as_cited(model, own: PanelNailing, facts: dict, spacing: float) -> PanelNailing:
    """The house's schedule, held to the row it cites when that is this table's."""
    if TABLE.split()[-1] not in own.source:
        return own
    row = _span_rated(model, facts, spacing)
    if row.gap:
        return row
    if own.edge_in > row.edge_in + 1e-6 or own.field_in > row.field_in + 1e-6:
        return replace(row, nail="", source="", gap=f"the spacing given is wider than {TABLE}'s")
    return replace(own, span_rating=row.span_rating, penetration_in=row.penetration_in)


def _span_rated_panel(material) -> bool:
    """A panel Table R602.3(3) lists by span rating; a finished-face siding panel is not one."""
    return bool(getattr(material, "structural_panel", False)
                and not getattr(material, "siding_panel", False))


def _span_rated(model, facts: dict, spacing: float) -> PanelNailing:
    basis = wind_basis(model.plan.project.site)
    if not _span_rated_panel(model.plan.library.material(facts["material_ref"])):
        return PanelNailing(**facts, gap="no nailing table read covers this panel")
    if basis is None:
        return PanelNailing(**facts, gap="the site has no design wind speed and exposure")
    fits = [row for row in _ROWS if facts["thickness_in"] >= row[0] - _FACE_TOL_IN
            and spacing <= row[2] + 1e-6 and basis.speed_mph <= row[5].get(basis.exposure, 0)]
    if not fits:
        return PanelNailing(**facts, gap=(
            f'{TABLE} has no row for it on studs at {spacing:g}" in a '
            f"{basis.speed_mph:.0f} mph, Exposure {basis.exposure} wind"))
    _thin, rating, _studs, nail, bite, _wind = max(fits, key=lambda row: row[0])
    return PanelNailing(**facts, span_rating=rating, nail=nail, penetration_in=bite,
                        edge_in=6.0, field_in=12.0, source=TABLE)


def _foam_backed(model, wall, method: str, facts: dict, stud_ref: str,
                 spacing: float) -> PanelNailing:
    row = next((row for foam, row in _FOAM_ROWS.items()
                if abs(foam - facts["foam_in"]) <= _FACE_TOL_IN), None)
    listed = any(ly.material_ref in _REPORT_FOAM for ly in wall.layers)
    if row is None or not listed or spacing > 24.0 + 1e-6:
        return PanelNailing(**facts, gap="no maker's report read covers this foam-backed panel")
    if method != "WSP":
        return PanelNailing(**facts, gap=f"{REPORT} is for method WSP, not {method}")
    stud = model.plan.library.material(stud_ref)
    name = stud.name if stud is not None else stud_ref
    fir = any(word in f"{stud_ref} {name}".lower() for word in _FIR)
    gravity = 0.50 if fir else getattr(stud, "specific_gravity", None)
    if gravity is None:
        return PanelNailing(**facts, gap=f"the specific gravity of {name} is not given")
    return PanelNailing(**facts, nail=f'Common, {row[0]} x 0.131" or longer',
                        penetration_in=_FOAM_PENETRATION_IN, edge_in=row[1], field_in=12.0,
                        source=REPORT, other_framing="" if fir else name,
                        framing_factor=_specific_gravity_factor(gravity))


def _specific_gravity_factor(gravity: float) -> float:
    """ESR-3373 Table 2 note 3."""
    return min(1.0, round(1.0 - (0.50 - gravity), 4))
