"""Classification rules over the trade vocabulary: which trade a material, an assembly
layer, a solid, a framing member or a placeable belongs to.

Split from :mod:`typehaus.vocabulary.trades` (the vocabulary itself) so the tables that *name*
trades stay short and the rules that *pick* one are in one place for the viewer
(``resolve/geometry_build.py``, ``emit/gltf``, ``server/model_json``) and the BOM
(``takeoff/cost_codes.py``) to share. Facts beat spelling: a rule reads a material ref, a
layer function, a domain, a member category — never a display name.
"""

from __future__ import annotations

import fnmatch
from collections.abc import Iterable, Mapping
from typing import Any, cast

from typehaus.model.assembly import Layer
from typehaus.model.layer_functions import by_value
from typehaus.model.plan import PlanModel
from typehaus.resolve.assembly_material import solid_trade_material
from typehaus.resolve.model import ResolvedLayer
from typehaus.resolve.solid_categories import SOLID_CATEGORIES, categories_where
from typehaus.vocabulary.trades import FALLBACK_TRADE, TRADES, sequence_rank, solid_trade

# --- materials --------------------------------------------------------------------------

#: Material-ref glob -> trade, first match wins, for a material that states no ``trade``. Only
#: generic words whose trade is on their face: a product's or a house's own name belongs on its
#: ``Material.trade``. A ref that says nothing (``air-barrier``) falls to the layer/section rule.
MATERIAL_TRADE_PATTERNS: tuple[tuple[str, str], ...] = (
    ("gwb*", "drywall"),
    ("resilient-channel*", "drywall"),
    ("*paint*", "paint"),
    ("*spray-foam*", "spray_foam"),
    ("*fiberglass*", "insulation"),
    ("blown-*", "insulation"),
    ("mineral-wool*", "insulation"),
    ("polyiso*", "insulation"),
    ("xps*", "insulation"),
    ("eps*", "insulation"),
    ("icf-eps*", "insulation"),
    ("*sod", "landscaping"),
    ("geotextile*", "landscaping"),
    ("*brick*", "masonry"),
    ("cmu*", "masonry"),
    ("standing-seam*", "roofing"),
    ("asphalt-shingle*", "roofing"),
    ("roof-*", "roofing"),
    ("concrete", "concrete"),
    ("tile*", "tile"),
    ("siding-*", "siding"),
    ("board-batten*", "siding"),
    ("corrugated-panel*", "siding"),
    ("pbr-panel*", "siding"),
    # A deck plank is laid by the crew that framed the deck, not a floor installer
    # (decision #115): it went to flooring while flooring was one bid.
    ("composite-deck*", "framing"),
    ("aluminum-deck*", "framing"),
    ("plywood-subfloor*", "framing"),
    ("*plywood*", "framing"),
    ("spf", "framing"), ("kdat", "framing"), ("pt-syp", "framing"),
    ("lvl", "framing"), ("glulam*", "framing"),
    ("*-timber", "framing"), ("douglas*", "framing"),
    ("*-tg", "carpentry"),
)

#: Material tag (lower case) -> the trade its ``Material.trade`` states.
StatedTrades = Mapping[str, str]
_STATED: dict[int, tuple[Any, StatedTrades]] = {}


def stated_trades(library: Any) -> StatedTrades:
    """The library's own ``Material.trade`` answers, cached per library instance. A pour or
    masonry (``mineral_body``) whose tag names no trade takes that one."""
    hit = _STATED.get(id(library))
    if hit is not None and hit[0] is library:
        return hit[1]
    stated = {m.tag.lower(): m.trade for m in library.materials if m.trade is not None}
    if unknown := {tag: trade for tag, trade in stated.items() if trade not in TRADES}:
        raise ValueError(f"Material.trade names trades that do not exist: {unknown}; "
                         f"one of {sorted(TRADES)}")
    for m in library.materials:
        if m.mineral_body and material_trade(m.tag, stated) is None:
            stated[m.tag.lower()] = m.mineral_body
    if len(_STATED) > 16:
        _STATED.clear()
    _STATED[id(library)] = (library, stated)
    return stated


def material_trade(material_ref: str | None, stated: StatedTrades | None = None) -> str | None:
    """The trade a material states (``Material.trade``), else the one its ref names on its
    face, or ``None`` when neither does."""
    if not material_ref:
        return None
    ref = material_ref.strip().lower().split(":", 1)[0]
    if stated and ref in stated:
        return stated[ref]
    for pattern, trade in MATERIAL_TRADE_PATTERNS:
        if fnmatch.fnmatchcase(ref, pattern):
            return trade
    return None


# --- assembly layers ------------------------------------------------------------------

#: Layer function -> the trade it takes when neither material nor scope says otherwise.
#: Every ``LayerFunction`` (``model/layer_functions``) plus the spellings the takeoff and
#: the IR emit.
_TRADE = cast(dict[str, str], by_value("trade"))
LAYER_FUNCTION_TRADE: dict[str, str] = {
    **{k: _TRADE[k] for k in ("structure", "sheathing", "membrane", "drainage", "insulation")},
    "insulation (cavity)": "insulation",
    "airgap": _TRADE["airgap"],
    "air_gap": _TRADE["airgap"],
    **{k: _TRADE[k] for k in ("furring", "cladding", "finish")},
    "lining": "drywall",
}

_ROOF_SCOPES = ("roof",)
_CEILING_SCOPES = ("roof ceiling", "ceiling")
# "foundation wall" is ``takeoff/envelope.py``'s scope for a wall flagged ``is_foundation``,
# and it belongs here for the same reason "slab" does: the membrane on a foundation wall is
# applied by the concrete/earth crew against green concrete and buried the same week. Left
# out, it fell through to the siding branch below and the below-grade waterproofing
# scheduled after the roof was on — with ``insp/foundation_backfill`` ("Waterproofing,
# drainage and backfill") waiting on it from the other side.
_POUR_SCOPES = (*sorted(categories_where(is_pour=True)), "foundation wall")


def layer_trade(function: str | None, scope: str | None = None,
                material: str | None = None, stated: StatedTrades | None = None) -> str:
    """The trade an assembly layer belongs to. Material first, then function × scope."""
    from_material = material_trade(material, stated)
    if from_material == "insulation" and (scope or "").strip().lower() in _POUR_SCOPES:
        return "concrete"            # under-slab and foundation board: set with the forms
    if from_material is not None:
        return from_material
    key = (function or "").strip().lower()
    where = (scope or "").strip().lower()
    if key.startswith("insulation"):
        return "insulation"
    if key == "cladding":
        return "roofing" if where in _ROOF_SCOPES else "siding"
    if key == "membrane":
        if where in _ROOF_SCOPES:
            return "roofing"
        if where in _POUR_SCOPES:
            return "concrete"        # under-slab vapour retarder, below-grade waterproofing
        if where in _CEILING_SCOPES:
            return "insulation"      # ceiling vapour retarder goes up with the blown fill
        return "siding"              # WRB / air barrier on a wall
    if key in ("finish", "lining"):
        return "carpentry" if material else "drywall"
    if key == "structure":
        return "framing"
    return LAYER_FUNCTION_TRADE.get(key, FALLBACK_TRADE)


def layer_trades(layers: Iterable[Layer | ResolvedLayer],
                 scope: str = "wall", stated: StatedTrades | None = None) -> tuple[str, ...]:
    """The trade SET of a layer stack, in sequence order, deduplicated. ``layers`` are
    resolved layers (``function``/``material_ref``) or catalog layers (``function`` is an
    enum)."""
    found: set[str] = set()
    for layer in layers:
        function = getattr(layer, "function", None)
        if function is not None and hasattr(function, "value"):
            function = function.value
        found.add(layer_trade(function, scope, getattr(layer, "material_ref", None), stated))
    # Sequence order, framing last: the sticks are their own node, so a body's primary
    # trade should be the skin a reader sees (siding, drywall, roofing), not the studs.
    return tuple(sorted(found, key=lambda t: (t == "framing", sequence_rank(t))))


def assembly_trades(plan: PlanModel, assembly_tag: str | None,
                    scope: str) -> tuple[str, ...]:
    """The trade set of a catalog assembly's layer stack (a roof, whose resolved record
    carries no layers)."""
    assembly = plan.library.resolve_assembly(assembly_tag) if assembly_tag else None
    layers = getattr(assembly, "layers", ()) or ()
    return layer_trades(layers, scope, stated_trades(plan.library)) or (FALLBACK_TRADE,)


# --- solids -----------------------------------------------------------------------------

#: Categories a concrete ``structure_material`` turns into a pour (a cast column) — the
#: mirror of a laid deck in a ``slab`` row.
_CAST_BY_MATERIAL = categories_where(material_refile="cast")
#: Categories whose material may say "not a pour": a plank deck, a sod green, an XPS wing.
#:
#: ** "footing" JOINED ON 2026-09-15 AND IT USED TO BE UNCONDITIONAL. ** Every footing
#: this engine had ever resolved was concrete, so a footing took its category's trade
#: and its material was never consulted. 2024 IRC R403.5 ends that: a consolidated
#: crushed-stone footing is a footing in every structural sense — under a wall, with a
#: width, a depth and a bearing plane, carrying load — and no concrete sub places it.
#: Without this it billed to the concrete trade, which would schedule it into a pour
#: sequence with nothing to pour, in a package the excavator has already left.
_LAID_BY_MATERIAL = categories_where(material_refile="laid")
#: A slab's base course: the layer material's own trade.
_LAYER_BY_MATERIAL = categories_where(material_refile="layer")
#: A fitted finish: a material that names a trade (solid surface) takes it.
_FINISH_BY_MATERIAL = categories_where(material_refile="finish")


def solid_trades(category: str | None, material: str | None = None,
                 stated: StatedTrades | None = None) -> tuple[str, ...]:
    """The trade set of a resolved solid: its category, overridden by a material that
    positively says otherwise. A row with no material has said nothing. A pour's ``material``
    is ``"concrete"`` whatever its tag (``resolve/assembly_material.trade_material``)."""
    key = (category or "").strip().lower()
    trade = solid_trade(key)
    mat = (material or "").strip().lower()
    if key == "insulation" and material_trade(mat, stated) == "spray_foam":
        return ("spray_foam",)
    if key in _CAST_BY_MATERIAL and mat == "concrete":
        return ("concrete",)
    if key in _LAYER_BY_MATERIAL:  # the layer's own trade, as takeoff/envelope.py bills it
        return (material_trade(mat, stated) or "concrete",)
    finish = material_trade(mat, stated) if key in _FINISH_BY_MATERIAL else None
    if finish:
        return (finish,)
    if key in _LAID_BY_MATERIAL and mat and mat != "concrete":
        laid = material_trade(mat, stated) or "framing"
        # FPSF wing foam is laid on the bearing soil in the foundation sequence, by the
        # foundation contractor (adjudicated audit:2026-09-12#concrete:slab:SG_FROST_WING).
        return ("concrete",) if laid == "insulation" else (laid,)
    also = SOLID_CATEGORIES[key].also_trades if key in SOLID_CATEGORIES else ()
    return (trade, *also)


def resolved_solid_trades(plan: PlanModel, solid: Any) -> tuple[str, ...]:
    """A ``ResolvedSolid``'s trade set: its category, re-filed by what it is made of."""
    return solid_trades(solid.category, solid_trade_material(plan, solid),
                        stated_trades(plan.library))


# --- placeables and members -----------------------------------------------------------

#: Canvas-object domain -> viewer trade. Casework is domain ``furniture`` and the BOM files
#: it under carpentry (``cost_facts``); the viewer keeps it with the furniture until a
#: ``FurnitureType.built_in`` flag exists. Accepted divergence, flagged in the plan.
CANVAS_DOMAIN_TRADE: dict[str, str] = {
    "plumbing": "plumbing",
    "electrical": "electrical",
    "mechanical": "mechanical",
    "appliance": "furniture",
    "furniture": "furniture",
    "opening": "openings",
}

#: Framing member categories that are the stair builder's, not the framer's.
STAIR_MEMBER_CATEGORIES = frozenset({
    "stringer", "tread", "riser", "winder", "newel", "landing", "landing_framing",
})

#: Member category -> trade, where a ``framing_by_size`` row's ``types`` are all one of
#: these. Anything mixed, or a category not named, is the framer's stick.
MEMBER_CATEGORY_TRADE: dict[str, str] = {
    **{category: "stairs" for category in STAIR_MEMBER_CATEGORIES},
    "stair_subdeck": "framing",
    # A bought trim board, with the base and casing.
    "stair_skirt": "carpentry",
    # A stair's gypsum underside (resolve/stair_undersides.py).
    "stair_soffit": "drywall",
    "gutter": "gutters",
    "rebar": "concrete",
    **{k: _TRADE[k] for k in ("insulation", "airgap", "furring", "cladding")},
    "air_gap": _TRADE["airgap"],
    "corner_trim": "siding", "fascia": "siding", "soffit": "siding",
    "ridge_cap": "roofing", "ridge_closure": "roofing",
    "roof_panel_hem": "roofing", "drip_edge": "roofing",
}


def member_types_trade(types: Iterable[str]) -> str:
    """The trade of a lumber row from the member categories it rolls up."""
    trades = {MEMBER_CATEGORY_TRADE.get(str(t).lower(), "framing") for t in (types or ())}
    return trades.pop() if len(trades) == 1 else "framing"


#: Record families the viewer and the glTF emitter route without a category: the trade
#: each carries. Mirrored into the manifest as ``recordFamilyTrades``.
RECORD_FAMILY_TRADES: dict[str, tuple[str, ...]] = {
    "earth": ("earth",),
    # Washed stone under a footing with the perimeter tile bedded in it: the excavator
    # places it before the pour (so the BOM files the row under earth, ahead of concrete in
    # the sequence) and it is the head of the drainage run (so the viewer shows it under
    # either chip, drainage first).
    "footing_bedding": ("drainage", "earth"),
    "floor_deck": ("framing",),
    "room_floor": ("flooring",),
    "stair": ("stairs",),
    "soffit_framing": ("framing",),
    "brace": ("framing",),
    "solar_panel": ("electrical",),
    "light_run": ("low_voltage",),
    "paneling": ("carpentry",),
    "baseboard": ("carpentry",),
    "door_casing": ("carpentry",),
    "opening": ("openings",),
    "wall_lumber": ("framing",),
}


# --- floor finishes ---------------------------------------------------------------------

#: A floor material's authored hatch -> who lays it. The hatch is what the material IS on a
#: drawing (decision #57), and on a floor that is the installer: tile is set, carpet and
#: sheet goods are a resilient crew's, plank (wood, LVP) the floor installer's.
FLOOR_HATCH_TRADE: dict[str, str] = {
    "masonry": "tile",
    "batt": "resilient",
    "membrane": "resilient",
    "lumber": "flooring",
}


def floor_trade(hatch: str | None, coating: bool = False) -> str | None:
    """The trade of a floor finish (or a layer under one) from its floor's hatch. A coating
    is sealer on the slab, the finisher's; ``None`` when nothing is authored."""
    if coating:
        return "concrete"
    return FLOOR_HATCH_TRADE.get((hatch or "").strip().lower())


def _validate() -> None:
    named = {t for _p, t in MATERIAL_TRADE_PATTERNS} | set(LAYER_FUNCTION_TRADE.values())
    named |= set(FLOOR_HATCH_TRADE.values())
    named |= set(CANVAS_DOMAIN_TRADE.values()) | set(MEMBER_CATEGORY_TRADE.values())
    named |= {t for ts in RECORD_FAMILY_TRADES.values() for t in ts}
    unknown = sorted(named - TRADES)
    if unknown:
        raise ValueError(f"trade_rules names trades that do not exist: {unknown}")


_validate()
