"""Cladding expression on an elevation — the outermost visible layer's own module.

``ResolvedLayer`` carries ``material_ref`` and ``board_run`` (which way the boards of a board
finish run), but neither reaches an elevation on its own: without this module the facade is a
bare outline that cannot tell a standing-seam wall from a brick one. This module draws the
module lines a reader identifies the material by — the panel joint, the course band, the
board line — clipped to whatever of that element is actually visible.

What it draws and what it deliberately does not
-----------------------------------------------
A texture that competes with the opening linework is worse than none, so this is a *reading
device* and stays on ``A-WALL-FINI`` (the lightest grey in the table) at the coarsest module
that still identifies the material:

* **Metal panel** — the joint you actually see from across the street. On a face-fastened
  panel that is the sheet side-lap, :data:`_PANEL_LAP_M`; on a clipped or folded panel it is
  the seam itself, :data:`_SEAM_PITCH_M`. ``Material.exposed_fastener`` already states which,
  and it is the same flag ``takeoff.fasteners`` uses, so there is no second source of truth.
  A named ``finish`` outranks both flags, because coverage is a property of the profile and
  not of how it is fixed: the garage's corrugated covers 34-2/3" and not PBR's 36", and the
  north/south board & batten's line is the batten itself at :data:`_BATTEN_PITCH_M`, which
  on the flags alone would come out at seam pitch.
* **Masonry** — horizontal course bands at :data:`_MASONRY_BAND_M`, **not** the unit's own
  coursing. This house lays 2-2/3" modular in the sunken garden's veneer and laid 2" Roman
  at the garage wainscot until that wainscot was deleted (2026-09-03); at a quarter-inch
  scale either is twenty-five lines to the foot and prints as a solid grey block. The band
  is an indication that this surface is coursed masonry, and it is labelled as such rather
  than counted.
* **Board finishes** — one line per board, in the direction ``ResolvedLayer.board_run``
  derived from the furring behind it.
* **Lap siding** — its real exposure, off the finish.
* **Shingles** — broken courses at the maker's exposure, foreshortened by the slope.
* **Everything else** — nothing. Stucco, parge, concrete and a protection panel have no module
  to draw, and inventing one for them would say something about the wall that is not true.

A surface behind the facade takes the same lines with the lightest pen. How close two courses may
print is the sheet's scale's business, so the texture is made when that scale is known.

**The roof is skin too, and only sometimes.** A roof plane is textured when its ridge runs
*across* the view — ``ridge_direction == view.u_axis`` — because that is the case where the
slope is seen face-on and its seams, which run down-slope, project to vertical lines at
constant ``u``. Seen from the other pair of compass points the same roof is edge-on: its
whole surface projects to the rake line, and drawing seams across the gable triangle would
state a module running the wrong way over a face that is not there. Catlin's ridge runs
north-south, so its roof is textured on east and west and left bare on the gables — which is
correct, and is why the south elevation shows a clean gable while the east shows a seamed
slope. The garage's ridge runs the other way and takes the opposite pair.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from random import Random

from shapely.geometry import LineString, MultiLineString
from shapely.geometry.base import BaseGeometry

from typehaus.emit.draw.elevation_project import ElevationView, VisiblePiece
from typehaus.emit.draw.lineweights import FAINT
from typehaus.emit.draw.scene import Polyline, Pt, SceneBuilder
from typehaus.model.materials import Material
from typehaus.quantities import M_PER_IN
from typehaus.resolve import overlay
from typehaus.resolve.model import ResolvedModel
from typehaus.vocabulary.material_family import family_of

# Every spacing below is the fallback for a material that states no ``Material.module_width``.

#: Side-lap spacing of a face-fastened profiled panel — PBR/R-panel covers 36" net.
_PANEL_LAP_M = 0.9144  # 36"

#: Side-lap spacing of a 7/8" corrugated panel, which covers 34-2/3" net on a WALL and not
#: PBR's 36". (32" is the ROOF figure — one more corrugation of side lap — and it was drawn
#: here until 2026-09-14.) A side lap drawn at the wrong pitch is not a rounding: it is a
#: line where no joint is, on every elevation the garage appears in.
_CORRUGATED_LAP_M = 0.8805  # 34-2/3"

#: Batten spacing of a concealed-fastener board & batten panel: Metal Sales BBD75-1212
#: covers 12" net. (20" was authored against no named panel and survived the naming; no
#: batten panel on the market covers 20".) Not a side lap: on this panel the line you read
#: from the street is the batten itself.
_BATTEN_PITCH_M = 0.3048  # 12"

#: Seam spacing of a clipped or mechanically-seamed panel. 16" is the common architectural
#: pan width and the one the viewer's seam recipe draws.
_SEAM_PITCH_M = 0.4064  # 16"

#: Course-band pitch for masonry. Four Roman courses, three modular — a module a reader sees
#: as brick without the sheet turning grey. See the module docstring.
_MASONRY_BAND_M = 0.2032  # 8"

#: Board exposure for a lap or T&G board finish with no product dimension to read.
_BOARD_EXPOSURE_M = 0.2032  # 8"

#: What a named finish shows between butts. Double 4" is two 4" laps to a panel.
_LAP_EXPOSURE_M = {"vinyl-lap-d4": 0.1016}

#: A laminated shingle's course, where its maker's exposure is not stated, and the stretch of a
#: course drawn as one dash and one gap.
_SHINGLE_EXPOSURE_M = 0.1429  # 5 5/8"
_SHINGLE_DASH_M, _SHINGLE_GAP_M = (0.5, 2.6), (0.15, 0.7)

#: Paper inches between two courses: nearer than the first they are drawn every other one,
#: nearer than the second with the lightest pen.
_CLOSEST_IN, _CLOSE_IN = 0.055, 0.12

#: Weight, mm: under every outline, and no finer than the set prints a hatch.
_TEXTURE_WEIGHT = 0.18

#: A texture run shorter than this is a stub between two openings and reads as a smudge.
_MIN_RUN_M = 0.0762  # 3"


@dataclass(frozen=True)
class Module:
    """The lines a cladding is told by: which way they run and how far apart they are."""

    direction: str
    pitch: float
    broken: bool = False   #: laid in short pieces, so a course is a run of dashes


def emit_cladding_texture(b: SceneBuilder, model: ResolvedModel,
                          surfaces: Sequence[tuple[VisiblePiece, bool]], view: ElevationView,
                          scale: float) -> None:
    """Draw each surface's outermost material as a light texture at ``scale``.

    ``surfaces`` pairs a piece, clipped to what stands above the ground, with whether it stands
    behind the facade: there the lines are fainter still. A roof is drawn only when ``view``
    sees its slope face-on.
    """
    board_runs = _board_run_index(model)
    catalog = {material.tag: material for material in model.plan.library.materials}
    slopes = _face_on_roofs(model, view)
    for piece, beyond in surfaces:
        candidate = piece.candidate
        material = catalog.get(candidate.material_ref or "")
        if candidate.family == "roof":
            climb = slopes.get(candidate.uid.split("-", 1)[0])
            if climb is None:
                continue
            module = _roof_module(material, candidate.material_ref, climb)
        elif candidate.family == "body":
            module = _wall_module(material, candidate.material_ref, board_runs.get(candidate.uid))
        else:
            continue
        if module is None:
            continue
        pitch = module.pitch
        while module.direction == "horizontal" and pitch * scale / 12.0 / M_PER_IN < _CLOSEST_IN:
            pitch *= 2.0   # nearer than this the courses print as a grey
        light = beyond or module.broken or pitch * scale / 12.0 / M_PER_IN < _CLOSE_IN
        for line in _module_lines(piece.geometry, replace(module, pitch=pitch)):
            b.add(Polyline(points=line, layer="A-ROOF-PATT" if module.broken else "A-WALL-FINI",
                           lineweight=FAINT if light else _TEXTURE_WEIGHT,
                           uid=candidate.uid, tag=candidate.tag))


def _face_on_roofs(model: ResolvedModel, view: ElevationView) -> dict[str, float]:
    """Each roof whose slope this view sees as a surface, and how much of a length up that slope
    shows as height.

    A gable's ridge and the view's in-plane axis are the whole test. Ridge along ``y`` and a
    view whose ``u`` is ``y`` (east/west): the slope falls in ``x``, which is the view's depth
    axis, so the surface projects to its full rise and is seen face-on. The same roof from
    north or south projects to the rake line and has no surface to texture.
    """
    out = {}
    for roof in model.roofs:
        if roof.ridge_direction == view.u_axis:
            rise = max((math.hypot(*plane.equation[:2]) for plane in roof.planes), default=0.0)
            out[roof.uid] = rise / math.hypot(1.0, rise)
    return out


def _roof_module(material: Material | None, ref: str | None, climb: float) -> Module | None:
    """Seams run down the slope, so upright on the paper; shingle courses lie across it."""
    if material is not None and material.shingle is not None:
        exposure = material.shingle.exposure
        laid = exposure.meters if exposure is not None else _SHINGLE_EXPOSURE_M
        return Module("horizontal", laid * climb, broken=True) if climb > 0.05 else None
    found = _wall_module(material, ref, None)
    return None if found is None else replace(found, direction="vertical")


def _wall_module(material: Material | None, ref: str | None,
                 board_run: str | None) -> Module | None:
    found = _recipe_for(material, ref, board_run)
    stated = material.module_width if material is not None else None
    if stated is None:
        return None if found is None else Module(*found)
    if found is None:   # a product no recipe knows: lap boards lie flat, panels stand
        found = ("horizontal" if family_of(ref) == "siding" else "vertical", 0.0)
    return Module(found[0], stated.meters)


def _recipe_for(material: Material | None, material_ref: str | None,
                board_run: str | None) -> tuple[str, float] | None:
    """(direction, pitch) for a material's module lines, or ``None`` for an untextured one.

    The catalog record is asked before ``family_of``, because two authored fields say
    what a substring can only guess. ``exposed_fastener`` is what separates a face-fastened
    profiled panel from a clipped or folded one — it is the flag ``takeoff.fasteners`` bills
    from — and ``skin_family`` is a declaration that this material is one of the ribbed metal
    skins a building wears from grade to ridge. ``family_of`` misses both here: this house's
    cladding is tagged ``pbr-panel-24``, which contains none of the needles, so the whole
    facade came out blank while the garage's ``standing-seam-nailstrip-26`` was textured.
    """
    if material is not None:
        # The *finish* is asked before either flag. Board & batten is concealed-fastened
        # (``exposed_fastener`` False) and declares ``skin_family="standing-seam"`` for the
        # roof edge's sake, so on the flags alone it falls to ``_SEAM_PITCH_M`` and draws a
        # 16" seam rhythm on a panel whose battens stand at 12". Same failure the corrugated
        # branch below fixes for the garage, one gate earlier.
        if (lap := _LAP_EXPOSURE_M.get(material.finish or "")) is not None:
            return ("horizontal", lap)
        if getattr(material, "finish", None) == "board-and-batten":
            return ("vertical", _BATTEN_PITCH_M)
        if getattr(material, "exposed_fastener", False):
            # The *finish* is asked before the flag, because ``exposed_fastener`` says only
            # "screwed through its face" and every face-fastened profile covers a different
            # width. Falling straight to ``_PANEL_LAP_M`` is PBR's 36" for all of them, which
            # draws the garage's 34-2/3" corrugated side laps in the wrong place.
            if getattr(material, "finish", None) == "corrugated":
                return ("vertical", _CORRUGATED_LAP_M)
            return ("vertical", _PANEL_LAP_M)
        if getattr(material, "skin_family", None) is not None:
            return ("vertical", _SEAM_PITCH_M)
    family = family_of(material_ref)
    if family == "metal":
        return ("vertical", _SEAM_PITCH_M)
    if family == "masonry":
        return ("horizontal", _MASONRY_BAND_M)
    if family == "siding" and board_run is not None:
        # Boards land perpendicular to their furring; ``board_run`` already states which way
        # the boards themselves run, and a board line runs *along* the board.
        return (board_run, _BOARD_EXPOSURE_M)
    return None


def _board_run_index(model: ResolvedModel) -> dict[str, str | None]:
    """wall uid -> the ``board_run`` of its outermost body layer, where the layer states one."""
    out: dict[str, str | None] = {}
    for wall in model.walls:
        body = wall.body_layers()
        out[wall.uid] = body[-1].board_run if body else None
    return out


def _module_lines(geometry: BaseGeometry, module: Module) -> list[tuple[Pt, ...]]:
    """Evenly pitched lines across ``geometry``'s bounds, clipped to it, in drawing inches.

    Phased off zero rather than off the element's own edge: two collinear wall segments are an
    authoring convention, not a break in the cladding, and a texture that restarts at each
    segment draws a false joint at every partition inside the house.
    """
    u0, z0, u1, z1 = geometry.bounds
    upright, pitch = module.direction == "vertical", module.pitch
    low, high = (u0, u1) if upright else (z0, z1)
    cuts = []
    course = math.floor(low / pitch) + 1
    while course * pitch < high:
        at = course * pitch
        if upright:
            cuts.append(LineString([(at, z0 - pitch), (at, z1 + pitch)]))
        elif module.broken:
            cuts += [LineString([(a, at), (b, at)]) for a, b in _pieces(course, u0, u1)]
        else:
            cuts.append(LineString([(u0 - pitch, at), (u1 + pitch, at)]))
        course += 1
    if not cuts:
        return []
    clipped = overlay.intersection(MultiLineString(cuts), geometry)
    return [tuple((u / M_PER_IN, z / M_PER_IN) for u, z in part.coords)
            for part in getattr(clipped, "geoms", (clipped,))
            if part.geom_type == "LineString" and part.length >= _MIN_RUN_M]


def _pieces(course: int, low: float, high: float) -> list[tuple[float, float]]:
    """The stretches of one shingle course that print: the same every run, no two rows alike."""
    roll = Random(course)
    at = low - roll.uniform(0.0, _SHINGLE_DASH_M[1])
    out = []
    while at < high:
        end = at + roll.uniform(*_SHINGLE_DASH_M)
        out.append((max(at, low), end))
        at = end + roll.uniform(*_SHINGLE_GAP_M)
    return [(a, b) for a, b in out if b > a]
