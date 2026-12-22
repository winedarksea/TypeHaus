"""S-102 roof-framing sheet → drawing IR (→ 20 §Drawing IR, → 30 §Sheets).

The structural half of the roof: rafters or truss chords in plan with their spacing and
span, the ridge member, the bearing walls under them, and a keyed member schedule. Kept
apart from ``roofplan`` (A-1xx), which draws the architectural roof — surfaces, edges, and
drainage — and from the S-103 bill of materials, which carries every last panel and batten.
"""

from __future__ import annotations

import math
from collections import defaultdict

from typehaus.emit.draw._shared import PLAN_RESERVATION_SCALE, emit_wall
from typehaus.emit.draw._shared import to_in as _in
from typehaus.emit.draw.diaphragm_notes import diaphragm_framing_notes
from typehaus.emit.draw.lineweights import CUT, FAINT, PROFILE
from typehaus.emit.draw.scene import Leader, NamedPoint, Polyline, Scene, SceneBuilder, Text
from typehaus.emit.draw.schedule_block import (
    BlockMetrics,
    NoteBlock,
    ScheduleBlock,
    ScheduleTable,
    emit_block_columns,
    metrics_for,
)
from typehaus.emit.draw.site_metrics import SF_PER_M2
from typehaus.emit.draw.structural_common import (
    IN_PER_FT,
    feet_inches,
    outline_bbox,
    roof_snow_drift,
    snow_drift_text,
    step_drift_text,
    truss_heel_note,
    truss_snow,
    wall_center,
)
from typehaus.emit.draw.structural_dimensions import (
    BEARING,
    LOCATING,
    Tier,
    bearing_stations,
    emit_structural_tiers,
    line_stations,
    overall_tier,
)
from typehaus.emit.draw.view_index import view_index
from typehaus.engineering.snow_drift import DriftReach
from typehaus.findings import Finding, Result, Severity
from typehaus.model.enums import LayerFunction, StructuralRole
from typehaus.quantities import M_PER_IN
from typehaus.resolve.framing.roof_diaphragm import (
    DIAPHRAGM_BLOCK_CONNECTION,
    JOINT_NAILER_CONNECTION,
    PANEL_EDGE_BLOCK_CONNECTION,
)
from typehaus.resolve.framing.tables import DEFAULT_SPACING
from typehaus.resolve.model import ResolvedModel, ResolvedRoof
from typehaus.resolve.roof_snow import SNOW_CT_HEATED, flat_roof_snow_psf, roof_snow_thermal_factor
from typehaus.wind import wind_basis

# The primary structural members a roof *framing plan* keys. Sheathing, cladding, furring,
# fascia and soffit are envelope layers: they belong to the roof plan and the S-103 bill of
# materials, not to the structural sheet.
ROOF_MEMBER_CATEGORIES = (
    ("rafter", "R", "RAFTER"),
    ("ridge_beam", "RB", "RIDGE BEAM"),
    # One member per truss (resolve/framing/roof_gable.truss_member), which is also how a
    # truss roof's framing plan is drawn: one line per truss on its bearing, not the plate
    # layout inside it. The chord/web/heel rows this replaced were never separately keyed
    # on a real sheet.
    ("roof_truss", "T", "ROOF TRUSS"),
    ("outlooker", "OL", "GABLE OUTLOOKER"),
    ("barge_rafter", "BR", "BARGE RAFTER"),
    ("stud", "GS", "GABLE-END STUD"),
    # ``Roof.eave_blocking``: one block per bay at a plumb-cut eave.
    ("blocking", "BK", "EAVE BLOCKING"),
)
_RIDGE_CATEGORY = "ridge_beam"
_UNSET = object()
_LEADER_DROP_M = 1.0
DRIFT_MARK = "DRIFT"
_DRIFT_ALONG_IN = 24.0
_DRIFT_ASIDE_IN = 10.0
_BEARING_LABEL_HEIGHT_IN = 2.0
_BEARING_LABEL_OFFSET_M = 0.1
# A gable's run is half its footprint across the ridge; a shed's run is the whole width.
_GABLE_FORMS = frozenset({"gable", "hip"})
_BLOCKING_TITLES = {
    DIAPHRAGM_BLOCK_CONNECTION: "COLLECTOR BLOCK",
    JOINT_NAILER_CONNECTION: "JOINT NAILER",
    PANEL_EDGE_BLOCK_CONNECTION: "PANEL EDGE BLOCK",
}


def build_roof_framing_plan(model: ResolvedModel, roof_tag: str,
                            metrics: BlockMetrics | None = None,
                            dimension_scale: float = PLAN_RESERVATION_SCALE,
                            preferences: object = None,
                            collect: list[ScheduleBlock] | None = None) -> Scene:
    """Build the S-102 IR scene for the ``ResolvedRoof`` with tag ``roof_tag``."""
    b = SceneBuilder(name=f"roof-framing-{roof_tag}", units="in")
    roof = next((item for item in model.roofs if item.tag == roof_tag), None)
    if roof is None:
        return b.build()

    b.add(Polyline(points=tuple(_in(point) for point in roof.footprint), layer="A-ROOF",
                   closed=True, lineweight=PROFILE, uid=roof.uid, tag=roof.tag))
    _emit_bearing_walls(b, model, roof)
    for member in _drawn_members(roof):
        layer = "S-BEAM" if member.category == _RIDGE_CATEGORY else "S-FRAM"
        b.add(Polyline(points=(_in(member.p0), _in(member.p1)), layer=layer,
                       lineweight=CUT if layer == "S-BEAM" else 0.35,
                       uid=roof.uid, tag=member.child_key))

    plan_points = [_in(point) for point in roof.footprint]
    metrics = metrics or metrics_for(plan_points)
    _emit_ridge_callout(b, roof)
    drift = roof_snow_drift(model, roof, preferences)
    _emit_drift_marks(b, model, roof, drift, preferences)
    emit_structural_tiers(b, _roof_tiers(model, roof), dimension_scale)
    _emit_schedule_column(b, model, roof, plan_points, metrics, preferences, drift,
                          collect)
    return b.build()


def _roof_tiers(model: ResolvedModel, roof: ResolvedRoof) -> list[Tier | None]:
    """Bearing lines and the ridge located, the bearing lines c/c, the walls' face overall."""
    walls = [wall for wall in model.walls if wall.storey == roof.storey]
    bearing = [wall for wall in walls
               if getattr(model.plan.by_tag(wall.tag), "structural_role", None)
               is StructuralRole.BEARING]
    # A roof that names its bearings (the canopy on BM-BW-RW/RE) is stationed on them.
    refs = tuple(getattr(model.plan.by_tag(roof.tag), "bearing_refs", None) or ())
    bearing_xs, bearing_ys = bearing_stations(model, refs or (wall.tag for wall in bearing))
    ridge_xs, ridge_ys = line_stations((member.p0, member.p1) for member in roof.members
                                       if member.category == _RIDGE_CATEGORY)
    located = (Tier(LOCATING, (*bearing_xs, *ridge_xs), (*bearing_ys, *ridge_ys))
               if ridge_xs or ridge_ys else None)
    return [located, Tier(BEARING, tuple(bearing_xs), tuple(bearing_ys)),
            overall_tier("O/A FACE WALL", walls)]


def _drawn_members(roof: ResolvedRoof) -> list:
    categories = {category for category, _prefix, _title in ROOF_MEMBER_CATEGORIES}
    return [member for member in roof.members if member.category in categories]


def _emit_bearing_walls(b: SceneBuilder, model: ResolvedModel, roof: ResolvedRoof) -> None:
    """The walls the roof seats on, read from the roof's own storey."""
    for wall in model.walls:
        if wall.storey != roof.storey:
            continue
        authored = model.plan.by_tag(wall.tag)
        bearing = getattr(authored, "structural_role", None) is StructuralRole.BEARING
        emit_wall(b, wall, layer_override="S-WALL" if bearing else "S-WALL-BELW",
                  weight_override=CUT if bearing else FAINT, hatch=False, members=False)
        if bearing:
            cx, cy = wall_center(wall)
            b.add(Text(anchor=_in((cx, cy + _BEARING_LABEL_OFFSET_M)),
                       content=f"BRG: {wall.tag}", height=_BEARING_LABEL_HEIGHT_IN,
                       layer="A-ANNO-TEXT", align="center"))


def _is_ridge_plate(member) -> bool:
    """A ridge member borne on walls its whole run spans nothing: a plate, not a beam."""
    return member.category == _RIDGE_CATEGORY and member.continuously_supported


def _emit_ridge_callout(b: SceneBuilder, roof: ResolvedRoof) -> None:
    ridge = [member for member in roof.members if member.category == _RIDGE_CATEGORY]
    if not ridge:
        return
    member = ridge[0]
    midpoint = ((member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0)
    text = f"RIDGE {member.profile} — {feet_inches(member.length_m)}"
    if _is_ridge_plate(member):
        text = (f"RIDGE PLATE {member.profile} — {feet_inches(member.length_m)}, "
                "CONTINUOUS ON WALLS BELOW")
    b.add(Leader(anchor=NamedPoint(xy=_in(midpoint), name=member.child_key),
                 at=_in(midpoint), to=_in((midpoint[0], midpoint[1] - _LEADER_DROP_M)),
                 text=text,
                 layer="S-BEAM"))


def _emit_drift_marks(b: SceneBuilder, model: ResolvedModel, roof: ResolvedRoof,
                      drift: DriftReach | None, preferences: object) -> None:
    """A leader per drift truss: the note sits in the bay beside it, the arrow lands on it."""
    if drift is None:
        return
    snow = {load.key: load.total_psf for load in truss_snow(model, roof, preferences)}
    for member in roof.members:
        if member.category != "roof_truss" or member.child_key not in drift.trusses:
            continue
        dx, dy = member.p1[0] - member.p0[0], member.p1[1] - member.p0[1]
        length = math.hypot(dx, dy) or 1.0
        ux, uy = dx / length, dy / length
        if ux < 0.0 or (ux == 0.0 and uy < 0.0):
            ux, uy = -ux, -uy
        px, py = -uy, ux
        if px + py < 0.0:
            px, py = -px, -py
        mid = _in(((member.p0[0] + member.p1[0]) / 2.0, (member.p0[1] + member.p1[1]) / 2.0))
        note = (mid[0] + _DRIFT_ALONG_IN * ux + _DRIFT_ASIDE_IN * px,
                mid[1] + _DRIFT_ALONG_IN * uy + _DRIFT_ASIDE_IN * py)
        b.add(Leader(anchor=NamedPoint(xy=mid, name=member.child_key), at=note, to=mid,
                     text=f"{DRIFT_MARK} {member.child_key.upper()}"
                          + (f": {snow[member.child_key]:.1f} PSF SNOW"
                             if member.child_key in snow else ""), layer="S-FRAM"))


def roof_framing_spec(model: ResolvedModel, roof: ResolvedRoof):
    """The roof assembly's STRUCTURE-layer ``FramingSpec`` — the authored member/spacing."""
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    if assembly is None:
        return None
    return next((layer.framing for layer in assembly.layers
                 if layer.function is LayerFunction.STRUCTURE and layer.framing is not None),
                None)


def _rise_in_12(roof: ResolvedRoof) -> float | None:
    x0, y0, x1, y1 = outline_bbox(roof.footprint)
    across = (y1 - y0) if roof.ridge_direction == "x" else (x1 - x0)
    run = across / 2.0 if roof.form in _GABLE_FORMS else across
    return (roof.ridge_z_m - roof.eave_z_m) / run * IN_PER_FT if run > 0.0 else None


def roof_pitch_note(roof: ResolvedRoof) -> str:
    """Slope as rise-in-12, measured from the resolved eave/ridge planes and footprint."""
    rise_in_12 = _rise_in_12(roof)
    if rise_in_12 is None:
        return ""
    return (f"{roof.form.upper()} ROOF, RIDGE RUNS {roof.ridge_direction.upper()}, "
            f"SLOPE {rise_in_12:.1f}:12 MEASURED EAVE {feet_inches(roof.eave_z_m)} TO "
            f"RIDGE {feet_inches(roof.ridge_z_m)}.")


def _spacing_note(spec) -> str:
    """The spacing the roof framing solver actually used (→ resolve.framing.roof)."""
    if spec is None:
        return "—"
    if spec.spacing is not None:
        return f'{spec.spacing.inches:.0f}" O.C.'
    return f'{DEFAULT_SPACING.inches:.0f}" O.C. (SOLVER DEFAULT)'


def _overall_m(member) -> float:
    """A truss ships with its tails; its member runs bearing to bearing only (F4-004)."""
    truss = getattr(member, "truss", None)
    return member.length_m + ((truss.tail_lo_m + truss.tail_hi_m) if truss is not None else 0.0)


def build_roof_framing_schedule(model: ResolvedModel, roof: ResolvedRoof) -> ScheduleTable:
    spacing = _spacing_note(roof_framing_spec(model, roof))
    rows: list[tuple[str, ...]] = []
    for category, prefix, title in ROOF_MEMBER_CATEGORIES:
        members = [member for member in roof.members if member.category == category]
        if not members:
            continue
        groups = defaultdict(list)
        for member in members:
            label = (_BLOCKING_TITLES.get(member.connection, title)
                     if category == "blocking" else
                     "RIDGE PLATE" if _is_ridge_plate(member) else title)
            groups[(label, member.profile)].append(member)
        for number, ((label, profile), group) in enumerate(sorted(groups.items()), 1):
            member_spacing = "—" if category == _RIDGE_CATEGORY else spacing
            if label in _BLOCKING_TITLES.values():
                member_spacing = "PER PLAN"
            rows.append((f"{prefix}{number}", label, profile, member_spacing,
                         str(len(group)), feet_inches(max(_overall_m(m) for m in group))))
    return ScheduleTable(title=f"{roof.tag} MEMBER SCHEDULE",
                         columns=("MARK", "MEMBER", "SIZE", "SPACING", "QTY", "MAX LENGTH"),
                         rows=tuple(rows))


def build_ridge_hardware_schedule(model: ResolvedModel,
                                  roof: ResolvedRoof) -> ScheduleTable | None:
    """The ridge cover, closures, vent and supplies this roof bills (C7-E10), or None.

    Read from the take-off's own rows for this roof alone, so the sheet and the bill agree.
    """
    from copy import copy

    from typehaus.resolve.roof_ridge_trim import END_CLOSURE_CONNECTION
    from typehaus.takeoff.cladding_trim import _roof_edge_rows, _Rows, catalog_roof_edge

    keys = {f"{roof.tag}:{m.child_key}" for m in roof.members
            if (m.category == "ridge_cap" and catalog_roof_edge(m))
            or m.connection == END_CLOSURE_CONNECTION}
    if not keys:
        return None
    one = copy(model)
    one.roofs = [roof]
    taken = _Rows()
    _roof_edge_rows(one, taken)
    rows = []
    for row in taken.finish():
        if not keys & set(row["tags"]):
            continue
        part = str(row["part"])
        item = str(row["profile"]).upper()
        if row["stock_length_in"]:
            item += f", {feet_inches(row['stock_length_in'] * M_PER_IN)} STICKS"
        if row["note"] == "specify pitch" and _rise_in_12(roof) is not None:
            item += f", AT {_rise_in_12(roof):.1f}:12"
        elif row["note"]:
            item += f", {str(row['note']).upper()}"
        qty = (f"{row['length_ft']:.1f} LF" if row["unit"] == "LF" else f"{row['count']} EA")
        rows.append((part if part.upper() == part else "—", item, qty))
    vented = any(m.connection == "ridge:vented-peak" for m in roof.members)
    return ScheduleTable(
        title=f"{roof.tag} RIDGE — {'VENTED PEAK, BOTH SLOPES' if vented else 'CLOSED'}",
        columns=("PART", "ITEM", "QTY"), rows=tuple(rows))


def roof_framing_notes(model: ResolvedModel, roof: ResolvedRoof, preferences: object = None,
                       drift: DriftReach | None | object = _UNSET) -> list[str]:
    """``drift`` is ``roof_snow_drift``'s result when the caller already has it."""
    notes = []
    pitch = roof_pitch_note(roof)
    if pitch:
        notes.append(pitch)
    spec = roof_framing_spec(model, roof)
    if spec is not None:
        frame = "ENGINEERED TRUSSES" if spec.roof_frame == "truss" else "SITE-CUT RAFTERS"
        heel_note = truss_heel_note(spec)
        heel = f", {heel_note}" if heel_note else ""
        notes.append(f"{frame}: {spec.member.upper()}{heel}, ASSEMBLY {roof.assembly}.")
    if roof.bearing_z_m is not None:
        notes.append(f"ROOF SEATS ON PLATES AT {feet_inches(roof.bearing_z_m)}; "
                     f"DECK AREA {roof.surface_area_m2 * SF_PER_M2:,.0f} SF.")
    if drift is _UNSET:
        drift = roof_snow_drift(model, roof, preferences)
    step_note = step_drift_text(model, roof) if drift is None else None
    if step_note and any(m.category == "roof_truss" for m in roof.members):
        where = view_index(model).where("notes.structural")
        step_note += (" THE SNOW EACH TRUSS CARRIES IS IN THE TRUSS CRITERIA"
                      + (f" ON {where.upper()}." if where else "."))
    snow = _snow_load_note(model, roof, drifted=drift is not None, stepped=bool(step_note))
    if snow:
        notes.append(snow)
    drift_note = snow_drift_text(model, roof, drift, preferences)
    if drift_note:
        notes.append(drift_note)
    elif step_note:
        notes.append(step_note)
    if drift is not None and drift.trusses:
        notes.append(f'LEADERS "{DRIFT_MARK} TRUSS-NNN" ON PLAN MARK THE DRIFT TRUSSES '
                     "NAMED ABOVE, EACH WITH ITS OWN DESIGN SNOW.")
    wind = _wind_load_note(model)
    if wind:
        notes.append(wind)
    notes.extend(diaphragm_framing_notes(model, roof))
    trussed = any(member.category == "roof_truss" for member in roof.members)
    notes.append("MEMBER SIZES ARE THE AUTHORED / SOLVER-GENERATED FRAMING AND ARE NOT AN "
                 "ENGINEERED DESIGN" + ("; TRUSSES ARE BY THE SUPPLIER'S SEALED DRAWINGS."
                                        if trussed else "."))
    return notes


# Flat-roof snow load p_f (ASCE 7 eq. 7.3-1) at the fully-exposed, Risk Category II defaults
# Ce = Is = 1.0, with this roof's own Ct: one sheet per roof, so an unheated garage or open
# canopy prints its 1.2 rather than the house's 1.0. A drift the house authors follows it
# (``snow_drift_text``); unbalanced load remains the engineer's, and the note says so.
#
# Sliding snow is the one case that is no longer wholly unscreened: `structural.sliding_snow`
# now reports whether a pitched roof discharges onto a lower roof or a glazed surface and
# whether retention was authored for it. That is an *exposure* screen, not an impact load —
# the sheet's disclaimer below still stands for the load itself.
def _snow_load_note(model: ResolvedModel, roof: ResolvedRoof,
                    drifted: bool = False, stepped: bool = False) -> str | None:
    """The ground/flat-roof snow load case for this roof, when the site carries one."""
    ground = model.plan.project.site.ground_snow_load_psf
    if ground is None:
        return None
    c_t = roof_snow_thermal_factor(model, roof)
    heat = "HEATED" if c_t == SNOW_CT_HEATED else "UNHEATED"
    cases = ("DRIFT IS THE NEXT NOTE; SLIDING AND UNBALANCED" if drifted or stepped
             else "DRIFT, SLIDING AND UNBALANCED")
    return (f"GROUND SNOW LOAD Pg = {ground:.0f} PSF; FLAT-ROOF Pf = "
            f"{flat_roof_snow_psf(ground, c_t):.0f} PSF AT Ce = Is = 1.0, Ct = {c_t:.1f} "
            f"({heat}). {cases} LOAD CASES ARE NOT COMPUTED HERE.")


def _wind_load_note(model: ResolvedModel) -> str | None:
    """The design wind basis, when the site carries one — the *speed*, not a pressure.

    The snow note above prints a load (p_f), because p_f = 0.7 C_t p_g is one multiplication
    the sheet can honestly make at stated defaults. Wind has no equivalent one-liner: getting from
    V_ult to a roof pressure needs a K_z at the mean roof height, an enclosure classification,
    and the zone map of Fig. 30.3-2 — three decisions, not a factor. So this note states the
    basis and says plainly that the pressures are not on this sheet, which is what a reviewer
    needs in order to know whether to look elsewhere or to ask for them.
    """
    basis = wind_basis(model.plan.project.site)
    if basis is None:
        return None
    return (f"ULTIMATE DESIGN WIND SPEED Vult = {basis.speed_mph:.0f} MPH (3-SEC GUST), "
            f"EXPOSURE {basis.exposure}, RISK CATEGORY {basis.risk_category}, Kzt = 1.0. "
            f"ZONE PRESSURES (MWFRS AND C&C) ARE NOT COMPUTED HERE.")


def roof_framing_findings(model: ResolvedModel, roof: ResolvedRoof) -> list[Finding]:
    """Roof-framing datums a permit sheet needs that the model does not carry."""
    site = model.plan.project.site
    basis = wind_basis(site)
    if site.ground_snow_load_psf is None and basis is None:
        findings = [Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.design_loads",
            message="design snow/wind loads are not carried by the model, so this sheet states "
                    "no load case", element_tags=(roof.tag,), result=Result.UNKNOWN,
            fix_hint="add design loads to the project/site record so the sheet can print them")]
    elif basis is None:
        findings = [Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.design_loads",
            message="design wind load is not carried by the model, so this sheet states the "
                    "snow load case only", element_tags=(roof.tag,), result=Result.UNKNOWN,
            fix_hint="add a design wind speed to the site record")]
    elif site.ground_snow_load_psf is None:
        findings = [Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.design_loads",
            message="design snow load is not carried by the model, so this sheet states the "
                    "wind basis only", element_tags=(roof.tag,), result=Result.UNKNOWN,
            fix_hint="add a ground snow load to the site record")]
    else:
        # Both bases print. The sheet is still not stating wind *pressures*: V_ult is a
        # datum, and the zone map that turns it into psf is a design step nothing in this
        # emitter performs. UNKNOWN, and the message says which half is missing so nobody
        # reads the printed basis as a computed load case.
        findings = [Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.design_loads",
            message=(f"this sheet states both design load bases (snow p_g "
                     f"{site.ground_snow_load_psf:.0f} psf; wind {basis.describe()}), but the "
                     f"wind basis is a speed, not a pressure — no MWFRS or C&C zone pressure "
                     f"is computed for this roof"),
            element_tags=(roof.tag,), result=Result.UNKNOWN,
            fix_hint=("compute the roof's zone pressures from the site's wind basis, or carry "
                      "them from an engineer's calculation"))]
    if not _has_uplift_connector(model, roof):
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.uplift_restraint",
            message="rafter/truss uplift restraint is not modelled for this roof — no "
                    "Connector hurricane tie references its members and no tie is derived "
                    "at its bearings, so no tie schedule is shown",
            element_tags=(roof.tag,), result=Result.UNKNOWN,
            fix_hint=("declare the roof's bearing_refs so typehaus/joints can locate a "
                      "tie at every seated rafter or truss heel, or author Connector "
                      "elements (HURRICANE_TIE) naming the rafters and plates")))
    if roof_framing_spec(model, roof) is None:
        findings.append(Finding(
            severity=Severity.WARN, check_id="sheet.roof_framing.spacing_unknown",
            message="the roof assembly declares no STRUCTURE FramingSpec, so member spacing "
                    "cannot be scheduled", element_tags=(roof.tag,), result=Result.UNKNOWN))
    return findings


def _has_uplift_connector(model: ResolvedModel, roof: ResolvedRoof) -> bool:
    """Is this roof's uplift restraint modelled — authored by hand OR derived?

    Derived ties count here, not only authored connectors, so the BOM, this sheet, the
    load-path check and the 3D markers describe the same roof. All four read
    ``typehaus.joints`` rather than re-deriving: one answer, four readers.
    """
    member_keys = {member.child_key for member in roof.members} | {roof.tag}
    for element in model.plan.all_elements():
        if element.element_kind != "Connector":
            continue
        if set(element.connects) & member_keys:
            return True
    from typehaus.hardware.config import DEFAULT_HARDWARE_TAKEOFF_CONFIG
    from typehaus.joints.bearing import bearing_connections

    rules = DEFAULT_HARDWARE_TAKEOFF_CONFIG.uplift
    return any(connection.assembly_tag == roof.tag
               for connection in bearing_connections(model, rules))


def _emit_schedule_column(b: SceneBuilder, model: ResolvedModel, roof: ResolvedRoof,
                          plan_points: list[tuple[float, float]],
                          metrics: BlockMetrics, preferences: object = None,
                          drift: DriftReach | None = None,
                          collect: list[ScheduleBlock] | None = None) -> None:
    notes = tuple(roof_framing_notes(model, roof, preferences, drift))
    missing = tuple(f"{finding.check_id}: {finding.message}"
                    for finding in roof_framing_findings(model, roof))
    ridge = build_ridge_hardware_schedule(model, roof)
    emit_block_columns(b, (build_roof_framing_schedule(model, roof),
                           *((ridge,) if ridge is not None else ()),
                           NoteBlock("ROOF FRAMING NOTES", notes),
                           NoteBlock("NOT SHOWN — MISSING MODEL INPUTS", missing)),
                       plan_points, metrics, collect=collect)
