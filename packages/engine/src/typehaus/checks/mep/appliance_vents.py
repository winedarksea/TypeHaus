"""A burner's flue and combustion-air pipes against its installation manual (decision #179).

The reading is ``resolve/appliance_vents.py``; the maker's table is the type's
``VentPiping``. A Category IV (condensing) plastic vent is whatever the manufacturer's
instructions say (IFGC 2018 503.4.1, 503.2.3, 503.3.3 item 1, 501.14), so every rule here
is the maker's, prescriptively read. An unread figure is UNKNOWN, never a default.

* ``mep.appliance_vent_reach``: each burner's pipes run port to terminal, a direct-vent unit
  has both, and no pipe names a second appliance.
* ``mep.appliance_vent_length``: per pipe, length at its elbow count and size in the table.
* ``mep.appliance_vent_slope``: the flue rises to its terminal at the maker's slope, no trap.
* ``mep.appliance_vent_material``: the listed materials; the flue's outdoor leg lagged.

No burner and no burner pipe is N/A (an all-electric house). Natural-draft and fan-assisted
units vent in Type B metal, which this does not read: UNKNOWN.
"""

from __future__ import annotations

from typehaus.checks._authoring import failed, not_applicable, passed, unknown
from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import Finding
from typehaus.jurisdictions.books import IMC
from typehaus.quantities import M_PER_FT as _FT
from typehaus.quantities import M_PER_IN as _IN
from typehaus.resolve.appliance_vents import VENT_SYSTEMS, equivalent_elbows, support_count

_REACH = "mep.appliance_vent_reach"
_LENGTH = "mep.appliance_vent_length"
_SLOPE = "mep.appliance_vent_slope"
_MATERIAL = "mep.appliance_vent_material"
_MAKER = "IFGC 2018 503.2.3 / 503.3.3: the manufacturer's instructions"
_PLASTIC = "IFGC 2018 503.4.1 / 503.4.1.1"
_CONDENSATE = "IFGC 2018 503.9; the manufacturer's instructions"
_COMBUSTION = frozenset({"natural_gas", "propane", "oil"})
#: An end this close to a dimensioned port, or to its terminal's body, is on it.
_ON_M = 2 * _IN
#: Within this of a schematic port station an end is UNKNOWN (the station is unread).
_SCHEMATIC_M = 18 * _IN
_LABEL = {"flue": "flue", "combustion_air": "combustion-air pipe"}


def _burners(ctx: CheckContext) -> list[tuple]:
    types = {t.tag: t for t in ctx.plan.library.equipment_types}
    return sorted(((e, types[e.type_ref]) for e in ctx.plan.all_elements()
                   if e.element_kind == "Equipment" and e.type_ref in types
                   and getattr(types[e.type_ref], "fuel", None) in _COMBUSTION),
                  key=lambda pair: pair[0].tag)


def _vents(ctx: CheckContext) -> list:
    return list(getattr(ctx.model, "appliance_vents", []))


def _none_here(ctx: CheckContext, cid: str, code: str) -> list[Finding] | None:
    runs = [r for r in ctx.model.pipe_runs if r.system in VENT_SYSTEMS]
    if not _burners(ctx) and not runs:
        return [not_applicable(cid, "no fuel-burning appliance and no flue or combustion-air "
                                    "pipe is modeled", (), code)]
    return None


def _piping(ctx: CheckContext, appliance_tag: str):
    types = {t.tag: t for t in ctx.plan.library.equipment_types}
    element = next((e for e in ctx.plan.all_elements() if e.tag == appliance_tag), None)
    return getattr(types.get(getattr(element, "type_ref", None) or ""), "vent_piping", None)


def _ft(value_m: float) -> str:
    return f"{value_m / _FT:.1f} ft"


@check(Tier.CODE, _REACH, requires=IMC)
def appliance_vent_reach(ctx: CheckContext) -> list[Finding]:
    none = _none_here(ctx, _REACH, _MAKER)
    if none:
        return none
    out: list[Finding] = []
    vents = _vents(ctx)
    by_key = {(v.appliance_tag, v.system): v for v in vents}
    burners = _burners(ctx)
    for element, kind in burners:
        venting = getattr(kind, "venting", None)
        if venting in ("natural_draft", "fan_assisted"):
            out.append(unknown(_REACH, f"{element.tag} vents {venting.replace('_', '-')} "
                                       "(Type B metal), which this rule does not read",
                               (element.tag,), _MAKER))
            continue
        if venting is None:
            out.append(unknown(_REACH, f"{element.tag}: {kind.tag} states no venting "
                                       "category", (element.tag,), _MAKER))
            continue
        wanted = ("flue", "combustion_air") if venting == "direct_vent" else ("flue",)
        for system in wanted:
            if (element.tag, system) not in by_key:
                out.append(failed(_REACH, f"{element.tag} ({venting.replace('_', ' ')}) has no "
                                          f"{_LABEL[system]}: no {system} PipeRun serves it",
                                  (element.tag,), _MAKER,
                                  fix=f"author a PipeRun(system=PipeSystem.{system.upper()}, "
                                      f"serves=(\"{element.tag}\",)) from its port to its "
                                      "terminal"))
    for vent in vents:
        out.extend(_reach_one(vent))
    return out


def _reach_one(vent) -> list[Finding]:
    label = _LABEL[vent.system]
    tags = (vent.appliance_tag, *vent.runs)
    if vent.shared_with:
        return [failed(_REACH, f"{vent.appliance_tag}'s {label} also serves "
                               f"{', '.join(vent.shared_with)}: a common vent (Goodman "
                               "IOG-2029A p.12: \"Never common vent this appliance\")",
                       tags, _MAKER, fix="give each appliance its own pipe and terminal")]
    out: list[Finding] = []
    if vent.loose_runs:
        out.append(failed(_REACH, f"{vent.appliance_tag}'s {label}: "
                                  f"{', '.join(vent.loose_runs)} do not join the pipe from "
                                  "its port", (*tags, *vent.loose_runs), _MAKER))
    if vent.port_offset_m is None:
        out.append(unknown(_REACH, f"{vent.appliance_tag}'s type declares no {vent.system} "
                                   "port to start the pipe on", tags, _MAKER))
    elif vent.port_offset_m > (_ON_M if vent.port_exact else _SCHEMATIC_M):
        out.append(failed(_REACH, f"{vent.runs[0]} starts {vent.port_offset_m / _IN:.1f}\" "
                                  f"off {vent.appliance_tag}'s {vent.system} port",
                          tags, _MAKER))
    elif not vent.port_exact:
        out.append(unknown(_REACH, f"{vent.runs[0]} starts within "
                                   f"{_SCHEMATIC_M / _IN:.0f}\" of a schematic port station; "
                                   "confirm it on the delivered unit", tags, _MAKER))
    if vent.terminal_tag is None:
        out.append(failed(_REACH, f"{vent.appliance_tag}'s {label} ends at no VENT_TERMINAL "
                                  "naming it", tags, _MAKER))
    elif vent.terminal_offset_m > _ON_M:
        out.append(failed(_REACH, f"{vent.runs[-1]} ends {vent.terminal_offset_m / _IN:.1f}\" "
                                  f"short of {vent.terminal_tag}",
                          (*tags, vent.terminal_tag), _MAKER))
    if not out:
        out.append(passed(_REACH, f"{vent.appliance_tag}'s {label} runs from its port to "
                                  f"{vent.terminal_tag} ({', '.join(vent.runs)})",
                          (*tags, vent.terminal_tag), _MAKER))
    return out


@check(Tier.CODE, _LENGTH, requires=IMC)
def appliance_vent_length(ctx: CheckContext) -> list[Finding]:
    none = _none_here(ctx, _LENGTH, _MAKER)
    if none:
        return none
    out: list[Finding] = []
    for vent in _vents(ctx):
        out.extend(_length_one(vent, _piping(ctx, vent.appliance_tag)))
    if not out:
        out.append(unknown(_LENGTH, "no burner pipe resolves to grade", (), _MAKER))
    return out


def _length_one(vent, piping) -> list[Finding]:
    tags = (vent.appliance_tag, *vent.runs)
    label = f"{vent.appliance_tag}'s {_LABEL[vent.system]}"
    size = f"{vent.diameter_m / _IN:g}\""
    if piping is None:
        return [unknown(_LENGTH, f"{label}: the manual's piping table is not read", tags,
                        _MAKER)]
    row = piping.length_row(vent.diameter_m)
    if row is None:
        return [unknown(_LENGTH, f"{label}: no {size} row read ({piping.source})", tags,
                        _MAKER)]
    elbows = equivalent_elbows(vent, piping.pair_of_45s_is_one_90)
    cite = f" ({piping.source})"
    out: list[Finding] = []
    if piping.min_elbows is not None and elbows < piping.min_elbows:
        out.append(failed(_LENGTH, f"{label}: {elbows} elbow(s), the maker's minimum is "
                                   f"{piping.min_elbows}{cite}", tags, _MAKER))
    if row.max_by_elbows:
        if elbows > len(row.max_by_elbows):
            return [*out, failed(_LENGTH, f"{label}: {elbows} elbows, past the table's "
                                          f"{len(row.max_by_elbows)}{cite}", tags, _MAKER)]
        limit = row.max_by_elbows[max(elbows, 1) - 1]
        if limit is None:
            return [*out, failed(_LENGTH, f"{label}: {size} at {elbows} elbows is N/A in the "
                                          f"table{cite}", tags, _MAKER)]
        length, basis = vent.developed_m, f"{elbows} elbow(s)"
    elif row.max_equivalent is not None and row.elbow_equivalent is not None:
        limit = row.max_equivalent
        length = vent.developed_m + elbows * row.elbow_equivalent.meters
        basis = f"equivalent, {elbows} elbow(s) at {_ft(row.elbow_equivalent.meters)}"
    else:
        return [*out, unknown(_LENGTH, f"{label}: the {size} row states no limit{cite}", tags,
                              _MAKER)]
    if length > limit.meters + 1e-6:
        out.append(failed(_LENGTH, f"{label}: {_ft(length)} ({basis}) over the {size} "
                                   f"limit of {_ft(limit.meters)}{cite}", tags, _MAKER,
                          fix="shorten the pipe, drop an elbow or go up a size"))
    if row.min_equivalent is not None and length < row.min_equivalent.meters - 1e-6:
        out.append(failed(_LENGTH, f"{label}: {_ft(length)} under the maker's minimum "
                                   f"{_ft(row.min_equivalent.meters)}{cite}", tags, _MAKER))
    if not out:
        out.append(passed(_LENGTH, f"{label}: {_ft(length)} {size} ({basis}) within "
                                   f"{_ft(limit.meters)}", tags, _MAKER))
    return out


@check(Tier.CODE, _SLOPE, requires=IMC)
def appliance_vent_slope(ctx: CheckContext) -> list[Finding]:
    none = _none_here(ctx, _SLOPE, _CONDENSATE)
    if none:
        return none
    out: list[Finding] = []
    for vent in (v for v in _vents(ctx) if v.system == "flue"):
        tags = (vent.appliance_tag, *vent.runs)
        label = f"{vent.appliance_tag}'s flue"
        if vent.low_points:
            where = ", ".join(f"({p[0] / _FT:.1f}', {p[1] / _FT:.1f}', {p[2] / _FT:.2f}')"
                              for p in vent.low_points[:3])
            out.append(failed(_SLOPE, f"{label} holds a low point at {where}: condensate "
                                      "pools there", tags, _CONDENSATE))
        piping = _piping(ctx, vent.appliance_tag)
        need = getattr(piping, "min_slope_in_per_ft", None)
        if vent.min_slope_in_per_ft is None:
            if not vent.low_points:
                out.append(passed(_SLOPE, f"{label} has no level leg: it only rises",
                                  tags, _CONDENSATE))
        elif need is None:
            out.append(unknown(_SLOPE, f"{label}: the manual's minimum slope is not read",
                               tags, _CONDENSATE))
        elif vent.min_slope_in_per_ft < need - 1e-3:
            out.append(failed(_SLOPE, f"{label} rises {vent.min_slope_in_per_ft:.2f}\"/ft on "
                                      f"its flattest leg; the maker wants {need:g}\"/ft back "
                                      f"to the appliance ({piping.source})", tags, _CONDENSATE,
                              fix="pitch the level legs up toward the terminal"))
        elif not vent.low_points:
            out.append(passed(_SLOPE, f"{label} rises at least "
                                      f"{vent.min_slope_in_per_ft:.2f}\"/ft (>= {need:g})",
                              tags, _CONDENSATE))
    if not out:
        out.append(unknown(_SLOPE, "no burner flue resolves to grade", (), _CONDENSATE))
    return out


@check(Tier.CODE, _MATERIAL, requires=IMC)
def appliance_vent_material(ctx: CheckContext) -> list[Finding]:
    none = _none_here(ctx, _MATERIAL, _PLASTIC)
    if none:
        return none
    out: list[Finding] = []
    for vent in _vents(ctx):
        tags = (vent.appliance_tag, *vent.runs)
        label = f"{vent.appliance_tag}'s {_LABEL[vent.system]}"
        piping = _piping(ctx, vent.appliance_tag)
        if piping is None or not piping.materials:
            out.append(unknown(_MATERIAL, f"{label}: the manual's pipe materials are not read",
                               tags, _PLASTIC))
            continue
        start = len(out)
        bad = sorted({f"{run}: {m or 'unstated'}" for run, m in zip(vent.runs, vent.materials,
                                                                    strict=True)
                      if (m or "").lower() not in piping.materials})
        if bad:
            out.append(failed(_MATERIAL, f"{label}: {', '.join(bad)}, not among the maker's "
                                         f"{', '.join(piping.materials)} ({piping.source})",
                              tags, _PLASTIC))
        lag = piping.outdoor_insulation
        if vent.system == "flue" and vent.outdoor_m > 0:
            if lag is None:
                out.append(unknown(_MATERIAL, f"{label}: the manual's outdoor insulation is not "
                                              "read", tags, _PLASTIC))
            for run, length, have in vent.outdoor_lagging_m if lag is not None else ():
                out.append(failed(_MATERIAL, f"{run}: {_ft(length)} outdoors with "
                                             f"{(have or 0) / _IN:g}\" of lagging; the maker "
                                             f"wants {lag.meters / _IN:g}\" closed-cell foam",
                                  tags, _PLASTIC))
        if len(out) == start:
            spacing = piping.support_spacing.meters if piping.support_spacing else None
            hangers = support_count(vent, spacing)
            made = ", ".join(sorted({m for m in vent.materials if m}))
            out.append(passed(_MATERIAL, f"{label}: {made}, {_ft(vent.outdoor_m)} outdoors"
                                         + (f", {hangers} support(s) at {_ft(spacing)}"
                                            if hangers is not None else ""), tags, _PLASTIC))
    if not out:
        out.append(unknown(_MATERIAL, "no burner pipe resolves to grade", (), _PLASTIC))
    return out
