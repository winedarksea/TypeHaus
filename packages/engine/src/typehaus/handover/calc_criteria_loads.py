"""Design-criteria blocks for gravity loads, seismic and the deck snow basis.

Split out of :mod:`typehaus.handover.calc_criteria` (500-line ceiling). The numbers are read off
the inputs the calculations consumed; only the clause each is cited from is written here, and a
place's own rule comes from its profile.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from typehaus.vocabulary.md_writer import table

if TYPE_CHECKING:  # pragma: no cover — typing only
    from typehaus.handover.calc_package import PackageInputs


def input_name(name: str) -> str:
    """A quantity's own name, without a ``<tag>.`` or ``<tag>:`` prefix."""
    return name.rsplit(".", 1)[-1].rsplit(":", 1)[-1]


def consumed(inputs: PackageInputs, names: set[str], unit: str) -> dict[float, list[str]]:
    """``{value: [item ids]}`` for every input named ``names`` in ``unit``."""
    found: dict[float, list[str]] = {}
    for record in inputs.records:
        for quantity in record.inputs:
            if input_name(quantity.name) in names and quantity.unit == unit:
                found.setdefault(round(float(quantity.value), 3), []).append(record.item_id)
    return found


#: ``(label, input names, unit, where the value is cited from)``. Values are derived. The deck
#: rows add the place's own rule (:func:`_deck_cite`).
_GRAVITY = (
    ("Live load, floors and decks", {"floor_live", "live_load"}, "psf",
     "IRC 2018 Table R301.5 (balconies and decks 40 psf)"),
    ("Dead load, floors and decks", {"floor_dead", "dead_load"}, "psf",
     "the deck's design dead load; the adopted rule is to be confirmed"),
    ("Dead load, roof", {"design_dead"}, "psf", "assembly weight carried on the roof beam sheet"),
    ("Dead load, truss wall", {"wall_dead"}, "psf",
     "assembly weight, carried high (jamb take-down note)"),
    ("Guard, concentrated load", {"head_lateral_guard"}, "lb",
     "IRC 2018 Table R301.5: 200 lb in any direction at the top of the guard"),
)


def _deck_cite(names: set[str], cite: str, inputs: PackageInputs) -> str:
    """``cite``, with the rule by which this place amends the deck table, where it states one."""
    rule = getattr(getattr(inputs, "profile", None), "deck_load_rule", "")
    if rule and "floor_live" in names:
        return f"{cite}; deck footnotes of Table R507.6 as amended by {rule} (live 40 psf)"
    if rule and "floor_dead" in names:
        return f"{rule}, Table R507.6 footnotes b and c (dead 10 psf)"
    return cite


def wind_speed_source(speed_mph: float, inputs: PackageInputs) -> str:
    """Where V_ult comes from: the place's own rule where the site states that rule's figure."""
    profile = getattr(inputs, "profile", None)
    rule, adopted = (getattr(profile, name, None)
                     for name in ("wind_speed_rule", "statewide_wind_mph"))
    if not rule or adopted is None:
        return ("as the site states it (ASCE 7-16 Fig. 26.5-1); the adopted figure is to be "
                "confirmed")
    if abs(speed_mph - adopted) > 0.01:
        return (f"as the site states it; {rule} adopts {adopted:g} mph statewide, so this figure "
                "is to be confirmed")
    return f"ASCE 7-16 Fig. 26.5-1 via {rule} ({adopted:g} mph statewide)"


def gravity_block(inputs: PackageInputs) -> str:
    """Live, dead and guard loads the records were graded at, with the items using each."""
    rows = []
    for label, names, unit, cite in _GRAVITY:
        found = consumed(inputs, names, unit)
        if not found:
            continue
        values = ", ".join(f"{v:g}" for v in sorted(found))
        items = {i for ids in found.values() for i in ids}
        rows.append([label, values, unit, _deck_cite(names, cite, inputs), len(items)])
    if not rows:
        return "_No calculation in this package consumed a gravity load input._"
    return table(["Load", "Value", "Unit", "Cited from", "Items"], rows)


def seismic_text(inputs: PackageInputs) -> str:
    """The seismic statement: the category the jurisdiction assigns, and what that does here."""
    category = getattr(getattr(inputs, "profile", None), "seismic_design_category", None)
    if not category:
        return ("The jurisdiction profile states no Seismic Design Category. No calculation in "
                "this package computes a seismic demand; every lateral demand here is wind.")
    basis = getattr(inputs.profile, "seismic_basis", "")
    return (f"**Seismic Design Category {category}**, as the jurisdiction assigns it (IRC Table "
            f"R301.2.2.1{'; ' + basis if basis else ''}). **No calculation in this package "
            "computes a seismic demand: every lateral demand is wind.** Seismic is not "
            "analysed and nothing here claims that it does not govern.")


def deck_snow_block(site: Any, inputs: PackageInputs) -> str:
    """What the deck members carry for snow, where this package grades one. One source:
    ``engineering.deck_snow``, which holds the records open on the same question."""
    from types import SimpleNamespace

    from typehaus.engineering.deck_snow import carries_deck, deck_basis_text

    plan = getattr(inputs.model, "plan", None)
    ctx = SimpleNamespace(plan=plan, model=inputs.model, soil_class=None, soil_basis=None,
                          preferences=getattr(inputs, "preferences", None))
    if not any(carries_deck(record, ctx) for record in inputs.records):
        return ""
    return "**Deck snow.** " + deck_basis_text(ctx)
