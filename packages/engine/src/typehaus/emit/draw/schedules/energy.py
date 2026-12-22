"""G-004 and G-005 — the two energy sheets a Minnesota plan check actually asks for.

**G-004 is compliance**: which path the house is taking, the prescriptive table it is
taking it by, the window-to-wall ratio, and the blower-door target with the tested number
beside it. **G-005 is ventilation and the certificate**: MN 1322 R403.5's whole-house
worksheet, R303.3's local exhaust per bathroom, the equipment that serves both, the block
load, and the Energy Code Compliance Certificate that gets posted at the panel.

Every number is read from one of the two pure summaries the checks grade against —
``mn_energy.air_leakage_summary`` and ``whole_house_ventilation.whole_house_summary`` —
so a sheet can never state a rate the finding beside it disagrees with. What the model does
not carry prints ``NOT MODELLED`` or a ruled blank line, never a default: a certificate
posted at a panel is a statement somebody is answerable for.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable
from typehaus.emit.draw.schedules.paged_tables import write_tables
from typehaus.emit.draw.view_index import view_index
from typehaus.resolve.model import ResolvedModel

if TYPE_CHECKING:  # pragma: no cover — annotations only
    from typehaus.checks.registry import Preferences

_SF_PER_M2 = 10.763910416709722

#: What a value the model does not carry prints as. One string, so a reader learns it once.
NOT_MODELLED = "NOT MODELLED"

#: Compliance path. This engine grades the prescriptive tables of MN 1322 / IRC N1102.1.2
#: and nothing else — there is no ResCheck total-UA trade-off and no performance model
#: behind it, so the sheet names the path it really took rather than the one it might have.
_COMPLIANCE_PATH = ("PRESCRIPTIVE — MN 1322 (IRC N1102.1.2), CLIMATE ZONE 6. "
                    "No total-UA trade-off and no performance path is claimed.")


def _envelope_rows(model: ResolvedModel) -> list:
    """The graded envelope, less the catalog windows and doors nobody placed."""
    from typehaus.checks.code.mn_energy import evaluate_envelope

    placed = {opening.type_ref for opening in model.openings}
    return [row for row in evaluate_envelope(model, model.plan)
            if row.role not in ("window", "door") or row.component in placed]


def energy_blocks(model: ResolvedModel,
                  preferences: Preferences | None = None) -> list[ScheduleBlock]:
    """G-004 — compliance path, the prescriptive envelope, WWR, and air leakage."""
    from typehaus.checks.building_science.wwr import wwr_summary
    from typehaus.checks.code.mn_energy import air_leakage_summary
    from typehaus.checks.registry import Preferences

    prefs = preferences if preferences is not None else Preferences()
    rows = _envelope_rows(model)
    unknown = sum(1 for row in rows if row.verdict == "unknown")
    failing = sum(1 for row in rows if row.verdict == "fail")
    return [
        NoteBlock("COMPLIANCE PATH", (
            _COMPLIANCE_PATH,
            f"{len(rows)} envelope components evaluated: {failing} FAIL, {unknown} UNKNOWN. "
            "An UNKNOWN row is a component this model cannot grade, not a component that "
            "complies."), numbered=False),
        ScheduleTable("PRESCRIPTIVE ENVELOPE — MN 1322, CLIMATE ZONE 6",
                      ("Component", "Use", "Required", "Provided", "Verdict"),
                      [(r.component, r.role, r.required, r.provided, r.verdict.upper())
                       for r in rows]),
        ScheduleTable("GLAZING RATIO — ABOVE-GRADE THERMAL ENVELOPE",
                      ("Facade", "Glazing", "Envelope wall", "Glazing / wall"),
                      _glazing_rows(wwr_summary(model)), notes=_GLAZING_NOTES),
        ScheduleTable("ENVELOPE AIR LEAKAGE — N1102.4.1.2", ("Item", "Value"),
                      _air_leakage_rows(air_leakage_summary(prefs)),
                      notes=(_air_leakage_note(model),)),
    ]


def _write_energy_sheet(pdf, model: ResolvedModel, number: str, name: str,
                        preferences: Preferences | None = None, *, page: int = 0) -> None:
    write_tables(pdf, model, number, name, energy_blocks(model, preferences), page)


_GLAZING_NOTES = (
    "Envelope wall: gross area above grade of the exterior walls around heated space, openings "
    "included. Unheated garage walls and buried foundation are not counted.",
    "Glazing: windows and glazed doors at full unit size.")


def _glazing_rows(wwr) -> list[tuple[str, str, str, str]]:
    rows = [(item.facade, item.glazing_area_m2, item.gross_wall_area_m2, item.ratio)
            for item in wwr["per_facade"]]
    rows.insert(0, ("OVERALL", sum(r[1] for r in rows), sum(r[2] for r in rows),
                    wwr["overall"]))
    return [(name, f"{glass * _SF_PER_M2:,.0f} sf", f"{wall * _SF_PER_M2:,.0f} sf",
             f"{ratio:.1%}") for name, glass, wall, ratio in rows]


#: The standing air-leakage note. The test is a *field* act, so the sheet says who does it
#: and where the result goes rather than treating the authored number as the end of it.
def _air_leakage_note(model: ResolvedModel) -> str:
    where = view_index(model).cite("general.ventilation")
    return ("A blower-door test is required. The test is performed by a certified third party at "
            "rough-in or at final, and the report goes to the authority having jurisdiction before "
            "the final inspection. The tested result is entered on the certificate"
            + (f" on {where}." if where else "."))


def _air_leakage_rows(leakage) -> list[tuple[str, str]]:
    tested = (f"{leakage.ach50:g} ACH50" if leakage.ach50 is not None
              else "NOT TESTED — see the note below")
    rows = [("REQUIRED", f"{leakage.max_ach50:g} ACH50 at 50 Pa"),
            ("MODEL STATES", tested),
            ("VERDICT", leakage.result.value.upper())]
    if leakage.cfm50 is not None:
        rows.insert(2, ("CFM50", f"{leakage.cfm50:g}"))
    return rows


# --- G-005 ------------------------------------------------------------------------------


def ventilation_blocks(model: ResolvedModel,
                       preferences: Preferences | None = None) -> list[ScheduleBlock]:
    """G-005 — ventilation, the equipment that provides it, and the MN certificate.

    MN 1322 R401.3 wants a permanent record posted at the electrical panel. It is printed with
    its blanks ruled — the tested ACH50 and the installer's signature are field acts, and an
    engine that filled them in would be forging them.
    """
    from typehaus.checks.code.mn_energy import air_leakage_summary
    from typehaus.checks.code.mn_residential.whole_house_ventilation import whole_house_summary
    from typehaus.checks.registry import Preferences

    prefs = preferences if preferences is not None else Preferences()
    vent = whole_house_summary(model, model.plan)
    return [
        ScheduleTable("ENERGY CODE COMPLIANCE CERTIFICATE — TO BE POSTED AT THE PANEL",
                      ("Field", "Value"),
                      [*_certificate_rows(model, vent, air_leakage_summary(prefs)),
                       *_CERTIFICATE_BLANKS],
                      notes=(f"RADON CONTROL PER MN 1303.2400{_radon_sheet(model)}.",)),
        ScheduleTable("WHOLE-HOUSE VENTILATION — MN 1322 R403.5", ("Item", "Value", "Basis"),
                      _whole_house_rows(vent)),
        ScheduleTable("LOCAL EXHAUST — R303.3 / M1507.3", ("Room", "Verdict", "Rate"),
                      _local_exhaust_rows(model, prefs)),
        ScheduleTable("MECHANICAL EQUIPMENT AND RATED EFFICIENCIES",
                      ("Tag", "Kind", "Type", "Heating Btu/h", "Cooling Btu/h", "Efficiency"),
                      _equipment_rows(model)),
        _block_load_table(model, prefs),
    ]


def _write_ventilation_sheet(pdf, model: ResolvedModel, number: str, name: str,
                             preferences: Preferences | None = None, *, page: int = 0) -> None:
    write_tables(pdf, model, number, name, ventilation_blocks(model, preferences), page)


def _block_load_table(model: ResolvedModel, prefs: Preferences) -> ScheduleTable:
    """The block load, its unknown inputs and the terms it does not carry told apart: the
    first are gaps a reader could close, the second are not."""
    from typehaus.energy import estimate_block_load

    load = estimate_block_load(model, prefs)
    hour = "" if load.solar_peak_hour is None else f" at solar {load.solar_peak_hour:.1f}h"
    shr = load.sensible_heat_ratio
    rows = [(c.kind, f"{c.area_ft2:,.0f}", f"{c.ua_btu_per_hour_f:,.1f}")
            for c in load.components]
    # The air and cooling terms are not UA against an area: rows of their own.
    rows += [
        ("infiltration", "", f"{load.infiltration_btu_per_hour:,.0f} BTU/h"),
        ("ventilation air", "", f"{load.ventilation_btu_per_hour:,.0f} BTU/h"),
        ("TOTAL HEATING", "", f"{load.heating_load_btu_per_hour:,.0f} BTU/h"),
        ("glass solar (daily avg)", "", f"{load.solar_btu_per_hour:,.0f} BTU/h (peak "
                                        f"{load.solar_peak_btu_per_hour:,.0f}{hour})"),
        ("AED excursion", "", f"{load.solar_excursion_btu_per_hour:,.0f} BTU/h"),
        ("internal gains", "", f"{load.internal_sensible_btu_per_hour:,.0f} BTU/h"),
        ("TOTAL COOLING (sensible)", "", f"{load.cooling_load_btu_per_hour:,.0f} BTU/h"),
        ("latent / SHR", "", f"{load.latent_btu_per_hour:,.0f} BTU/h"
                             + (f" · SHR {shr:.2f}" if shr is not None else "")),
        ("TOTAL COOLING (with latent)", "", f"{load.cooling_tons:.1f} tons"),
    ]
    notes = ["NOT A MANUAL J — a transparent block-load estimate only."]
    if load.unknown_inputs:
        notes.append("Unknown inputs: " + ", ".join(load.unknown_inputs))
    if load.cooling_caveats:
        notes.append("Terms not carried: " + " ".join(load.cooling_caveats))
    return ScheduleTable("BLOCK LOAD — NOT A MANUAL J",
                         ("Component", "Area (sf)", "UA (Btu/h·F) / total"), rows, notes=notes)


def _whole_house_rows(vent) -> list[tuple[str, str, str]]:
    """R403.5's two rates against what the modelled equipment provides."""
    if vent is None:
        return [("CONDITIONED AREA", NOT_MODELLED,
                 "no conditioned room area resolves, so no rate can be stated")]
    provided = (f"{vent.provided_cfm:.0f} cfm" if vent.provided_cfm is not None
                else NOT_MODELLED)
    rows = [
        ("CONDITIONED FLOOR AREA", f"{vent.conditioned_area_ft2:,.0f} sf",
         "to the structural face; stair wells deducted on the storey above"),
        ("BEDROOMS", f"{vent.bedrooms}", "bedroom-occupancy rooms"),
        ("TOTAL RATE (TVR)", f"{vent.total_rate_cfm:.0f} cfm",
         "0.02 cfm/sf + 15 cfm x (bedrooms + 1)"),
        ("CONTINUOUS RATE (CVR)", f"{vent.continuous_rate_cfm:.0f} cfm",
         "at least 50% of TVR, never under 40 cfm"),
        ("PROVIDED", provided, ", ".join(vent.unit_tags) or NOT_MODELLED),
    ]
    if vent.delivered_cfm is not None:
        rows.append(("DELIVERED", f"{vent.delivered_cfm:.1f} cfm",
                     f"fan curve at {vent.delivered_static_in_wg:.3f} in. w.g."))
    if vent.reason:
        rows.append(("GAP", "", vent.reason))
    return rows


def _local_exhaust_rows(model: ResolvedModel, prefs: Preferences) -> list[tuple[str, ...]]:
    """One row per bathroom, from ``code.R303_3_local_exhaust`` itself.

    The rule is run, not re-derived: the numbers a reviewer reads here are the numbers the
    finding was graded on. Calling the one check directly rather than the whole registry
    keeps this sheet off the several-second path the cover pays for.
    """
    from typehaus.checks.code.mn_residential.ventilation import bathroom_exhaust
    from typehaus.checks.registry import CheckContext
    from typehaus.checks.run import resolve_profile

    ctx = CheckContext(plan=model.plan, model=model, preferences=prefs,
                       profile=resolve_profile(prefs))
    rows: list[tuple[str, ...]] = []
    for finding in bathroom_exhaust(ctx):
        room = finding.element_tags[0] if finding.element_tags else ""
        message = finding.message
        room = room or message.split(" ", 1)[0]
        rows.append((room, finding.result.value.upper(), _rate_from(message)))
    return rows or [("—", NOT_MODELLED, "no bathroom-occupancy room resolves")]


def _rate_from(message: str) -> str:
    """The cfm figure out of the check's own sentence, or what it said instead.

    The check states the rate it graded in prose; lifting it keeps one number in the set.
    A message with no cfm in it (an operable-window pass, an unrated grille) is reported by
    what it does say — never as a blank, which would read as "no requirement".
    """
    words = message.replace(",", " ").split()
    for index, word in enumerate(words):
        if word.startswith("cfm") and index:
            return f"{words[index - 1]} cfm"
    if "operable window" in message:
        return "operable window"
    return message


def _equipment_rows(model: ResolvedModel) -> list[tuple[str, ...]]:
    """Every authored ``Equipment`` joined to its type's published ratings.

    HSPF2/SEER2/AFUE are printed only where the type carries them. A heat pump whose type
    states no HSPF2 prints ``NOT MODELLED`` — the certificate has a line for the number and
    an invented one is the failure mode this sheet exists to avoid.
    """
    types = {item.tag: item for item in model.plan.library.equipment_types}
    rows: list[tuple[str, ...]] = []
    for storey in model.plan.storeys:
        for element in model.plan.storey_elements(storey.tag):
            if element.element_kind != "Equipment":
                continue
            spec = types.get(element.type_ref or "")
            rows.append((
                element.tag,
                str(getattr(element.kind, "value", element.kind or "—")).upper(),
                element.type_ref or "—",
                _heating_rating(spec),
                _btuh(getattr(spec, "cooling_capacity_btuh", None)),
                _efficiency(spec),
            ))
    return sorted(rows) or [("—", NOT_MODELLED, "", "", "", "")]


def _btuh(value: float | None) -> str:
    return f"{value:,.0f}" if value else "—"


def _heating_rating(spec) -> str:
    """The equipment schedule's heating column, off the published table.

    The AHRI 47 °F row is what the retired ``heating_capacity_btuh`` scalar was, so that is
    the figure printed — but a MODULATING unit's single number is a half-truth, so the
    minimum goes beside it where the table states one. A reader of the MN energy certificate
    needs to see that a 25,000 Btu/h unit has a 10,800 Btu/h floor.
    """
    rows = getattr(spec, "heating_ratings", ()) or ()
    if not rows:
        return _btuh(getattr(spec, "resistance_heating_btuh", None))
    at_47 = next((row for row in rows if row.outdoor_db_f == 47.0), rows[-1])
    top = at_47.rated_btuh if at_47.rated_btuh is not None else at_47.maximum_btuh
    if at_47.minimum_btuh is None or at_47.minimum_btuh == top:
        return _btuh(top)
    return f"{at_47.minimum_btuh:,.0f}-{top:,.0f}" if top else _btuh(at_47.minimum_btuh)


def _efficiency(spec) -> str:
    parts = [f"{label} {value:g}" for label, value in
             (("HSPF2", getattr(spec, "hspf2", None)),
              ("SEER2", getattr(spec, "seer2", None)),
              ("AFUE", getattr(spec, "afue", None)),
              ("SRE", getattr(spec, "sensible_recovery_effectiveness", None)))
             if value is not None]
    return " / ".join(parts) if parts else NOT_MODELLED


# --- the certificate --------------------------------------------------------------------

#: The MN Energy Code Compliance Certificate's field list, in the order the state form runs.
#: A field the model cannot derive is printed with a ruled blank rather than dropped: a
#: certificate missing a line reads as a certificate that had nothing to say there.
_CERTIFICATE_ROLES = (
    ("CEILING / ROOF", "roof"),
    ("ABOVE-GRADE WALL", "above-grade wall"),
    ("FOUNDATION WALL", "foundation wall"),
    ("SLAB / BELOW SLAB", "slab"),
    ("WINDOWS", "window"),
)

#: Field acts, ruled for whoever does them.
_CERTIFICATE_BLANKS = (
    ("TESTED ENVELOPE LEAKAGE", "____________ ACH50 at 50 Pa,  date ____________"),
    ("TESTED DUCT LEAKAGE", "____________ cfm25,  date ____________"),
    ("MAKEUP AIR", "________________________________"),
    ("COMBUSTION AIR", "________________________________"),
    ("CONTRACTOR / INSTALLER", "________________________________"),
    ("SIGNED", "________________________________"),
)


def _radon_sheet(model: ResolvedModel) -> str:
    where = view_index(model).where("foundation.plan")
    return f" — SEE {where.upper()}" if where else ""


def _certificate_rows(model: ResolvedModel, vent, leakage) -> list[tuple[str, str]]:
    by_role: dict[str, list[str]] = {}
    for row in _envelope_rows(model):
        by_role.setdefault(row.role, []).append(row.provided)
    rows = [(label, " / ".join(sorted(set(by_role.get(role, [])))) or NOT_MODELLED)
            for label, role in _CERTIFICATE_ROLES]
    rows.append(("DESIGN ENVELOPE LEAKAGE",
                 f"{leakage.ach50:g} ACH50 (target {leakage.max_ach50:g})"
                 if leakage.ach50 is not None
                 else f"target {leakage.max_ach50:g} ACH50 — not yet tested"))
    if vent is not None:
        rows.append(("MECHANICAL VENTILATION",
                     f"TVR {vent.total_rate_cfm:.0f} cfm / CVR "
                     f"{vent.continuous_rate_cfm:.0f} cfm; "
                     + (f"{vent.provided_cfm:.0f} cfm provided by "
                        f"{', '.join(vent.unit_tags)}"
                        if vent.provided_cfm is not None else NOT_MODELLED)))
    where = _radon_sheet(model)
    rows.append(("RADON", f"MN 1303.2400{where}"
                 + (" for the system, vent and fan location" if where else "")))
    return rows
