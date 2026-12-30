"""Primitives every placeable glyph is composed from — geometry helpers and the colour roles.

Pure functions over floats. The local frame is the one contract each builder honours:

* origin at the footprint centre,
* ``+x`` along the object's width, ``+y`` along its depth *toward the object's back*,
* ``z = 0`` at the object's base.

Rotation and translation stay with the consumer (Canvas2D, the draw writers, Panel3D and the
glTF emitter each already own that math), so a symbol is authored once, at the origin.

Circles are polygonised here rather than downstream, so every consumer only ever handles
polylines — the drawing IR (``emit/draw/scene.py``) needs no new node type for an ovoid
toilet bowl or a round dining table.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import NotRequired

try:  # TypedDict moved out of typing_extensions in 3.8, but total=False support varies.
    from typing import TypedDict
except ImportError:  # pragma: no cover - 3.7 and older are unsupported anyway
    TypedDict = dict  # type: ignore[assignment,misc]

Point = tuple[float, float]


class Stroke(TypedDict):
    """One drawn polyline of a plan symbol, in the local frame (metres)."""

    points: tuple[Point, ...]
    closed: bool
    fill: str | None  # a PART_COLORS role, or None for an unfilled line
    weight: float
    # A door drawn inside a fixture's glyph, inked as a room door: leaf, fixed glass or swing.
    role: NotRequired[str]


class PartMesh(TypedDict):
    """Indexed triangles and per-vertex normals, in the symbol's local plan frame.

    Vertices are shared along smooth surfaces and split at sharp edges.
    """

    positions: tuple[tuple[float, float, float], ...]
    triangles: tuple[tuple[int, int, int], ...]
    normals: tuple[tuple[float, float, float], ...]


class Part(TypedDict):
    """One massing solid of a 3D symbol, in the local frame (metres).

    ``points`` is the plan ring an extrusion sweeps; ``()`` means "the box ``center``/``size``
    describe", which is what nearly every part is. ``center``/``size`` are filled in for a
    ringed part too — they are its bounding box — so a consumer that has not learned about
    rings yet degrades to the box rather than drawing nothing. ``cylinder-depth`` is the
    oriented primitive: its axis runs along local plan depth and its cross-section is round.
    ``mesh`` carries continuous curved surfaces with authored normals; its ``center`` and
    ``size`` still describe the actual bounding box, and its plan ``points`` are empty.
    """

    center: tuple[float, float, float]
    size: tuple[float, float, float]
    color: str  # a PART_COLORS role
    points: tuple[Point, ...]
    shape: str  # box, prism, or a supported oriented primitive
    mesh: NotRequired[PartMesh]
    material_ref: NotRequired[str]
    # "counter": a host's own counter, dropped where a countertop slab draws over it.
    role: NotRequired[str]


def is_counter_part(part: Part) -> bool:
    """The symbol's counter or deck: a slab hosted on it draws it instead."""
    return part.get("role") == "counter" or part["color"] == "counter"


# Linear RGBA, matching the convention ``emit/gltf/emitter._PALETTE`` already uses: the same
# numbers feed a glTF baseColorFactor and (via ``part_hex``) a three.js material, so viewer
# and export cannot disagree about what a cushion looks like.
PART_COLORS: dict[str, tuple[float, float, float, float]] = {
    "hydrant-orange": (0.88, 0.24, 0.055, 1.0),
    "electrical-orange": (214 / 255, 158 / 255, 46 / 255, 1.0),
    "electrical-plate": (0.94, 0.71, 0.25, 1.0),
    "electrical-recess": (0.22, 0.12, 0.03, 1.0),
    # Wiring-device faces (switches, receptacles): ``device-face`` is the product colour a
    # type may override via ``material_refs``; slots are dark, accents (TEST/RESET, lenses,
    # LEDs) a mid grey.
    "device-face": (0.86, 0.86, 0.84, 1.0),
    "device-slot": (0.03, 0.03, 0.03, 1.0),
    "device-accent": (0.42, 0.43, 0.44, 1.0),
    "weatherproof-cover": (0.42, 0.43, 0.44, 1.0),
    "solid-surface": (244 / 255, 244 / 255, 242 / 255, 1.0),
    "clear-glass": (0.78, 0.89, 0.92, 0.24),
    "chrome": (0.78, 0.80, 0.82, 1.0),
    "seal": (0.85, 0.88, 0.89, 0.65),
    "nordvalla-gray": (0.42, 0.43, 0.44, 1.0),
    "nordvalla-gray-seam": (0.34, 0.35, 0.36, 1.0),
    "strandmon-leg": (0.025, 0.020, 0.018, 1.0),
    "upholstery": (0.55, 0.56, 0.58, 1.0),
    "cushion": (0.68, 0.69, 0.70, 1.0),
    # Off-white linen drapery; a type may name its own cloth through ``material_refs``.
    "fabric": (0.88, 0.85, 0.78, 1.0),
    "wood": (0.70, 0.52, 0.33, 1.0),
    "wood-dark": (0.45, 0.32, 0.20, 1.0),
    "potting-soil": (0.10, 0.08, 0.055, 1.0),
    "faucet": (0.72, 0.75, 0.78, 1.0),
    "metal": (0.62, 0.64, 0.66, 1.0),
    "disposal-gray": (0.25, 0.27, 0.26, 1.0),
    "disposal-reset": (0.65, 0.015, 0.025, 1.0),
    # VEVOR PA200: its painted frame and stop button, and the stop switch's case.
    "hoist-red": (0.78, 0.07, 0.14, 1.0),
    "hoist-yellow": (0.94, 0.68, 0.07, 1.0),
    "brushed-nickel": (0.66, 0.65, 0.62, 1.0),
    "fireplace-ember": (0.30, 0.075, 0.018, 1.0),
    "fireplace-log": (0.075, 0.045, 0.028, 1.0),
    "metal-black": (0.025, 0.025, 0.025, 1.0),
    "painted-finish": (107 / 255, 112 / 255, 118 / 255, 1.0),
    "glass": (0.72, 0.82, 0.86, 0.55),
    "mirror": (0.78, 0.84, 0.87, 1.0),
    # Woven-cotton tapestry face: the flat fallback (GLB, schematic); the viewer paints it.
    "tapestry": (0.36, 0.38, 0.27, 1.0),
    "mattress": (0.93, 0.92, 0.89, 1.0),
    "pillow": (0.85, 0.86, 0.88, 1.0),
    "screen": (0.14, 0.15, 0.17, 1.0),
    "appliance-white": (0.94, 0.94, 0.93, 1.0),
    "plastic-white": (0.91, 0.92, 0.90, 1.0),
    # Grey PVC enclosures and driver housings; powder-coated black junction-box drivers.
    "plastic-gray": (0.55, 0.57, 0.58, 1.0),
    # RAL 7035 light-grey polycarbonate (IMO, Hammond NEMA 4X); the IMO badge blue.
    "enclosure-gray": (0.80, 0.81, 0.79, 1.0),
    "epoxy-green": (0.16, 0.42, 0.27, 1.0),
    "imo-blue": (0.06, 0.09, 0.32, 1.0),
    # MidNite MNSPD's blue MOV housing, seen through its clear dome.
    "midnite-blue": (0.04, 0.18, 0.62, 1.0),
    "driver-black": (0.06, 0.06, 0.065, 1.0),
    "unifi-status-blue": (0.025, 0.35, 1.0, 1.0),
    "high-gloss-white": (0.96, 0.96, 0.95, 1.0),
    "havback-beige": (0.79, 0.75, 0.67, 1.0),
    "solid-surface-white": (244 / 255, 245 / 255, 244 / 255, 1.0),
    "appliance-steel": (0.76, 0.78, 0.80, 1.0),
    "eg4-charcoal": (0.12, 0.13, 0.14, 1.0),
    "eg4-status-green": (0.02, 0.80, 0.005, 1.0),
    "laundry-black-steel": (0.12, 0.13, 0.14, 1.0),
    "proterra-jacket": (0.47, 0.48, 0.46, 1.0),
    # Goodman furnace and coil: painted cabinet, and the dark reveal between its doors.
    "furnace-cabinet": (0.80, 0.79, 0.74, 1.0),
    "furnace-seam": (0.16, 0.16, 0.17, 1.0),
    "proterra-badge": (0.65, 0.015, 0.025, 1.0),
    # Recessed joins in painted furniture. The shade is light enough to read as a real
    # contact shadow at a narrow seam, without turning white drawer gaps into dark graphic
    # lines when a model is viewed at room scale.
    "casework-shadow": (0.78, 0.79, 0.80, 1.0),
    "porcelain": (0.97, 0.97, 0.96, 1.0),
    "counter": (0.52, 0.50, 0.48, 1.0),
    # Painted casework. Fitted kitchen millwork is finished, not stained: a warm off-white
    # against the grey counter and the stainless goods. The ``-dark`` shade is the same paint
    # in shadow — door faces and toe kicks — so a run reads as one colour with relief, the way
    # ``wood``/``wood-dark`` do for the stained casegoods.
    "cabinet-cream": (0.93, 0.90, 0.82, 1.0),
    "cabinet-cream-dark": (0.84, 0.80, 0.71, 1.0),
    # Sauna joinery. A sauna bench is not the stained casegood ``wood``: the species is
    # picked for low conductivity — basswood, aspen, Canadian poplar — and left unfinished,
    # which is what makes it touchable at löyly temperatures and what makes it pale. Matches
    # the ``sauna-shiplap`` liner material so the benches read as the same stock as the walls.
    "sauna-wood": (0.90, 0.82, 0.68, 1.0),
    "sauna-wood-dark": (0.78, 0.69, 0.54, 1.0),
    # The heater's stone bed. Grey basalt/olivine, the one part of a sauna that is not wood.
    "stone": (0.42, 0.41, 0.40, 1.0),
    # Luminaires. ``lamp`` is the emitting face — the brightest role in the palette, warm
    # rather than white so a 3000K fixture reads as a fixture and not as a skylight; it is
    # deliberately lighter than ``porcelain`` so the two never confuse each other in a bath.
    # ``luminaire-housing`` is a dark neutral for can bodies and fan motors;
    # white recessed trims use ``appliance-white`` independently of the housing.
    "lamp": (0.98, 0.95, 0.86, 1.0),
    "luminaire-housing": (0.22, 0.22, 0.23, 1.0),
    # Brushed gold/brass: a decorative fixture body, where ``metal`` would read as steel.
    "brass": (0.78, 0.60, 0.30, 1.0),
    # The lamp face, binned by correlated colour temperature. Each is the Planckian locus
    # colour for that nominal CCT, pulled 45% of the way to white and then scaled to the
    # same 0.98 peak the plain ``lamp`` role uses: a raw 2700K blackbody is orange, and an
    # orange puck on a ceiling reads as a defect rather than as a warm bulb. What survives
    # the pull is the blue channel, which is the whole point — the bins are told apart by
    # how cold they look, and they stay equally bright so the difference never reads as one
    # fixture being switched off. The pull stops at 45% rather than going further because a
    # 4" can is a few pixels of ceiling in the viewer: any subtler and the two grids of a
    # dual-CCT room are the same colour, which is the case these bins exist for.
    # Bins are the ANSI C78.377 nominals every lamp is sold in; ``lamp_role`` snaps to the
    # nearest one, so a 3400K product lands on 3500K rather than inventing a shade nobody
    # specified.
    "lamp-2700": (0.98, 0.82, 0.67, 1.0),
    "lamp-3000": (0.98, 0.85, 0.73, 1.0),
    "lamp-3500": (0.98, 0.88, 0.79, 1.0),
    "lamp-4000": (0.98, 0.90, 0.83, 1.0),
    "lamp-5000": (0.98, 0.94, 0.91, 1.0),
    # Houseplants. ``foliage`` is deliberately desaturated: a saturated leaf green is the one
    # hue the viewer already spends on UI state — selection, hover and the measure overlay all
    # sit in that band — so a vivid plant reads as "this object is highlighted" rather than as
    # a plant. Pulling the chroma down to a mid olive-green keeps it unmistakably foliage while
    # staying inert. The garden plants draw in their catalog materials' own colours
    # (``resolve/plant_models.py``), not in this palette.
    "foliage": (0.34, 0.45, 0.29, 1.0),
    # The snake plant's dark blade and its pale edge band, as muted as ``foliage``.
    "foliage-dark": (0.22, 0.35, 0.24, 1.0),
    "foliage-margin": (0.69, 0.68, 0.43, 1.0),
    # Fired pot clay. Warmer and darker than ``wood`` so a pot beside a casegood is still a
    # pot, and far enough off ``earth``/``structure`` brown to read as glazed rather than dirt.
    "terracotta": (0.66, 0.36, 0.24, 1.0),
}

# The C78.377 nominal bins, in the order ``lamp_role`` searches them.
LAMP_CCT_BINS = (2700, 3000, 3500, 4000, 5000)


def lamp_role(cct_k: float | None) -> str:
    """The ``lamp`` colour role for a luminaire of colour temperature ``cct_k``.

    Symbol builders emit the plain ``lamp`` role because they are handed a size and nothing
    else; the substitution happens where a role is resolved to a colour, which is the only
    place the product type — and so its ``cct_k`` — is in hand. A type with no CCT (a
    non-luminaire that borrowed the role, or a product whose datasheet we never captured)
    keeps the plain role, so this is additive: nothing already drawn changes shade.
    """
    if not cct_k:
        return "lamp"
    return f"lamp-{min(LAMP_CCT_BINS, key=lambda bin_k: abs(bin_k - cct_k)):d}"

# Drawn-line weights. Plan symbols read as a hierarchy: the object outline is the heaviest
# line, interior divisions medium, and detail (seams, grout, burner rings) lightest.
OUTLINE_WEIGHT = 0.25
DETAIL_WEIGHT = 0.18

CIRCLE_SEGMENTS = 32
# Wide mirror rims need finer tessellation than the small plan-symbol circles.
DEPTH_CYLINDER_SEGMENTS = 64
# The silvered backing is opaque and polished, unlike translucent window glass.
MIRROR_SURFACE_PROPERTIES = {"metalness": 1.0, "roughness": 0.08}
PART_SURFACE_PROPERTIES = {
    "plastic-white": {"metalness": 0.0, "roughness": 0.45},
    "high-gloss-white": {"metalness": 0.0, "roughness": 0.16},
    "havback-beige": {"metalness": 0.0, "roughness": 0.65},
    "appliance-white": {"metalness": 0.0, "roughness": 0.4},
    "porcelain": {"metalness": 0.0, "roughness": 0.22},
    "faucet": {"metalness": 1.0, "roughness": 0.12},
    "appliance-steel": {"metalness": 0.85, "roughness": 0.32},
    "laundry-black-steel": {"metalness": 0.75, "roughness": 0.32},
    "chrome": {"metalness": 1.0, "roughness": 0.12},
    "mirror": MIRROR_SURFACE_PROPERTIES,
    "brushed-nickel": {"metalness": 0.85, "roughness": 0.32},
}

# Product-specific roles can retain an identifiable finish in a portable material browser.
PART_MATERIAL_NAMES = {"solid-surface": "Swanstone solid surface", "chrome": "Chrome",
                       "clear-glass": "Clear shower glass"}


def clamp(value: float, low: float, high: float) -> float:
    """Hold a scaled dimension between an absolute floor and a share-of-the-object ceiling.

    The ceiling wins when the two cross: ``low`` is a legibility minimum, ``high`` is usually
    a fraction of the object itself, and a symbol that leaves its own footprint is worse than
    one drawn slightly too fine.
    """
    return min(high, max(low, value))


def rect(cx: float, cy: float, w: float, d: float, *,
         fill: str | None = None, weight: float = OUTLINE_WEIGHT) -> Stroke:
    """A closed axis-aligned rectangle centred on ``(cx, cy)``."""
    hw, hd = w / 2.0, d / 2.0
    return {"points": ((cx - hw, cy - hd), (cx + hw, cy - hd),
                       (cx + hw, cy + hd), (cx - hw, cy + hd)),
            "closed": True, "fill": fill, "weight": weight}


def circle(cx: float, cy: float, r: float, *, segments: int = CIRCLE_SEGMENTS,
           fill: str | None = None, weight: float = OUTLINE_WEIGHT) -> Stroke:
    """A closed polygonised circle — see the module note on why this is not an arc node."""
    return ellipse(cx, cy, r, r, segments=segments, fill=fill, weight=weight)


def ellipse(cx: float, cy: float, rx: float, ry: float, *, segments: int = CIRCLE_SEGMENTS,
            fill: str | None = None, weight: float = OUTLINE_WEIGHT) -> Stroke:
    """A closed polygonised ellipse. Toilet bowls and tub basins are ovoid, not round."""
    points = tuple((cx + rx * math.cos(2 * math.pi * index / segments),
                    cy + ry * math.sin(2 * math.pi * index / segments))
                   for index in range(segments))
    return {"points": points, "closed": True, "fill": fill, "weight": weight}


def arc(cx: float, cy: float, r: float, start_degrees: float, end_degrees: float, *,
        segments: int = 16, weight: float = DETAIL_WEIGHT) -> Stroke:
    """An open polygonised arc — a chair back, a swept door edge."""
    start, end = math.radians(start_degrees), math.radians(end_degrees)
    points = tuple((cx + r * math.cos(start + (end - start) * index / segments),
                    cy + r * math.sin(start + (end - start) * index / segments))
                   for index in range(segments + 1))
    return {"points": points, "closed": False, "fill": None, "weight": weight}


def line(p0: Point, p1: Point, *, weight: float = DETAIL_WEIGHT) -> Stroke:
    """A single open segment."""
    return {"points": (p0, p1), "closed": False, "fill": None, "weight": weight}


def polygon(points: Sequence[Point], *, closed: bool = True,
            fill: str | None = None, weight: float = OUTLINE_WEIGHT) -> Stroke:
    """An explicit point list, for the glyphs convention draws rather than parameterises."""
    return {"points": tuple((float(x), float(y)) for x, y in points),
            "closed": closed, "fill": fill, "weight": weight}


def box(cx: float, cy: float, z0: float, z1: float, w: float, d: float, color: str) -> Part:
    """One massing box, spanning ``z0``..``z1`` and centred on ``(cx, cy)`` in plan."""
    return {"center": (cx, cy, (z0 + z1) / 2.0), "size": (abs(w), abs(d), abs(z1 - z0)),
            "color": color, "points": (), "shape": "box"}


def depth_cylinder(cx: float, cy: float, cz: float, radius: float, length: float,
                   color: str) -> Part:
    """A cylinder whose axis runs along plan depth, for pegs projecting from a wall."""
    diameter = abs(radius) * 2.0
    return {"center": (cx, cy, cz), "size": (diameter, abs(length), diameter),
            "color": color, "points": (), "shape": "cylinder-depth"}


def prism(points: Sequence[Point], z0: float, z1: float, color: str) -> Part:
    """One massing prism: an arbitrary plan ring swept ``z0``..``z1``.

    For the solids a box genuinely cannot state — a neo-angle shower pan is a pentagon, and
    a box would draw a 36" square where the room's diagonal actually is. The bounding box is
    carried alongside so nothing has to special-case a ring to get a size out of a part.
    """
    ring = tuple((float(x), float(y)) for x, y in points)
    xs = [x for x, _ in ring]
    ys = [y for _, y in ring]
    return {"center": ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, (z0 + z1) / 2.0),
            "size": (max(xs) - min(xs), max(ys) - min(ys), abs(z1 - z0)),
            "color": color, "points": ring, "shape": "prism"}


def with_material_refs(parts: tuple[Part, ...], material_refs: Mapping[str, str] | None
                       ) -> tuple[Part, ...]:
    """Tag each part whose colour role the type maps to a catalog material."""
    if not material_refs:
        return parts
    return tuple({**part, "material_ref": material_refs[part["color"]]}
                 if part["color"] in material_refs else part for part in parts)


def part_hex(role: str) -> str:
    """The ``#rrggbb`` a consumer without the linear palette (the browser) should draw."""
    red, green, blue, _ = PART_COLORS.get(role, PART_COLORS["wood"])
    return "#{:02x}{:02x}{:02x}".format(*(max(0, min(255, round(channel * 255)))
                                          for channel in (red, green, blue)))
