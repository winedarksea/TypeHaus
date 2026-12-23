"""RM-M-BATH2's vanity, its radiant floor, and the joists under the drop-in bath.

Three changes landed together and each is silently breakable from somewhere else:

  * the sink is a 48" x 18" ONE-BASIN VANITY, not the double-bowl kitchen sink that stood
    in for it (51" x 21" until 2026-09-09, when the owner traded three inches of cabinet
    and three of depth for a real aisle at the basin);
  * the radiant mat is the room's ONLY heat source and is sized to a real purchasable
    cable, so `watts` is a nameplate rather than `area x 12`;
  * the bath's floor is answered with blocking and a sister ply, and the four blocks have
    to TILE the bays rather than overlap.
"""

from __future__ import annotations

from functools import cache

from itertools import pairwise
from pathlib import Path

import pytest
from shapely.geometry import Polygon, box

from typehaus.resolve import resolve
from typehaus.source import load_plan

CATLIN_DIR = Path(__file__).resolve().parents[3] / "houses" / "catlin"
M_PER_IN = 0.0254


@cache
def _plan():
    """The loaded catlin plan — built once for this module.

    Memoised: this was called 12 times and rebuilt the whole house each time. Everything
    here reads and nothing mutates, which is what makes one shared instance safe (the same
    rule ``catlin_model_ro`` states in conftest).
    """
    return load_plan(CATLIN_DIR).plan


@cache
def _model():
    """The resolved catlin model — built once for this module.

    Memoised: this was called 14 times and rebuilt the whole house each time. Everything
    here reads and nothing mutates, which is what makes one shared instance safe (the same
    rule ``catlin_model_ro`` states in conftest).
    """
    return resolve(_plan())[0]


def _element(plan, storey, tag):
    return next(e for e in plan.storey_elements(storey) if getattr(e, "tag", "") == tag)


def _canvas(model, tag):
    return next(o for o in model.canvas_objects if o.tag == tag)


def _finish_face(model, wall_tag, axis, side):
    """The wall's painted face, in inches — NOT `Room.clear_face`.

    `clear_face` is inset from the wall AXIS by the room's lining, so on RM-M-BATH2's
    13 7/8" west wall it reads SIX INCHES off the plane a cabinet actually lands on. Every
    dimension in this file is struck off the layer polygons for that reason."""
    wall = next(w for w in model.walls if w.tag == wall_tag)
    i = 0 if axis == "x" else 1
    values = [p[i] / M_PER_IN for layer in wall.layers for p in layer.polygon]
    return max(values) if side == "max" else min(values)


# The basin: a 20" x 15 1/2" undermount over the 30" sink base, at the vanity's SOUTH end
# since 2026-09-09 — the ends were swapped so the basin stands in the wide half of the room
# (see the type's `source`), and the drain moved with it.
def _basin(model):
    vanity = Polygon(_canvas(model, "FX-M-BATH2-SINK").footprint)
    vx0, vy0, vx1, vy1 = (v / M_PER_IN for v in vanity.bounds)
    cx, cy = (vx0 + vx1) / 2, vy0 + 15.0
    return box((cx - 7.75) * M_PER_IN, (cy - 10) * M_PER_IN,
               (cx + 7.75) * M_PER_IN, (cy + 10) * M_PER_IN)


# --- the vanity ------------------------------------------------------------------------

def test_the_vanity_is_one_basin_and_no_longer_a_kitchen_sink():
    """The whole point of the change. `FX-KITCHEN-SINK-33` is the library's DOUBLE-bowl
    kitchen sink; it drew two bowls on a bathroom plan and billed as a kitchen sink."""
    plan = _plan()
    sink = _element(plan, "main", "FX-M-BATH2-SINK")
    assert sink.type_ref == "FX-VANITY-48-SEKTION"

    vanity = {t.tag: t for t in plan.library.fixture_types}["FX-VANITY-48-SEKTION"]
    assert vanity.plan_symbol == "vanity"
    assert vanity.model_representation.symbol == "solid-surface-vanity"
    width, depth = (v.meters / M_PER_IN for v in vanity.footprint)
    assert (round(width, 4), round(depth, 4)) == (48.0, 18.0)
    assert _element(plan, "main", "FX-M-KITCH-SINK").type_ref == "FX-KITCHEN-SINK-32-SINGLE"


def test_the_vanity_stands_on_the_floor_rather_than_hanging_on_the_wall():
    """The old instance carried `Mount(WALL, 27")` to drag a kitchen deck down to lavatory
    height. A vanity is a floor-standing cabinet; that mount would float the carcass 27"
    up the wall with its toe kick in mid-air."""
    sink = _element(_plan(), "main", "FX-M-BATH2-SINK")
    assert sink.mount.kind.value == "floor"
    assert sink.mount.elevation is None


def test_the_counter_lands_at_thirty_six_inches():
    """The Genta envelope leaves the fabricated counter at exactly 36 inches."""
    import pytest

    from typehaus.model.placeable_symbols._solid_surface_vanity import deck_height

    vanity = {t.tag: t for t in _plan().library.fixture_types}["FX-VANITY-48-SEKTION"]
    assert deck_height(vanity.height.meters) / M_PER_IN == pytest.approx(36)


@pytest.mark.slow
def test_the_vanity_fits_the_west_wall_without_entering_the_toilets_clearance():
    """The cabinet's length is set by this, and the number it is set against was WRONG until 2026-09-06.

    A cabinet may not stand in a code envelope, and the envelope this room is graded on is
    ** UPC 402.5's 24" **, not IRC P2705.1's 21": Minn. R. 1309.0010 subp. 3.D deletes IRC
    chapters 25-33 and 1309.0307 sends fixtures to Minn. R. ch. 4714, which adopts the 2018
    UPC. This test used to measure against the 21" and assert 3 1/4" of slack, which was
    true and irrelevant -- against the 24" the old 54" cabinet cleared by 0.24", so the
    first REAL water closet (every TOTO one-piece skirted bowl is 28 1/2"-30" deep against
    the allowance's 28") put the cabinet inside the envelope and `haus check` failed.

    Measured the right way now. If the water closet ever moves west or south, or grows
    deeper again, this is what breaks."""
    model = _model()
    south_face = _finish_face(model, "W-M-BDN1", "y", "max")

    vanity = Polygon(_canvas(model, "FX-M-BATH2-SINK").footprint)
    vx0, vy0, vx1, vy1 = (v / M_PER_IN for v in vanity.bounds)
    assert round(vy1 - vy0, 2) == 48.0        # the 48" runs north/south, so rotation applied
    assert round(vx1 - vx0, 2) == 18.0
    assert abs(vy0 - south_face) < 0.05       # hard into the room's south-west corner

    # The bowl faces south (rotation 0), so UPC 402.5's 24" reaches south off its front edge.
    wc = Polygon(_canvas(model, "FX-M-BATH2-WC").footprint)
    envelope_starts = min(p[1] for p in wc.exterior.coords) / M_PER_IN - 24.0
    assert vy1 < envelope_starts, "the cabinet stands in the water closet's code envelope"
    # ...and the slack is a real margin now rather than a rounding error: 5 7/16" at 48"
    # with the 28 5/16" Carlyle II and its tank 3/4" off the wall (SS-01809), where the 54"
    # cabinet left 0.24".
    assert 5.0 < envelope_starts - vy1 < 6.0


def test_the_vanity_backs_onto_the_wall_face_and_the_room_reports_that_face():
    """A first cut of this cabinet was placed off the old axis-derived `Room.clear_face` and
    stood SIX INCHES inside W-M-W3's studs at 0 FAIL. The clear face is now the finish face,
    so the room, the wall layers and the cabinet back must all agree."""
    model = _model()
    face = _finish_face(model, "W-M-W3", "x", "max")
    room = next(r for r in model.rooms if r.tag == "RM-M-BATH2")
    reported = min(p[0] for p in room.clear_face) / M_PER_IN
    assert abs(face - reported) < 0.01, "the room's clear face is not W-M-W3's finish face"

    back = min(p[0] for p in _canvas(model, "FX-M-BATH2-SINK").footprint) / M_PER_IN
    assert abs(back - face) < 0.05, "the cabinet is not on the finished wall face"


def test_the_vanity_has_a_receptacle_within_reach_of_the_basin():
    """NEC 210.52(D) / IRC E3901.6: a receptacle within 36" of the outside edge of each
    basin. ** THE ENGINE ENCODES NO E3901 RULE AT ALL **, so this is the only thing
    asserting it for this room. ED-M-BATH2-TUB-RC does NOT count and the test says so
    explicitly: it measures ~32" from the basin, but it is sealed inside the tub deck box
    behind an access panel and serves the bath's heater."""
    from shapely.geometry import Point

    model = _model()
    basin = _basin(model)
    outlet = _canvas(model, "ED-M-BATH2-RC1")
    assert basin.distance(Point(outlet.position)) / M_PER_IN < 36.0
    # Above the 36" counter, not at the old baseboard height behind a cabinet.
    assert outlet.z_m / M_PER_IN > 36.0
    # And it is a bathroom receptacle, so E3902.1 makes GFCI mandatory either way.
    assert outlet.type_ref == "ED-T-LEV-GFCI-GUIDE"


def test_the_vanity_clears_the_window_over_it():
    """WIN-M-BATH2's 3'-0" sill is the SAME plane as this 36" counter, so the two would
    collide if the cabinet ran north. It stops well short of the opening."""
    model = _model()
    window = next(o for o in model.openings if o.tag == "WIN-M-BATH2")
    wall = next(w for w in model.walls if w.tag == "W-M-W3")
    # `center_along_m` runs from axis[0] along the wall's own direction, and this wall is
    # authored NORTH TO SOUTH — reading it off min(y) would put the window 28" from the
    # wrong end of the room.
    (_, y_start), (_, y_end) = wall.axis
    sign = 1.0 if y_end >= y_start else -1.0
    centre = y_start + sign * window.center_along_m
    lo = centre - window.width_m / 2

    vanity_north = max(p[1] for p in _canvas(model, "FX-M-BATH2-SINK").footprint)
    assert lo > vanity_north
    # 20 1/8" since the cabinet narrowed to 48" on 2026-09-09; it was 17 1/8" at 51".
    assert 18.0 < (lo - vanity_north) / M_PER_IN < 22.0


def test_the_bathroom_door_swings_out_and_clears_the_vanity():
    """** THE CONSTRAINT THAT NEARLY COST THE VANITY ITS SIZE. ** D-M-BATH2's 30" opening
    runs x 2'-0 5/8"..4'-6 5/8" since 2026-09-09's lighter-touch jog realignment — the
    RO's west jamb lands flush against the cabinet's east face, zero gap, rather than a
    full stud bay clear of it. Swinging IN, the leaf would clip the cabinet outright. The
    door was turned around rather than the cabinet shrunk, so BOTH of these must stay true:
    the arc is on the BEDROOM side of W-M-BDN1, and the bedroom side is empty.

    ** THE HINGE JAMB IS PINNED HERE TOO, AND THAT IS THE NEWER HALF. ** Nothing asserted
    it until 2026-09-09, which is how `_door_swing_clearance` came to hang an unflipped leaf
    on the opposite jamb from the one both renderers draw and go a year unnoticed. The side
    is a clearance result; the jamb is the owner's handing choice (storeys/main.py) and only
    a test defends it.

    Note this surfaced as `integrity.door_swing_conflict`, an UNKNOWN rather than a FAIL —
    `haus check --only fail` stayed clean through it. It was found by reading the takeoff's
    findings, not by the gate."""
    model = _model()
    door = next(o for o in model.openings if o.tag == "D-M-BATH2")
    swing = Polygon([(p[0], p[1]) for p in door.swing_clearance])
    wall_y = 156.0 * M_PER_IN                      # W-M-BDN1's axis; the bath is y > this
    assert swing.bounds[3] <= wall_y + 1e-6, "the door swings back into the bathroom"
    # `swing_clearance`'s first vertex IS the hinge — the sector is built out from it.
    # The leaf hinges at the jamb face, 1" inside the RO's west edge at 24.635in.
    hinge_x = door.swing_clearance[0][0] / M_PER_IN
    assert round(hinge_x, 4) == 25.635, (
        f"hinged at x={hinge_x:.4f}in, not the WEST jamb face at 25.635in the owner chose")

    for tag in ("FX-M-BATH2-SINK", "FX-M-BATH2-WC", "FX-M-BATH2-SH", "FX-M-BATH2-TUB"):
        assert not swing.intersects(Polygon(_canvas(model, tag).footprint)), tag
    # And nothing stands in the bedroom where the leaf now lands.
    blockers = [o.tag for o in model.canvas_objects
                if o.storey == "main" and len(o.footprint) >= 3
                and o.tag != "D-M-BATH2" and Polygon(o.footprint).intersects(swing)]
    assert blockers == []


def test_the_sink_base_carries_its_own_shelf():
    """The owner asked for drawer AND shelf space. Drawers have no vocabulary in the engine
    and live in the type's `source`; the shelf is the cabinet's own, priced with it."""
    model = _model()
    bank = next(b for b in model.shelf_banks if b.tag == "SB-M-BATH2-VAN")
    assert bank.host == "FX-M-BATH2-SINK"
    assert bank.procurement == "included_in_host"
    # A Fixture hosting casework is legal — `resolve/millwork.py` builds its placeable map
    # from `canvas_objects`, which carries Fixtures — but the depth cannot be DERIVED from a
    # FixtureType, so it must be authored or the bank resolves with no depth at all.
    # IKEA's shelf inside the 14 3/4" SEKTION wall frame (2026-10-22; 15 1/2" in the old box).
    assert round(bank.depth_m / M_PER_IN, 2) == 14.0


# --- the radiant floor -----------------------------------------------------------------

def test_the_bathroom_has_no_heat_source_but_the_mat():
    """This is why the zone was GROWN rather than trimmed to match its old wattage. The
    only ducted air terminal in the room is an ERV EXHAUST, which takes heat out."""
    plan = _plan()
    terminals = [e for e in plan.storey_elements("main")
                 if e.element_kind in {"Register", "Equipment"}
                 and getattr(e, "room", None) == "RM-M-BATH2"]
    assert [t.tag for t in terminals] == ["REG-M-EXH2"]
    assert terminals[0].kind.value == "exhaust"


def test_removed_shower_dryer_keeps_reusable_catalog_entries(catlin_plan):
    removed_tags = {
        "EQ-M-BATH2-STALL-FAN", "REG-M-BATH2-DRY-IN", "REG-M-BATH2-DRY-OUT",
        "ED-M-BATH2-SW-DRY", "DU-M-BATH2-DRY",
    }
    installed_tags = {element.tag for elements in catlin_plan.elements.values()
                      for element in elements}
    assert installed_tags.isdisjoint(removed_tags)
    library = catlin_plan.library
    assert "EQ-T-INLINE-FAN-4" in {item.tag for item in library.equipment_types}
    assert {"REG-T-FILTER-GRILLE-10", "REG-T-NOZZLE-DAMPER-4"} <= {
        item.tag for item in library.register_types}
    assert "ED-T-LUT-COUNTDOWN" in {item.tag for item in library.electrical_device_types}
    assert {"PROD-INLINE-FAN-4", "PROD-AAF-PERFECTPLEAT-HC-M8-10X10",
            "PROD-AIR-SPOT-NOZZLE-4"} <= {item.tag for item in library.products}


def test_the_mat_is_a_real_cable_and_covers_the_zone_without_exceeding_it():
    """Heating cable is sold in fixed lengths and CANNOT be cut, so the rule is to buy the
    largest unit that does not exceed the heated area and park the surplus in a buffer
    zone. `watts` is that unit's nameplate, never `area x 12` — no supplier sells the
    number the formula produces."""
    zone = _element(_plan(), "main", "FH-M-BATH2")
    area_ft2 = Polygon([p.xy_m for p in zone.zone]).area / 0.3048 ** 2
    assert 16.0 <= area_ft2 <= 21.3, "below 16 ft2 drop to DHEHK12011; above 21.3 go up"
    assert zone.watts == 203           # Schluter DHEHK12016, 16.0 ft2, 120 V, 1.7 A

    circuit = next(c for c in _plan().library.circuits if c.tag == "CKT-FH-BATH2")
    assert circuit.load_va == 203      # NEC 220.51 counts fixed heating at 100% of load
    assert circuit.gfci                # NEC 424.44(G), mandatory for a bathroom floor cable


def test_the_mat_is_sized_to_the_room_with_no_headroom_left():
    """16.0 ft2 of cable delivers ~298 BTU/h at Schluter's 18.6 BTU/h/ft2 of floor surface
    (82 F floor, 72 F operative), against ~236 BTU/h of design load through one R-40.7 wall
    and one U-0.15 window at -15 F: 1.26x. It was 98% at the U-0.25 preset; the named
    Drutex fixed unit (2026-10-21) took 57 BTU/h off the window term (6.75 ft2 x 0.10 x
    85 F). The room has no more legal floor to heat — the keepouts are manufacturer
    minimums — so if this ratio ever drops under 1.0 the answer is a SECOND heat source,
    not a bigger mat. The band below is what would catch that."""
    from typehaus.analysis import assembly_r_value

    model = _model()
    plan = _plan()
    lib = plan.library
    wall_r = assembly_r_value(next(a for a in lib.assemblies
                                   if a.tag == "EXT_2X6"), lib).value.r_us
    window_type_ref = next(o.type_ref for o in model.openings if o.tag == "WIN-M-BATH2")
    window_u = next(t for t in lib.window_types if t.tag == window_type_ref).u_factor.u_us
    delta_f = 70 - (-15)

    depth_in = (_finish_face(model, "W-M-HS1", "y", "min")
                - _finish_face(model, "W-M-BDN1", "y", "max"))
    glass_ft2 = 27 * 36 / 144
    opaque_ft2 = (depth_in / 12) * 9.4 - glass_ft2
    load = opaque_ft2 / wall_r * delta_f + glass_ft2 * window_u * delta_f
    assert 200 < load < 300
    assert 1.0 < (16.0 * 18.6) / load < 1.40


def test_the_zone_holds_every_manufacturer_keepout():
    """Schluter's handbook, not invented numbers: 2" off walls and fixed cabinets, 7" off
    the water closet's drain centreline, and NEVER under a bathtub platform or a closed-toe
    vanity — trapped air overheats the cable."""
    from shapely.geometry import Point

    model = _model()
    zone = Polygon([p.xy_m for p in _element(_plan(), "main", "FH-M-BATH2").zone])
    for tag in ("FX-M-BATH2-SINK", "FX-M-BATH2-WC", "FX-M-BATH2-SH", "FX-M-BATH2-TUB"):
        footprint = Polygon(_canvas(model, tag).footprint)
        assert not zone.intersects(footprint), tag
        assert zone.distance(footprint) / M_PER_IN >= 1.99, tag
    # The deck box, which is walls and a slab rather than a fixture and so is invisible to
    # `advisory.floor_heat_fixture_keepout` — the cable may not run under it either.
    deck = box(52.0 * M_PER_IN, 194.375 * M_PER_IN, 95.37 * M_PER_IN, 267.37 * M_PER_IN)
    assert zone.distance(deck) / M_PER_IN >= 1.99
    wc_drain = Point(30 * M_PER_IN, 250.615 * M_PER_IN).buffer(7 * M_PER_IN)
    assert not zone.intersects(wc_drain)


def test_the_keepout_check_reads_the_rotated_footprint():
    """The engine fix this zone depends on.
    `advisory.floor_heat_fixture_keepout` used to rebuild each fixture's box from its TYPE's
    (width, depth) about its centre and never applied rotation, so a bath authored at
    rotation 90 was graded as a 59"-wide EAST/WEST box (the K-5713-W1 then). A zone drawn to the phantom PASSED
    while running under the actual tub, which is the dangerous half of that defect."""
    model = _model()
    tub = _canvas(model, "FX-M-BATH2-TUB")
    assert tub.rotation_degrees == 90.0
    x0, y0, x1, y1 = Polygon(tub.footprint).bounds
    assert round((x1 - x0) / M_PER_IN, 2) == 32.0       # 32" ACROSS, not 60"
    assert round((y1 - y0) / M_PER_IN, 2) == 60.0


# --- the joists under the bath ---------------------------------------------------------

def _blocks_by_station(floor):
    """Blocking grouped by its axis (x) station — the bath's is at 74.56", the
    WashTower's at 150". Every invariant below is per-station: two entries at the
    same joist line but different stations SHARE that line's bays legitimately."""
    out: dict[float, list] = {}
    for member in floor.members:
        if member.category == "blocking":
            out.setdefault(round(member.p0[0] / M_PER_IN, 2), []).append(member)
    return out


def test_the_filled_bath_is_answered_with_blocking_and_one_sister():
    """plans/TODO.md's 60 psf item. Four full-depth blocks and one sister ply."""
    model = _model()
    floor = next(f for f in model.floors if f.tag == "FS-M-WEST")
    blocks = _blocks_by_station(floor)[74.56]
    sisters = [m for m in floor.members if m.category == "sister_joist"]
    assert len(blocks) == 4
    assert len(sisters) == 1
    # 17.79', not the 18'-0" bearing grid: the joist it doubles starts behind the rim board
    # and takes 2" of the x=18' plate (1.75" -> 215.25"), and the sister is cut to the joist
    # (``resolve/floor_ends.py``).
    assert round(sisters[0].length_m / 0.3048, 2) == 17.79, "a sister must run the whole span"


def test_the_blocks_tile_the_bays_and_do_not_overlap_the_sister():
    """`_reinforcement_members` blocks to the joist line on BOTH sides of each entry, so two
    entries 16" apart would double-block the bay between them and a free-standing sister
    would land in a bay something else already blocks. `structural.member_interference`
    FAILs on either. Two entries 32" apart, sister riding one of them, is what avoids it.

    **A BORE BOX IS NOT A BLOCK AND IS SKIPPED.** Since 2026-09-19 the sauna supply pair
    rides the raised cold band, inside the joists, and bores the x=18' bearing-line block at
    y~6'-6"; the resolver replaces that block with a headered box whose `-rail-top` and
    `-rail-bottom` legitimately share one y span because they are stacked in Z. This test is
    about two `JoistReinforcement` entries double-blocking one bay, which is a plan
    question, and reading a bore box's two rails as overlapping blocks answers a different
    one. The invariant it exists for is unchanged.
    """
    model = _model()
    floor = next(f for f in model.floors if f.tag == "FS-M-WEST")
    sister_y = next(m for m in floor.members if m.category == "sister_joist").p0[1] / M_PER_IN
    by_station = _blocks_by_station(floor)
    for station, members in by_station.items():
        members = [m for m in members
                   if not any(part in m.child_key
                              for part in ("-rail-", "-cheek-", "-header-"))]
        spans = sorted((min(m.p0[1], m.p1[1]) / M_PER_IN, max(m.p0[1], m.p1[1]) / M_PER_IN)
                       for m in members)
        for (_, prev_hi), (next_lo, _) in pairwise(spans):
            assert next_lo >= prev_hi, f"blocking must tile the bays, never overlap @{station}"
        for lo, hi in spans:
            assert not (lo < sister_y < hi), f"the sister ply sits in a blocked bay @{station}"
    # And the bath's own station spans the tub, 59 11/16" across four joist lines.
    bath = sorted((min(m.p0[1], m.p1[1]) / M_PER_IN, max(m.p0[1], m.p1[1]) / M_PER_IN)
                  for m in by_station[74.56])
    assert bath[0][0] < 194.0 and bath[-1][1] > 254.0


def test_the_washtower_is_blocked_at_its_own_station_and_gets_no_second_sister():
    """FX-M-LAUNDRY stands at (143.25", 236.64"), whose nearest joist line is the same
    y=240" the bath sisters — and a sister runs the WHOLE joist, so the doubled line is
    already under the machine. What it lacked was blocking at its own station: the bath's
    four blocks all sit at x=74.56", 69" west. This is a vibration entry (a ~20 Hz spin
    cycle at midspan), not a strength one, so ``plies=1`` asks for no ply and tops up
    nothing — it rides the bath entry's finished cluster, which is also why it has to stay
    LAST in ``_WEST_FLOOR_REINFORCEMENT``: ahead of the y=240" bath entry it would cut its
    blocks against a bare joist and the ply would be laid through them."""
    model = _model()
    floor = next(f for f in model.floors if f.tag == "FS-M-WEST")
    laundry_x = _element(_plan(), "main", "FX-M-LAUNDRY").position.xy_m[0] / M_PER_IN
    # ``_LAUNDRY_X`` (params/main_deck.py) is a plan constant tracking this machine's
    # centre. It is a constant, not a derivation, so this asks which station is under the
    # machine rather than keying on its centre to the hundredth — a machine that drifts an
    # inch in the UI does not move the blocking, and does not have to.
    stations = _blocks_by_station(floor)
    station = min(stations, key=lambda x: abs(x - laundry_x))
    assert abs(station - laundry_x) < 13.5, "no blocking station under the WashTower"
    # A partition's own block (`partition-block-<wall>`, here W-B-BT-N's at y~152", 2026-11-25)
    # shares the x line by coincidence; it is the wall's, not the reinforcement's.
    blocks = [m for m in stations[station] if not m.child_key.startswith("partition-block-")]
    assert len(blocks) == 2, "one block to the joist line on each side, no more"
    assert len([m for m in floor.members if m.category == "sister_joist"]) == 1

    # They bracket the machine's 32 3/4" depth (y 222.2"..254.9") across the 240" line.
    lo = min(min(m.p0[1], m.p1[1]) for m in blocks) / M_PER_IN
    hi = max(max(m.p0[1], m.p1[1]) for m in blocks) / M_PER_IN
    assert lo < 226.0 and hi > 254.0

    # And the block on the sister's side is cut against the finished CLUSTER face, not the
    # bare joist — 2 5/16" further out, the TJI 230 ply width the cluster grew by.
    assert round(min(y for m in blocks for y in (m.p0[1], m.p1[1])
                     if y / M_PER_IN > 240.0) / M_PER_IN, 2) == 243.47


def test_the_sister_stays_clear_of_the_tub_drain():
    """It is on the 240" line rather than the 224" one for exactly this reason:
    PR-B-TUB2-DRAIN drops in the 224"..240" bay."""
    model = _model()
    floor = next(f for f in model.floors if f.tag == "FS-M-WEST")
    sister_y = next(m for m in floor.members if m.category == "sister_joist").p0[1] / M_PER_IN
    drain_y = _element(_plan(), "main", "FX-M-BATH2-TUB").drain_position.xy_m[1] / M_PER_IN
    assert abs(sister_y - drain_y) > 6.0
