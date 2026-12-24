"""S-102's notes and open items: loads, drift, diaphragm fastening, and what is not settled."""

from __future__ import annotations

from collections.abc import Sequence

from typehaus.emit.draw.diaphragm_notes import diaphragm_framing_notes
from typehaus.emit.draw.issue_status import truss_design_item
from typehaus.emit.draw.model_memo import memo
from typehaus.emit.draw.open_items import OpenItem
from typehaus.emit.draw.roof_framing_level import (
    TRUSS,
    VALLEY_PLATE,
    RoofFrame,
    member_kind,
    roof_framing_spec,
    roof_sheet,
)
from typehaus.emit.draw.roof_framing_schedule import (
    bears_on,
    ridge_cover_words,
    rise_in_12,
)
from typehaus.emit.draw.site_metrics import SF_PER_M2
from typehaus.emit.draw.structural_common import (
    drifted_design_snow_psf,
    feet_inches,
    roof_snow_drift,
    truss_heel_note,
)
from typehaus.emit.draw.typography import level_feet_inches
from typehaus.emit.draw.view_index import view_index
from typehaus.emit.draw.view_titles import roof_name, storey_name
from typehaus.findings import Finding, Result, Severity
from typehaus.quantities import M_PER_FT, M_PER_IN
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_intersection import dormers
from typehaus.resolve.roof_snow import SNOW_CT_HEATED, flat_roof_snow_psf, roof_snow_thermal_factor
from typehaus.wind import wind_basis


def submittal_rule() -> str:
    """The rule a later truss submittal waits on, in brackets after a space; "" for none."""
    from typehaus.checks.code.mn_residential.profile import DEFAULT_PROFILE_NAME, get_profile

    rule = get_profile(DEFAULT_PROFILE_NAME).deferral_rule
    return f" ({rule})" if rule else ""



def roof_framing_notes(model: ResolvedModel, frame: RoofFrame,
                       preferences: object = None) -> list[str]:
    notes = [_roof_note(model, frame, roof) for roof in frame.roofs]
    notes += [text for roof in frame.roofs if (text := _span_note(model, frame, roof))]
    notes += [text for d in dormers(model.plan) if d.framing == "overframed"
              for roof in frame.roofs if roof.tag == d.roof
              for text in _overframe_notes(model, frame, roof, d.host_roof)]
    notes += _snow_notes(model, frame, preferences)
    if (wind := wind_note(model)) is not None:
        notes.append(wind)
    notes += diaphragm_framing_notes(model, frame)
    notes += [text for roof in frame.roofs if (text := ridge_cover_words(model, roof))]
    trussed = any(m.category == TRUSS for roof in frame.roofs for m in roof.members)
    if trussed:
        notes.append("Do not cut, notch, drill or alter a truss without the truss designer's "
                     "written approval.")
    index = view_index(model)
    if bracing := index.series("bracing"):
        notes.append(f"Braced wall lines, panels and hold-downs are on {bracing}.")
    if trussed and (where := index.cite("notes.structural")):
        notes.append(f"{where} gives the loads and reactions the trusses are ordered for.")
    register = index.cite("schedule.engineering")
    notes.append("This sheet is not an engineered design."
                 + (f" {register} lists what needs an engineer." if register else ""))
    return notes


def _rafter_marks(frame: RoofFrame, roof: ResolvedRoof) -> str:
    return " and ".join(dict.fromkeys(frame.marks[roof.tag, m.child_key] for m in roof.members
                                      if member_kind(m) == "rafter"))


def _span_note(model: ResolvedModel, frame: RoofFrame, roof: ResolvedRoof) -> str | None:
    """The table row the rafters stand on, beside the span it is read for."""
    from typehaus.checks.structural.snow import rafter_table_read

    if (read := rafter_table_read(model.plan, roof)) is None:
        return None
    span, row = read
    return (f"{_rafter_marks(frame, roof)}: longest level span {feet_inches(span * M_PER_FT)}. "
            f"Span table row: {row}.")


def _overframe_notes(model: ResolvedModel, frame: RoofFrame, roof: ResolvedRoof,
                     host: str) -> list[str]:
    """How a dormer built on another roof's deck lands there."""
    below = roof_name(model, host).lower()
    plates = dict.fromkeys(frame.marks[roof.tag, m.child_key] for m in roof.members
                           if member_kind(m) == VALLEY_PLATE)
    notes = [f"The walls and valleys stand on the {below}'s deck. Its framing runs under them "
             "uncut." + (f" Lay {' and '.join(plates)} flat on the deck along each valley; the "
                         "rafters behind the walls land on it." if plates else "")]
    if sheet := roof_sheet(model, host):
        notes.append(f"{sheet} sets out these walls on the {below} framing.")
    return notes


def _roof_note(model: ResolvedModel, frame: RoofFrame, roof: ResolvedRoof) -> str:
    words = [f"{roof_name(model, roof.tag)}: {roof.form}"]
    if (rise := rise_in_12(roof)) is not None:
        words.append(f"slope {rise:g}:12" if abs(rise - round(rise)) > 0.05
                     else f"slope {round(rise)}:12")
    spec = roof_framing_spec(model, roof)
    trussed = any(m.category == TRUSS for m in roof.members)
    if trussed and spec is not None and (heel := truss_heel_note(spec)):
        words.append(heel.lower())
    on = bears_on(model, frame, roof)
    text = ", ".join(words) + "."
    if roof.bearing_z_m is not None:
        text += (f" {'Trusses' if trussed else 'Rafters'} bear"
                 + (f" on {on}" if on else "")
                 + f" at elevation {level_feet_inches(roof.bearing_z_m / M_PER_IN)}"
                 f", measured from {_datum(model)}.")
    return text + f" Roof deck area {roof.surface_area_m2 * SF_PER_M2:,.0f} sq ft."


def _datum(model: ResolvedModel) -> str:
    zero = next((s.tag for s in model.plan.storeys if abs(s.elevation.meters) < 1e-6), None)
    return f"the {storey_name(zero).lower()} level" if zero else "the project datum"


def _snow_notes(model: ResolvedModel, frame: RoofFrame, preferences: object) -> list[str]:
    """Ground and flat-roof snow at Ce = Is = 1.0 with each roof's own Ct, then the drift."""
    ground = model.plan.project.site.ground_snow_load_psf
    if ground is None:
        return []
    groups: dict[tuple, list[str]] = {}
    for roof in frame.roofs:
        c_t = roof_snow_thermal_factor(model, roof)
        groups.setdefault((flat_roof_snow_psf(ground, c_t), c_t), []).append(
            roof_name(model, roof.tag).lower())
    flat = "; ".join(f"{psf:.0f} psf on the {' and '.join(names)} (Ct {c_t:.1f}, "
                     f"{'heated' if c_t == SNOW_CT_HEATED else 'unheated'})"
                     for (psf, c_t), names in groups.items())
    drifts = [text for roof in frame.roofs
              if (text := _drift_note(model, frame, roof, preferences))]
    rest = "Sliding and unbalanced" if drifts else "Drifting, sliding and unbalanced"
    return [f"Snow: ground {ground:.0f} psf. Flat-roof {flat}. Exposure and importance factors "
            f"are 1.0. {rest} snow are not worked out on this sheet.", *drifts]


def _drift_note(model: ResolvedModel, frame: RoofFrame, roof: ResolvedRoof,
                preferences: object) -> str | None:
    from typehaus.resolve.step_drift import drift_on

    drift = roof_snow_drift(model, roof, preferences)
    trussed = any(m.category == TRUSS for m in roof.members)
    table = " The truss schedule gives the snow on each truss." if trussed else ""
    if drift is not None:
        if not drift.whole:
            if any(r.tag == drift.source for r in frame.roofs):
                return None  # the source roof's note covers both
            return (f"The snow drift on the {roof_name(model, drift.source).lower()} runs on "
                    f"into this roof.{table}")
        on = bears_on(model, frame, roof)
        return (f"Snow drifts against the taller wall beside the "
                f"{roof_name(model, roof.tag).lower()} (ASCE 7-16, Section 7.7), over the dashed "
                f"zone.{table} {on} and the posts under them are designed for "
                f"{drifted_design_snow_psf(preferences):.1f} psf, the average over the roof. Do "
                "not use that average for a truss.")
    if (step := drift_on(model, roof.tag)) is None:
        return None
    return (f"Snow drifts on the {roof_name(model, roof.tag).lower()} against the "
            f"{roof_name(model, step.upper).lower() if model.plan.by_tag(step.upper) else 'wall'}"
            f" (ASCE 7-16, Section 7.7.1, {step.case}): {step.peak_psf:.1f} psf at the wall, "
            f"falling to zero {step.width_ft:.1f} ft out, added to the flat-roof snow.{table}")


def wind_note(model: ResolvedModel) -> str | None:
    """The basis only: a roof pressure takes a zone map nothing here works out."""
    basis = wind_basis(model.plan.project.site)
    if basis is None:
        return None
    return (f"Wind: ultimate design speed {basis.speed_mph:.0f} mph (3-second gust), Exposure "
            f"{basis.exposure}, Risk Category {basis.risk_category}, topographic factor 1.0.")


def roof_framing_findings(model: ResolvedModel, roof: ResolvedRoof) -> list[Finding]:
    """What a roof framing plan needs that the model does not carry."""
    site = model.plan.project.site
    basis = wind_basis(site)

    def gap(key: str, message: str, hint: str = "") -> Finding:
        return Finding(severity=Severity.WARN, check_id=f"sheet.roof_framing.{key}",
                       message=message, element_tags=(roof.tag,), result=Result.UNKNOWN,
                       fix_hint=hint or None)

    snow = site.ground_snow_load_psf is not None
    if not snow or basis is None:
        lacking = " or ".join([*(["ground snow load"] if not snow else []),
                               *(["design wind speed"] if basis is None else [])])
        findings = [gap("design_loads", f"the site states no {lacking}",
                        "add it to the site record")]
    else:
        # A wind basis is a speed: nothing in this emitter turns it into zone pressures.
        findings = [gap("design_loads", "the site states a design wind speed; no roof wind "
                        "pressure by zone is worked out for this roof",
                        "carry the zone pressures from an engineer's calculation")]
    if not _has_uplift_connector(model, roof):
        findings.append(gap(
            "uplift_restraint", "no uplift tie is modelled at this roof's bearings",
            "declare the roof's bearing_refs, or author the hurricane ties"))
    if roof_framing_spec(model, roof) is None:
        findings.append(gap("spacing_unknown", "the roof assembly states no framing member or "
                            "spacing"))
    return findings


def _has_uplift_connector(model: ResolvedModel, roof: ResolvedRoof) -> bool:
    """Authored by hand or derived: ``typehaus.joints`` answers for the bill, the checks and
    this sheet alike."""
    member_keys = {member.child_key for member in roof.members} | {roof.tag}
    if any(set(c.connects) & member_keys for c in model.plan.elements_of_kind("Connector")
           if c.kind.value not in ("snow_guard", "standing_seam_clamp", "pipe_strap")):
        return True
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.bearing import bearing_connections

    return roof.tag in memo(model, "tied assemblies", lambda: {
        connection.assembly_tag for connection in bearing_connections(
            model, DEFAULT_HARDWARE_TAKEOFF_CONFIG.uplift)})


def roof_open_items(model: ResolvedModel, frame: RoofFrame) -> list[OpenItem]:
    """The gaps above in plain words, and the truss drawings nobody has yet."""
    raised: dict[str, list[Finding]] = {}
    for roof in frame.roofs:
        for finding in roof_framing_findings(model, roof):
            raised.setdefault(finding.check_id.rsplit(".", 1)[-1], []).append(finding)
    items = []
    if marks := _unsupplied(model, frame):
        items.append(truss_design_item())
    if found := raised.get("design_loads"):
        stated = "no roof wind pressure" in found[0].message
        items.append(OpenItem(
            "Roof wind pressures by zone are not worked out. Confirm the "
            "framing and its ties for them." if stated else
            f"Design loads: {found[0].message}.",
            ("Engineer or truss supplier" if marks else "Engineer") if stated else "Designer"))
    for key, words in (("uplift_restraint", "no uplift tie is specified where it bears."),
                       ("spacing_unknown", "the member size and spacing are not stated.")):
        if found := raised.get(key):
            names = " and ".join(roof_name(model, f.element_tags[0]) for f in found)
            items.append(OpenItem(f"{names}: {words}", "Designer, before framing"))
    items += [OpenItem(f"{marks}: no span table row covers these rafters.",
                       "Joist supplier or engineer", key=f"rafter_span.{roof.tag}")
              for roof in frame.roofs if (marks := _rafter_marks(frame, roof))
              and _span_note(model, frame, roof) is None]
    items += _heel_items(model, frame)
    for roof in frame.roofs:
        rows = getattr(model.plan.by_tag(roof.tag), "specified_reactions", None) or ()
        if _unsupplied(model, frame, roof.tag) and not (rows and all(
                r.design_uplift_lb is not None and r.capacity_lb is not None
                and r.design_uplift_lb <= r.capacity_lb for r in rows)):
            items.append(OpenItem(
                f"{roof_name(model, roof.tag)}: the heel ties are not shown to carry the truss "
                "uplift.", "Engineer or truss supplier", key=uplift_key(roof.tag)))
    return items


def uplift_key(roof_tag: str) -> str:
    return f"uplift.{roof_tag}"


def _unsupplied(model: ResolvedModel, frame: RoofFrame, only: str = "") -> str:
    marks = [frame.marks[r.tag, m.child_key] for r in frame.roofs for m in r.members
             if m.category == TRUSS and only in ("", r.tag)
             and not getattr(model.plan.by_tag(r.tag), "published_reactions", ())]
    return mark_range(marks)


def mark_range(marks: Sequence[str]) -> str:
    """``T1 to T7`` for a run of marks, ``T1, T3`` otherwise."""
    numbers = sorted({int(m.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")) for m in marks})
    if not numbers:
        return ""
    prefix = marks[0].rstrip("0123456789")
    if len(numbers) > 2 and numbers[-1] - numbers[0] == len(numbers) - 1:
        return f"{prefix}{numbers[0]} to {prefix}{numbers[-1]}"
    return ", ".join(f"{prefix}{n}" for n in numbers)


def _heel_items(model: ResolvedModel, frame: RoofFrame) -> list[OpenItem]:
    """A heel tie that holds only if every one of its truss nails lands."""
    from typehaus.emit.draw.hardware_marks import hardware_items

    ties = {item.part: item.mark for item in hardware_items(model)}
    out = []
    for roof in frame.roofs:
        rows = getattr(model.plan.by_tag(roof.tag), "specified_reactions", None) or ()
        short = [r for r in rows if r.design_uplift_lb and r.reduced_capacity_lb
                 and r.design_uplift_lb > r.reduced_capacity_lb]
        if not short:
            continue
        marks = mark_range([frame.marks[roof.tag, m.child_key] for m in roof.members
                            if m.category == TRUSS])
        tie = ties.get(short[0].connector or "", short[0].connector or "Heel tie")
        out.append(OpenItem(
            f"{tie} at {marks}: this tie carries the {short[0].design_uplift_lb:,.0f} lb uplift "
            "only with every truss nail in solid heel wood. Confirm the heel on the truss "
            "drawings.", "Truss supplier, before ordering"))
    return out
