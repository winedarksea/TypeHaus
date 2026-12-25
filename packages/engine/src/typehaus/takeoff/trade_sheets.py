"""Which drawings and open items belong to which trade: the one table a bid package's sheet
list (``haus bids``) and a trade packet (``haus print --packet``) both read.

By view id, never by sheet number: a house moves its views between sheets.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from typing import TYPE_CHECKING

from typehaus.model.enums import SliceKind

if TYPE_CHECKING:
    from typehaus.resolve.model import ResolvedModel

#: Selects the details a house authored itself: ``detail.<tag>``, against the engine's own
#: ``detail.<kind>:<key>``. Read only for a detail whose ``Slice.trades`` names nobody.
AUTHORED_DETAILS = "detail.<authored>"

#: What every packet opens with.
EVERY_PACKET: tuple[str, ...] = ("general.cover", "general.notes", "general.symbols")

_SPEC = "notes.specifications"
_STRUCTURAL = "notes.structural"

#: Trade -> the views it works from; a trailing ``*`` is a prefix. A packet adds
#: :data:`EVERY_PACKET` and the floor plan of each storey the trade works on, so ``plan.*``
#: stands here only for trades that need every floor whatever the bill of materials locates.
TRADE_VIEWS: dict[str, tuple[str, ...]] = {
    "general": ("site.plan", "plan.*"),
    "earth": ("site.plan", _STRUCTURAL, "foundation.plan*", "section.center"),
    "drainage": ("site.plan", "foundation.plan*", "roof.plan", "drainage.*"),
    "landscaping": ("site.plan",),
    "concrete": (_STRUCTURAL, "foundation.plan*", "schedule.hardware", "section.*",
                 "detail.wall_foundation*"),
    "masonry": (_STRUCTURAL, _SPEC, "elevation.*", "section.*"),
    "framing": (_STRUCTURAL, "foundation.plan*", "framing.*", "roof_framing.*", "bracing.*",
                "winder.*", "schedule.framing", "schedule.hardware", "section.*",
                AUTHORED_DETAILS, "detail.wall_foundation*", "detail.storey_stack*",
                "detail.wall_roof*", "detail.roof_ridge*", "schedule.doors",
                "schedule.windows"),
    "stairs": ("framing.*", "winder.*", "section.*", "schedule.stairs", "detail.guards"),
    "roofing": (_SPEC, "roof.plan", "elevation.*", AUTHORED_DETAILS, "detail.wall_roof*",
                "detail.roof_ridge*"),
    "gutters": ("roof.plan", "elevation.*", "drainage.*"),
    "siding": (_SPEC, "elevation.*", AUTHORED_DETAILS, "detail.wall_foundation*",
               "detail.opening_perimeter*", "detail.wall_roof*", "schedule.doors",
               "schedule.windows"),
    "spray_foam": ("general.energy", _SPEC, "section.*", "detail.storey_stack*"),
    "insulation": ("general.energy", _SPEC, "section.*", "detail.wall_roof*"),
    "drywall": (_SPEC, "plan.*", "schedule.finishes"),
    "paint": (_SPEC, "plan.*", "schedule.finishes", "schedule.paint"),
    "openings": (_SPEC, "elevation.*", "detail.opening_perimeter*", "schedule.doors",
                 "schedule.windows"),
    "tile": (_SPEC, "plan.*", "enlarged.bath.*", "schedule.finishes"),
    "flooring": (_SPEC, "plan.*", "schedule.finishes"),
    "resilient": (_SPEC, "plan.*", "schedule.finishes"),
    "carpentry": (_SPEC, "plan.*", AUTHORED_DETAILS, "schedule.doors", "schedule.finishes",
                  "schedule.casework"),
    "millwork": (_SPEC, "schedule.doors", "schedule.finishes", "schedule.casework"),
    "countertops": ("enlarged.bath.*", "schedule.casework"),
    "plumbing": ("foundation.plan*", "enlarged.bath.*", "plumbing.*",
                 "enlarged.plumbing.*", "schedule.plumbing"),
    "electrical": ("enlarged.mechanical.*", "electrical.*", "lighting.*", "schedule.panel",
                   "schedule.luminaires", "schedule.data", "schedule.grounding",
                   "schedule.labels"),
    "low_voltage": ("electrical.*", "lighting.*", "schedule.luminaires", "schedule.data"),
    "mechanical": ("general.energy", "general.ventilation", "enlarged.mechanical.*", "hvac.*",
                   "schedule.ducts"),
    "furniture": ("plan.*",),
}

_FOUNDATION = ("earth", "concrete")
_ELECTRICAL = ("electrical",)
_FRAMING = ("framing",)

#: Check id prefix -> the trades its open permit item concerns. The longest prefix wins; an
#: item no prefix names goes to every crew rather than to none.
OPEN_ITEM_TRADES: dict[str, tuple[str, ...]] = {
    # the lot and the ground
    "code.site_": ("general", "earth", "concrete", "landscaping"),
    "code.R401_3": ("earth", "drainage", "landscaping"),
    "code.R405_1": ("earth", "drainage", "concrete"),
    "code.MN_1309_0406": ("concrete", "drainage"),
    "code.MN_1303_2402": ("concrete", "plumbing"),
    "code.MN_1309_0404": ("concrete", "framing"),
    "code.R403_1_6": ("concrete", "framing"),
    "code.R506_2_1": _FOUNDATION,
    "code.R309_1": ("concrete",),
    # structure
    "structural.": _FRAMING,
    "structural.frost_depth": _FOUNDATION,
    "structural.footing_": _FOUNDATION,
    "structural.bearing_wall_footing": _FOUNDATION,
    "structural.foundation_": _FOUNDATION,
    "structural.srw_": ("earth", "landscaping"),
    "structural.concrete_": ("concrete",),
    "structural.column_": ("concrete", "framing"),
    "structural.base_rotation": ("concrete", "framing"),
    "structural.deck_tie": ("concrete", "framing"),
    "structural.thermal_break": ("concrete",),
    "structural.deck_footing_size": ("concrete", "framing"),
    "structural.deck_post_size": ("concrete", "framing"),
    "structural.lateral_racking": ("concrete", "framing"),
    "structural.strap_": ("concrete", "framing"),
    "structural.anchor_rod_": ("concrete", "framing"),
    "structural.veneer_": ("masonry",),
    "structural.wet_wall_bearing": ("framing", "plumbing"),
    "structural.cladding_": ("siding",),
    "structural.girt_fastening": ("framing", "siding"),
    # the shell and the finishes
    "code.energy_prescriptive": ("insulation", "spray_foam", "openings"),
    "code.N1102_4": ("insulation", "spray_foam", "framing"),
    "code.MN_1309_0702": ("insulation", "drywall", "paint"),
    "code.R402_2_4": ("insulation", "carpentry"),
    "code.R806_": ("roofing", "insulation"),
    "code.R807_1": ("framing", "drywall"),
    "code.R903_": ("roofing", "siding"),
    "code.R905_": ("roofing",),
    "code.R302_1_": ("framing", "siding", "drywall"),
    "code.R302_5": ("drywall", "carpentry"),
    "code.R302_7": ("drywall",),
    "code.fireblock_": ("framing", "insulation"),
    "code.R302_1": ("framing", "drywall"),
    "code.R316_": ("spray_foam", "insulation", "drywall"),
    "code.R303_1": ("openings",),
    "code.R308_4": ("openings",),
    "code.R308_4_4": ("stairs",),
    "code.R310_": ("openings", "earth"),
    "code.R311_1": ("openings",),
    "code.R311_2": ("openings",),
    "code.R311_door": ("openings",),
    "code.R311_3": ("concrete", "framing"),
    "code.R311_6": _FRAMING,
    "code.R311_7": ("stairs", "framing"),
    "code.R301_5": ("stairs",),
    "code.R312_1": ("stairs",),
    "code.R312_2": ("openings",),
    "code.R304_": _FRAMING,
    "code.R305_": _FRAMING,
    # the systems
    "electrical.": _ELECTRICAL,
    "code.E39": _ELECTRICAL,
    "code.NEC_": _ELECTRICAL,
    "code.NEC_250_52_ufer": ("electrical", "concrete"),
    "code.R303_7": _ELECTRICAL,
    "code.R303_8": _ELECTRICAL,
    "code.R314": _ELECTRICAL,
    "code.R315": _ELECTRICAL,
    "code.R324": ("electrical", "roofing"),
    "code.R327": _ELECTRICAL,
    "mep.": ("plumbing",),
    "mep.sleeve_": ("plumbing", "concrete"),
    "mep.duct_": ("mechanical",),
    "mep.erv_": ("mechanical",),
    "mep.lineset_": ("mechanical",),
    "mep.condensate_": ("mechanical", "plumbing"),
    "mep.attic_appliance_": ("mechanical",),
    "mep.appliance_vent_": ("mechanical", "plumbing"),
    "mep.vent_termination_": ("mechanical", "plumbing"),
    "mep.deck_equipment_": ("mechanical", "electrical"),
    "code.MN_4714_": ("plumbing",),
    "code.UPC_": ("plumbing",),
    "code.MN_1346_": ("mechanical",),
    "code.M1502": ("mechanical",),
    "code.N1103_6": ("mechanical",),
    "code.R303_3": ("mechanical",),
}


def selects(selector: str, view_id: str) -> bool:
    if selector == AUTHORED_DETAILS:
        return (view_id.startswith("detail.") and ":" not in view_id
                and view_id != "detail.guards")
    if selector.endswith("*"):
        return view_id.startswith(selector[:-1])
    return view_id == selector


def detail_trades(model: ResolvedModel) -> dict[str, tuple[str, ...]]:
    """View id -> ``Slice.trades``, for the authored details and sections that name theirs."""
    found = {f"{'section' if s.kind is SliceKind.SECTION else 'detail'}.{s.tag}": s.trades
             for s in model.plan.elements_of_kind("Slice") if s.trades}
    if unknown := {t for trades in found.values() for t in trades} - set(TRADE_VIEWS):
        raise ValueError(f"Slice.trades names no trade: {', '.join(sorted(unknown))}")
    return found


def views_for(trades: Iterable[str], view_ids: Iterable[str],
              named: Mapping[str, tuple[str, ...]],
              unframed: Collection[str] = ()) -> tuple[str, ...]:
    """The ``view_ids`` any of ``trades`` works from, in the order given; ``named`` is
    :func:`detail_trades`, ``unframed`` what ``framing_views.framing_left_out`` takes from the
    framing trade alone."""
    def works_from(trade: str, view_id: str) -> bool:
        if view_id in named:
            return trade in named[view_id]
        return not (trade == "framing" and view_id in unframed) and any(
            selects(selector, view_id) for selector in TRADE_VIEWS.get(trade, ()))

    trades = tuple(trades)
    return tuple(v for v in view_ids if any(works_from(trade, v) for trade in trades))


def item_trades(check_ids: Iterable[str]) -> frozenset[str] | None:
    """The trades an open item with these checks concerns; ``None`` for every trade."""
    found: set[str] = set()
    for check_id in check_ids:
        prefixes = [prefix for prefix in OPEN_ITEM_TRADES if check_id.startswith(prefix)]
        if prefixes:
            found.update(OPEN_ITEM_TRADES[max(prefixes, key=len)])
    return frozenset(found) or None
