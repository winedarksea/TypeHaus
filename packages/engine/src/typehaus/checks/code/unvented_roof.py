"""IRC / MSRC R806.5 — unvented attic and unvented enclosed rafter assemblies.

The section every "hot roof" is built under. Its subject is the assembly with **no
ventilated airspace between the insulation and the roof sheathing**: the condition R806.2's
1/150 net-free-area ratio explicitly does not govern
(``code.R806_2_attic_ventilation`` scope-passes naming this section by number), so this
module grades what R806.5 itself requires.

What R806.5 actually asks, and what this module grades:

* the assembly is inside the building thermal envelope (item 1);
* **no interior Class I vapour retarder on the ceiling side** (item 2) — a poly sheet or a
  vapour-barrier primer under the drywall is what turns a sealed deck into a cavity that
  cannot dry in either direction, which is why the code forbids it here and permits it
  almost everywhere else;
* in climate zones 5-8, any air-impermeable insulation is itself **at least a Class II
  vapour retarder** (item 4);
* and the insulation is placed by one of the three arrangements in item 5, each with its own
  arithmetic:

  =============  ======================================================================
  item 5.1.1     air-impermeable insulation only, in direct contact with the underside
                 of the sheathing
  item 5.1.2     air-permeable insulation in the bay ONLY, with rigid board or air-
                 impermeable insulation ABOVE the deck at the Table R806.5 R-value
  item 5.1.3     BOTH — the air-impermeable layer against the sheathing at the Table
                 R806.5 R-value, the air-permeable insulation directly under it.
                 Flash-and-batt.
  =============  ======================================================================

  **These are the 2018/2021 numbers, and they are not a reindex of the 2015 ones.** The
  2015 edition numbered the same three arrangements 5.1 (above-deck), 5.2 (against the
  underside) and 5.3 (both); 2018 regrouped them under 5.1 and **swapped the first two**,
  so a 2015 "5.1" is a 2018 "5.1.2" and a 2015 "5.2" is a 2018 "5.1.1". Reading the old
  numbers against the current code silently lands on the wrong arrangement, and 2018 also
  gave item **5.2** an unrelated meaning (vapour diffusion ports, climate zones 1-3).
  Item 5.1.4 exists as well and this module does not grade it.

Table R806.5 is a *condensation-control* minimum, not an energy one: it is the R needed
above (or against) the sheathing to hold the first condensing surface above the dew point
for the zone, and it is why the same 5" of foam that is generous in zone 5 is marginal in
zone 8. The whole point of items 5.1.2 and 5.1.3 is that meeting it makes outward drying
unnecessary — which is the reading :mod:`typehaus.checks.building_science.condensation`
defers to, because a steady-state Glaser walk cannot grade an assembly sealed on its cold
side by an impermeable metal panel (see ``r806_5_compliance`` and its caller there).

The zone is the place's (``PrescriptiveEnvelope.zone``). The finding states it and reports the
harsher zone's row alongside, where the place holds both: the difference is the whole AHJ
conversation on a roof designed near the line. A place that states no zone reads UNKNOWN.
"""

from __future__ import annotations

from dataclasses import dataclass

# Defining module, not the ``typehaus.energy`` facade: that facade imports ``checks``,
# which imports this, so the cycle only resolves by accident of import order.
from typehaus.checks.building_science.energy_scope import _storey_is_conditioned
from typehaus.checks.building_science.glaser import vapor_retarder_class
from typehaus.checks.code.residential._common import _fail, _na, _pass, _unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions import JurisdictionProfile
from typehaus.model.assembly import Assembly, Layer
from typehaus.model.enums import LayerFunction
from typehaus.model.plan import Library
from typehaus.resolve.roof_lid import rafter_fill_share

CHECK_ID = "code.R806_5_unvented_roof"
CODE = "R806.5"

#: Table R806.5, "Insulation for Condensation Control" — the minimum R-value of rigid board
#: or air-impermeable insulation, by climate zone. The values are a dew-point calculation
#: reduced to a table: enough R outboard of (or against) the sheathing that the first
#: condensing surface stays above the interior dew point through the heating season.
TABLE_R806_5: dict[str, float] = {
    "1": 5.0, "2": 5.0, "3": 5.0, "4C": 10.0, "4A": 15.0, "4B": 15.0,
    "5": 20.0, "6": 25.0, "7": 30.0, "8": 35.0,
}


def climate_zone(profile: JurisdictionProfile) -> str:
    """The place's climate zone; ``""`` where it states none."""
    return profile.climate.zone if profile.climate is not None else ""


@dataclass(frozen=True)
class R806_5_Result:
    """What R806.5 makes of one roof assembly.

    ``item`` names the arrangement of item 5 the assembly is built to, in 2018/2021 IRC
    numbering ("5.1.1", "5.1.2", "5.1.3"), or is ``None`` when it matches none of them.
    ``deck_contact_r`` is the R of the air-impermeable insulation the table governs —
    above the deck for 5.1.2, against its underside for 5.1.1/5.1.3 — and ``None`` when
    there is none to measure.
    """

    item: str | None
    #: The table's row; None where the place states no climate zone.
    required_r: float | None
    deck_contact_r: float | None
    #: Class of the tightest air-impermeable insulation, or None when unrated. Item 4 asks for
    #: Class II or tighter (IRC R702.7.1), and item 2 forbids Class I on the ceiling side.
    air_impermeable_class: str | None
    #: The ceiling-side Class I retarder item 2 forbids, named — or None where there is none.
    interior_class_i_layer: str | None
    #: Inputs the library could not supply, by material name. Non-empty means UNKNOWN.
    missing: tuple[str, ...]

    @property
    def meets_table(self) -> bool:
        return (self.deck_contact_r is not None and self.required_r is not None
                and self.deck_contact_r + 1e-6 >= self.required_r)

    @property
    def complies(self) -> bool:
        """Every condition of R806.5 this module can grade, together."""
        return (not self.missing and self.item is not None and self.meets_table
                and self.interior_class_i_layer is None
                and (self.item == "5.1.2" or self.air_impermeable_class in {"I", "II"}))

    @property
    def deck_contact_insulation(self) -> bool:
        """Item 5.1.1/5.1.3 — the air-impermeable layer is against the sheathing, not above it.

        This is the property :mod:`~typehaus.checks.building_science.condensation` keys on:
        it is the arrangement in which the code says outward drying is not required, so a
        Glaser walk demanding one is grading a criterion the section replaced.
        """
        return self.item in {"5.1.1", "5.1.3"}


def _outermost_structure(layers: list[Layer]) -> int | None:
    """Index of the last STRUCTURE layer — the rafter bay, in an interior->exterior stack."""
    found = None
    for index, layer in enumerate(layers):
        if layer.function is LayerFunction.STRUCTURE:
            found = index
    return found


def _permeance(material_ref: str, thickness_in: float, library: Library,
               missing: list[str]) -> float | None:
    material = library.material(material_ref)
    if material is None:
        missing.append(material_ref)
        return None
    permeance = material.vapor_permeance_at(thickness_in)
    if permeance is None:
        missing.append(material.name)
    return permeance


def r806_5_compliance(assembly: Assembly, library: Library, zone: str) -> R806_5_Result:
    """Grade one roof assembly against R806.5 — pure, and shared with the condensation gate.

    Interior -> exterior throughout, which is the order both ``default_lining`` and
    ``layers`` are authored in. "Direct contact with the underside of the structural roof
    sheathing" is read literally: the bay's fills must reach the top of the bay, because a
    partly-filled bay leaves an air space between the last fill and the deck and the phrase
    then describes something the assembly does not have. That is not a technicality —
    crediting an unfilled remainder as "direct contact" would double-count the same depth as
    both insulation and condensation margin.
    """
    missing: list[str] = []
    required = TABLE_R806_5.get(zone)
    layers = list(assembly.default_lining) + list(assembly.layers)
    structure_index = _outermost_structure(layers)

    # Item 2: a Class I retarder anywhere on the ceiling side of the assembly — every layer
    # inboard of the rafter bay, which is the lining plus any interior board.
    interior_class_i: str | None = None
    for layer in layers[:structure_index if structure_index is not None else 0]:
        if vapor_retarder_class(_permeance(layer.material_ref, layer.thickness.inches,
                                           library, missing)) == "I":
            interior_class_i = layer.name
            break

    bay_air_impermeable_r = 0.0
    bay_air_permeable_r = 0.0
    tightest_class: str | None = None
    deck_contact = False
    if structure_index is not None:
        bay = layers[structure_index]
        fills = bay.cavity_fills
        deck_contact = bool(fills) and (
            bay.cavity_filled_thickness.inches + 1e-6 >= bay.thickness.inches)
        for position, fill in enumerate(fills):
            material = library.material(fill.material_ref)
            thickness_in = bay.cavity_thickness(fill).inches
            if material is None or material.r_per_inch is None:
                missing.append(fill.material_ref)
                continue
            r_value = material.r_per_inch * thickness_in
            if not material.air_impermeable:
                bay_air_permeable_r += r_value
                continue
            # Only the OUTERMOST fill can be the one in contact with the sheathing; an
            # air-impermeable layer buried behind a batt is insulation, not the deck's
            # condensation control, and crediting it would read a stack inside out.
            if position == len(fills) - 1 and deck_contact:
                bay_air_impermeable_r += r_value
                tightest_class = vapor_retarder_class(
                    _permeance(fill.material_ref, thickness_in, library, missing))

    # Item 5.1.2: rigid board / air-impermeable insulation ABOVE the deck. Everything outboard
    # of the last STRUCTURE layer that is an INSULATION layer of an air-impermeable material.
    above_deck_r = 0.0
    for layer in layers[(structure_index + 1) if structure_index is not None else 0:]:
        if layer.function is not LayerFunction.INSULATION:
            continue
        material = library.material(layer.material_ref)
        if material is None or material.r_per_inch is None:
            missing.append(layer.material_ref)
            continue
        if material.air_impermeable:
            above_deck_r += material.r_per_inch * layer.thickness.inches

    if bay_air_impermeable_r > 0.0:
        item = "5.1.3" if bay_air_permeable_r > 0.0 else "5.1.1"
        governing: float | None = bay_air_impermeable_r
    elif above_deck_r > 0.0:
        item, governing = "5.1.2", above_deck_r
    else:
        item, governing = None, None
    return R806_5_Result(
        item=item, required_r=required, deck_contact_r=governing,
        air_impermeable_class=tightest_class, interior_class_i_layer=interior_class_i,
        missing=tuple(dict.fromkeys(missing)),
    )


def _vented_roof_tags(ctx: CheckContext) -> set[str]:
    """The roofs R806.2 governs: their own eave trim is vented, or a vented soffit runs along
    their edge. The same two reads attic_ventilation makes."""
    from typehaus.model.spatial import Roof
    from typehaus.resolve.roof_vent_paths import vented_soffits_by_roof

    return {tag for tag in vented_soffits_by_roof(ctx.plan, ctx.model) if tag is not None} | {
            element.tag for element in ctx.plan.all_elements()
            if isinstance(element, Roof) and element.eave_trim is not None
            and element.eave_trim.soffit_vented}


@check(Tier.CODE, CHECK_ID)
def unvented_roof_insulation(ctx: CheckContext) -> list[Finding]:
    """R806.5 — an unvented rafter assembly's insulation, placement and vapour retarders."""
    conditioned = {storey.tag for storey in ctx.plan.storeys
                   if _storey_is_conditioned(ctx.plan, storey.tag)}
    vented = _vented_roof_tags(ctx)
    graded: dict[tuple[str, bool], list[str]] = {}
    for roof in ctx.model.roofs:
        if getattr(roof, "storey", None) not in conditioned or roof.tag in vented:
            continue
        graded.setdefault((roof.assembly, rafter_fill_share(ctx.model, roof) > 0.0),
                          []).append(roof.tag)
    if not graded:
        return [_na(CHECK_ID, "no unvented roof bounds conditioned space: the roofs that do are "
                    "vented, so R806.2 governs them", (), CODE)
                if vented else
                _na(CHECK_ID, "no roof bounds conditioned space, so no assembly has an "
                    "interior side for R806.5 to govern", (), CODE)]

    out: list[Finding] = []
    for (assembly_tag, filled), roof_tags in graded.items():
        assembly = ctx.plan.library.resolve_assembly(assembly_tag)
        tags = tuple(roof_tags)
        if assembly is None:
            out.append(_unknown(CHECK_ID, f"roof assembly {assembly_tag!r} does not resolve",
                                tags, CODE))
            continue
        if not filled:  # its insulation lies on the flat ceiling below (resolve/roof_lid)
            assembly = assembly.model_copy(update={"layers": tuple(
                layer.model_copy(update={"cavity": None}) for layer in assembly.layers)})
        result = r806_5_compliance(assembly, ctx.plan.library, climate_zone(ctx.profile))
        out.append(_finding(assembly_tag, tags, result, ctx.profile))
    return out


def _zone_note(result: R806_5_Result, profile: JurisdictionProfile) -> str:
    """The zone's row, with the harsher zone the place also holds beside it."""
    assert profile.climate is not None
    note = f"Table R806.5 zone {profile.climate.zone} = R-{result.required_r:.0f}"
    north = profile.climate.neighbour_zone
    if north not in TABLE_R806_5:
        return note
    other = TABLE_R806_5[north]
    clears = ("also clears" if result.deck_contact_r is not None
              and result.deck_contact_r + 1e-6 >= other else "does NOT clear")
    return f"{note} ({clears} the zone-{north} row, R-{other:.0f})"


def _finding(assembly_tag: str, tags: tuple[str, ...], result: R806_5_Result,
             profile: JurisdictionProfile) -> Finding:
    if result.missing:
        return _unknown(CHECK_ID, f"{assembly_tag}: missing R-value or permeance for "
                        + ", ".join(result.missing), tags, CODE)
    if result.item is None:
        return _fail(CHECK_ID, f"{assembly_tag}: unvented roof with no insulation in any "
                     "R806.5 item-5 arrangement — no air-impermeable insulation above the "
                     "deck (5.1.2) and none against its underside (5.1.1/5.1.3). A vented roof "
                     "says so with Roof.eave_trim.soffit_vented, or a vented EaveSoffit along "
                     "its eave", tags, CODE)
    if result.interior_class_i_layer is not None:
        return _fail(CHECK_ID, f"{assembly_tag}: item 2 — a Class I vapour retarder "
                     f"({result.interior_class_i_layer}) is installed on the ceiling side of "
                     "an unvented assembly, which seals the bay on both faces", tags, CODE)
    assert result.deck_contact_r is not None
    if result.required_r is None:
        return _unknown(CHECK_ID, f"{assembly_tag}: item {result.item} — R-"
                        f"{result.deck_contact_r:.1f} of air-impermeable insulation, and this "
                        "place states no climate zone in Table R806.5 to hold it to", tags, CODE)
    where = ("above the deck" if result.item == "5.1.2"
             else "in direct contact with the sheathing underside")
    if not result.meets_table:
        return _fail(CHECK_ID, f"{assembly_tag}: item {result.item} — R-"
                     f"{result.deck_contact_r:.1f} of air-impermeable insulation {where}, "
                     f"below the {_zone_note(result, profile)}", tags, CODE)
    if result.item != "5.1.2" and result.air_impermeable_class not in {"I", "II"}:
        return _fail(CHECK_ID, f"{assembly_tag}: item 4 — in climate zone "
                     f"{climate_zone(profile)} the air-impermeable insulation "
                     "must itself be a Class II vapour "
                     "retarder; this one is not rated as one", tags, CODE)
    return _pass(CHECK_ID, f"{assembly_tag}: item {result.item} — R-"
                 f"{result.deck_contact_r:.1f} of air-impermeable insulation {where}"
                 + (f", rated Class {result.air_impermeable_class}"
                    if result.air_impermeable_class else "")
                 + f"; {_zone_note(result, profile)}; no ceiling-side Class I retarder (item 2)",
                 CODE)
