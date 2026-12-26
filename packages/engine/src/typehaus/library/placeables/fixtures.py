"""Shared plumbing-fixture catalog.

Tags are unique across the merged catalogs, enforced by ``integrity.duplicate_catalog_tag``.

A fixture's ``height`` is its **overall** height including the spout, because the generated
symbol keeps every part inside the declared box. That is why a lavatory is 40" and not 36" —
the deck plane lands where the counter is, and the faucet occupies the band above it.
"""

from __future__ import annotations

from typehaus.library.placeables._zones import front_zone
from typehaus.library.placeables.ports import water_stubs
from typehaus.library.symbols.yard_hydrant_config import Y34SS
from typehaus.model import (
    ClearancePolicy,
    ClearanceZone,
    FixtureType,
    Footprint2D,
    Mount,
    MountKind,
    PortCertainty,
    Service,
    ServicePort,
    ShowerEnclosure,
    ft,
    inch,
    m,
    pt,
)
from typehaus.model.placeable_symbols._wall_hydrant_config import MODEL_19
from typehaus.quantities import Length

REFERENCE = "Residential planning allowance; final fixture selection by owner."

# The code envelope is measured independently of the bowl: 15" from the water-closet
# centreline to each side and 24" clear in front.  Keeping this as a separate polygon means
# a product can use its actual manufactured footprint instead of pretending that the code
# envelope is the fixture's size.
#
# ** THE FRONT DIMENSION IS 24", NOT IRC P2705.1's 21", AND IN MINNESOTA THAT IS NOT A
# CHOICE. ** The chain: Minn. R. 1309.0010 subp. 3.D deletes
# IRC chapters 25-33 outright (P2904 is the only survivor), and Minn. R. 1309.0307 replaces
# R307.1 with one sentence — "Plumbing fixtures shall be installed in accordance with
# Minnesota Rules, chapter 4714". 4714.0050 adopts the 2018 UPC, and chapter 4714 contains
# no amendment to section 402 (its Chapter 4 parts are .0405 and up; there is no 4714.0402),
# so UPC 402.5 stands unamended: "No water closet ... shall be set closer than fifteen (15)
# inches from its center to any side wall or obstruction ... The clear space in front of any
# water closet or bidet shall be not less than twenty-four (24) inches." Anoka's and
# Farmington's residential bathroom handouts both print 15"/24" and cite 402.5. The 21"
# figure is IRC's, and the 21" *dwelling-unit exception* people cite for it is a Washington
# state amendment, not a Minnesota one.
#
# The side dimension is 15" in both codes and does not move. UPC's other number, 30", is
# centre-to-centre between two adjacent similar fixtures, NOT a compartment width — the 30"
# alcove this polygon draws is the 15"+15" restated, which is the same in either code.
#
# Cite as UPC 402.5: a sheet adds the place's own words. ``code_profile`` is what gates this
# zone: a house that sets no ``active_code_profile`` has it dropped in
# ``resolve/placeables.py::_resolved_clearance_zones`` and is graded against nothing.
WATER_CLOSET_SIDE_CLEARANCE = ft(1, 3)
WATER_CLOSET_FRONT_CLEARANCE = ft(2)
WATER_CLOSET_CODE_PROFILE = "MN/IRC"


def water_closet_required_clearance(depth) -> ClearanceZone:
    """Return the MN/IRC code envelope around a bowl facing local ``-y``."""
    half_depth = depth.meters / 2
    half_width = WATER_CLOSET_SIDE_CLEARANCE.meters
    front = half_depth + WATER_CLOSET_FRONT_CLEARANCE.meters
    return ClearanceZone(
        footprint=Footprint2D(points=(
            pt(m(-half_width), m(-front)), pt(m(half_width), m(-front)),
            pt(m(half_width), m(half_depth)), pt(m(-half_width), m(half_depth)),
        )),
        purpose="water-closet clearance", policy=ClearancePolicy.REQUIRED,
        source="UPC 402.5: 15 in from the centreline to any side "
               "wall or obstruction, 24 in clear in front of the water closet",
        code_profile=WATER_CLOSET_CODE_PROFILE,
    )



def _drain(x: float, y: float, z: float, size: float, down: bool, notes: str,
           certainty: PortCertainty = PortCertainty.APPROXIMATE) -> tuple[ServicePort, ...]:
    """One DRAIN port, inches in the product frame (+y is the back)."""
    return (ServicePort(tag="DRAIN", service=Service.DRAIN,
                        position=(inch(x), inch(y), inch(z)), connection_size=inch(size),
                        direction=(0, 0, -1) if down else (0, 1, 0), certainty=certainty,
                        notes=notes),)


#: No source: a common height for a lavatory's wall outlet, a placeholder until one is bought.
LAV_OUTLET_AFF_IN = 20.0
_LAV_OUTLET = ('Nominal, no source: 1 1/2" wall outlet on the basin centerline, 20" '
               "above the floor. Confirm on the vanity and trap bought.")


def lav_drain(depth: float, mount: float = 0.0) -> tuple[ServicePort, ...]:
    """The nominal wall outlet of a one-basin lav ``depth`` deep, hung ``mount`` up, inches."""
    return _drain(0.0, depth / 2.0, LAV_OUTLET_AFF_IN - mount, 1.5, False, _LAV_OUTLET)


#: 8 1/4" off the end framing and 14 5/8" off the back framing of a 60 x 30 alcove.
def _tub_drain(right: bool = False) -> tuple[ServicePort, ...]:
    return _drain(21.75 if right else -21.75, 0.375, 0.0, 1.5, True,
                  "Nominal: Sterling 71370116 (left) / 71370126 (right) spec sheets, 5-6-2020, "
                  "p.2, drain 8 1/4\" from the end studs and 14 5/8\" from the back studs, "
                  "https://resources.kohler.com/plumbing/sterling/pdf/71370126_spec.pdf. "
                  "Confirm on the tub bought.")


#: Supply stubs. Stated as nominal: the types name no product.
_WC_STUB = ('Nominal supply stub as Kohler Highline K-3999 spec sheet p.3 (watermarked '
            'discontinued): 4 1/2" left of centre, 5" above the finished floor, '
            'https://techcomm.kohler.com/techcomm/pdf/K-3999_spec_US-CA_Kohler_en.pdf. '
            'Confirm on the toilet bought.')
LAV_STUB_AFF_IN = 20.0
LAV_STUB_NOTE = ('Nominal stubs, no maker rough-in for this unit: hot left, cold right, 4" each '
                 'side, 14" below a 34" rim (20" AFF), as Kohler Caxton K-2210 spec sheet p.3, '
                 'https://techcomm.kohler.com/techcomm/pdf/K-2210_spec_US-CA_Kohler_en.pdf. '
                 'Confirm on the unit bought.')


def _shower_stubs(x_in: float, y_in: float, z_in: float, out: int) -> tuple[ServicePort, ...]:
    """Valve inlets 1 3/4" behind the end wall at ``x_in``; ``out`` = the end, -1 or +1."""
    return tuple(ServicePort(
        tag=tag, service=service, position=(inch(x_in), inch(y_in + out * side * 2), inch(z_in)),
        connection_size=inch(0.5), direction=(0, out * side, 0), notes=_VALVE_STUB,
    ) for tag, service, side in (("VALVE-HOT", Service.WATER_HOT, 1),
                                 ("VALVE-COLD", Service.WATER_COLD, -1)))


_VALVE_STUB = ('Nominal valve inlets: the end wall is a house choice, +/-2" either side and '
               '1 3/4" into the wall (Delta R10000 envelope). Height: showers 48" (Moen '
               'INS2150D p.4: 45"-48" above the stall floor); tub 30", the reference houses\' '
               'setout (Moen draws 32" above the basin floor), '
               'https://assets.moen.com/shared/docs/instruction-sheets/ins2150d.pdf.')


# The tank stands against the finished wall, so 12" rough is 12" from the back of the footprint.
TOILET = FixtureType(
    tag="FX-TOILET-STD", name="Water closet", footprint=(ft(1, 8), ft(2, 4)), height=ft(2, 6),
    plan_symbol="toilet", source=REFERENCE, basin=False,
    needs=frozenset({Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=_drain(0.0, 2.0, 0.0, 3.0, True,
                 'The 12" rough-in this type is: flange 12" from the finished wall '
                 "(as Kohler Highline K-3999 spec sheet, 6-8-2024).", PortCertainty.EXACT) + (
        ServicePort(tag="STUB-WATER_COLD", service=Service.WATER_COLD,
                    position=(inch(-4.5), inch(14), inch(5)), connection_size=inch(0.5),
                    direction=(0, 1, 0), notes=_WC_STUB),),
    clearances=(water_closet_required_clearance(ft(2, 4)),),
)
LAVATORY = FixtureType(
    tag="FX-LAV-24", name="Lavatory", footprint=(ft(2), ft(1, 8)), height=ft(3, 4),
    plan_symbol="lavatory", source=REFERENCE, basin=True,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=lav_drain(20.0),
)
VANITY = FixtureType(
    tag="FX-VANITY-36", name="Vanity with sink", footprint=(ft(3), ft(1, 9)), height=ft(3, 6),
    plan_symbol="vanity", source=REFERENCE, basin=True,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=lav_drain(21.0),
    clearances=(front_zone(ft(3), ft(1, 9), ft(1, 9), "lavatory front clearance"),),
)
TUB = FixtureType(
    tag="FX-TUB-60", name="Alcove bathtub", footprint=(ft(5), ft(2, 6)), height=ft(1, 8),
    plan_symbol="tub", source=REFERENCE, basin=False,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=_tub_drain(),
)
# A tub-shower is one fixture, not a tub with a shower placed on top of it: the same 60x30
# alcove, but the type's height is the surround (7', matching SHOWER) rather than the tub
# rim, because that is what has to clear a sloped ceiling and what the ``tub-shower`` symbol
# carries its head and valve on.
TUB_SHOWER = FixtureType(
    tag="FX-TUBSHOWER-60", name="Alcove tub-shower", footprint=(ft(5), ft(2, 6)), height=ft(7),
    plan_symbol="tub-shower", source=REFERENCE, basin=False,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=_tub_drain(),
)
# The same alcove with its plumbing wall on the right, facing it; opt-in.
TUB_SHOWER_RIGHT = TUB_SHOWER.model_copy(update={
    "tag": "FX-TUBSHOWER-60-RIGHT", "name": "Alcove tub-shower, right drain",
    "ports": (*_tub_drain(right=True), *_shower_stubs(31.75, 0.375, 30, 1))})
SHOWER = FixtureType(
    tag="FX-SHOWER-36", name="Shower", footprint=(ft(3), ft(3)), height=ft(7),
    plan_symbol="shower", source=REFERENCE, basin=False,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=(*_drain(0.0, 0.0, 0.0, 2.0, True,
                   "Nominal: center drain, as Sterling Ensemble 72161100 (3-20-2020). "
                   "Confirm on the base bought."),
           *_shower_stubs(19.75, 0.0, 48, 1)),
)
# A 60 x 32 alcove pan (end drain) for a walk-in shower; opt-in, not in STARTER_FIXTURE_TYPES.
SHOWER_60X32 = FixtureType(
    tag="FX-SHOWER-60X32", name="Alcove shower, 60 x 32", footprint=(ft(5), ft(2, 8)),
    height=ft(7), plan_symbol="shower-left-drain", source=REFERENCE, basin=False,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    ports=(*_drain(-18.75, 0.75, 0.0, 2.0, True,
                   "Nominal: Kohler Rely K-8459 spec sheet (6-10-2024), left drain 11 1/4\" "
                   "from the end and 15 1/4\" from the back wall. Confirm on the base bought."),
           *_shower_stubs(-31.75, 0.0, 48, -1)),
)


def _enclosed(base: FixtureType, kind: str, words: str,
              enclosure: ShowerEnclosure) -> FixtureType:
    return base.model_copy(update={"tag": f"{base.tag}-{kind}", "name": f"{base.name}, {words}",
                                   "shower_enclosure": enclosure})


def _curtain(base: FixtureType, clear: Length) -> FixtureType:
    return _enclosed(base, "CURTAIN", "curtain", ShowerEnclosure(
        kind="curtain", entry_edge="-y", clear_opening=clear))


# The same units with what closes them: the bare rows above name no enclosure, so their door
# clearance is UNKNOWN until a house picks. Openings are the alcove less its returns, and the
# glass door is a nominal 26" leaf beside a fixed strip: read both off the door bought. Opt-in.
SHOWER_ENCLOSED_TYPES = (
    _curtain(TUB_SHOWER, inch(57)), _curtain(TUB_SHOWER_RIGHT, inch(57)),
    _curtain(SHOWER, inch(33)), _curtain(SHOWER_60X32, inch(57)),
    _enclosed(SHOWER, "GLASS", "hinged glass door", ShowerEnclosure(
        kind="hinged", entry_edge="-y", clear_opening=inch(25), leaf_width=inch(26),
        hinge="left", hinge_inset=inch(1.5))),
)
# A drop-in sink's bowls hang below its deck, so the mount elevation puts that deck at the
# standard 36" counter height rather than leaving the fixture sitting on the floor. The
# ``kitchen-sink`` symbol puts its deck at half the type's height — 9" of bowl below, 9" of
# gooseneck above — so 36" - 9" = 27" is the mount that lands the rim on the countertop.
KITCHEN_SINK = FixtureType(
    tag="FX-KITCHEN-SINK-33", name="Double-bowl kitchen sink", footprint=(ft(2, 9), ft(1, 10)),
    height=ft(1, 6), plan_symbol="kitchen-sink", source=REFERENCE, basin=False, kitchen_outlet=True,
    mount=Mount(kind=MountKind.WALL, elevation=inch(27)),
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
)

# A floor drain is a fixture in the schedule's sense — it traps, it drains, it vents, it has
# to be located — but it is not a *served* fixture: nothing supplies it, so ``needs`` carries
# neither WATER_COLD nor WATER_HOT and the supply checks correctly leave it alone (the same
# asymmetry FX-HYDRANT-Y34SS has in the other direction). Footprint is the strainer flange a
# plan can draw; ``height`` is only how far that flange stands above the finish floor, because
# everything else about the fixture is below it and is PipeRun geometry rather than massing.
#
# No trap primer is declared: this type exists for wet-room floors that see water in normal
# use, where the trap seal is maintained by use. A floor drain in a room that stays dry for
# months (a mechanical room) wants a primer line, which would be a different type.
FLOOR_DRAIN = FixtureType(
    tag="FX-FLOOR-DRAIN", name="Floor drain", footprint=(inch(6), inch(6)), height=inch(0.5),
    plan_symbol="floor-drain", basin=False,
    needs=frozenset({Service.DRAIN, Service.VENT}),
    # The body is the floor penetration: its outlet drops straight under the strainer.
    ports=(ServicePort(tag="DRAIN", service=Service.DRAIN, position=(inch(0), inch(0), inch(0)),
                       connection_size=inch(2), direction=(0, 0, -1),
                       certainty=PortCertainty.EXACT,
                       notes="2\" outlet under the strainer centre, at the finish floor"),),
    source='6" square adjustable strainer over a 2" cast body with an integral trap; final '
           "selection by owner. Set the strainer flush with the finish floor at the low "
           "point of the slope, and coordinate the flange with the waterproofing membrane's "
           "clamping ring.",
)

# --- compact bathroom class ---------------------------------------------------------
# A powder room too small for the standard pair is not a catlin problem: a wall-hung WC on
# an in-wall carrier plus an 18" lavatory is the standard answer, so both are shared types
# rather than house-local ones.
#
# ** THE WASTE IS A 3" DROP THROUGH THE FLOOR *INSIDE THE WALL*, NOT A CLOSET FLANGE. **
# This is the whole reason the type carries ``ports``, and it is the thing a plan gets
# wrong. Three separate mistakes are all ruled out by the numbers below:
#
#   * **Size.** A residential in-wall carrier connects at 3" (Geberit Duofix calls out
#     "3" pipe (90 mm)" at the waste and 2" at the vent; TOTO DuoFit WT171M/WT172M is the
#     same Ø90 mm outlet). 3" is also the MN minimum — Minn. R. 4714.0702 Table 702.1 gives
#     a 1.6 gpf water closet a 3" minimum trap size at 3.0 DFU private — so a wall-hung WC
#     is a 3" branch, never a 1 1/2"/2" one and never a bare tee off the 4" building drain.
#     (The 4.375"/110 mm fittings in Geberit's table are for floor-mount BACK-OUTLET bowls,
#     a different product.) Cast-iron commercial carriers — Zurn Z1203-N, Smith 0210 —
#     ship 4" but catalogue a 3" variant (Z1203-NL3); they also want a 14" chase, which is
#     why they are not the residential detail.
#   * **Plan position.** The drop is on the BOWL'S OWN CENTRELINE but 1 3/4" behind the
#     front of the carrier frame (TOTO SS-01413/SS-01448 dimension it as "Drain Hole C/L:
#     1-3/4" from front of frame"), and the finished wall covering stands another 1/2"-2"
#     in front of the frame. That puts it ~2 1/4"-3 3/4" behind the finished wall face —
#     inside the stud bay, not under the china. ``_expected_drain_point``'s convention
#     branch (no WATER_HOT => drain under the footprint) is therefore WRONG for this type,
#     which is why an instance must author ``drain_position``; the waste port below is the
#     type's statement of where that point belongs relative to the bowl.
#   * **Elevation.** The bowl's trap is integral and sits above the floor, so there is no
#     floor trap and no closet bend at deck level: the stub turns down inside the frame and
#     the long-turn happens BELOW the deck, in the joist bay. A run whose first vertex is at
#     the fixture's own position and whose first invert is under the finished floor is
#     describing a floor-mounted WC, whatever type the fixture references.
#
# ``mount`` puts the china on the wall rather than the floor: 15" finished rim height, the
# standard (non-ADA) setting and the low end of the 15"-19" range every in-wall frame
# publishes — so the body spans 1 3/8" to 15" above the floor and nothing stands on it.
# The tank is not in ``height`` at all, because the tank is in the wall.
#
# Framing depth is a real constraint on specifying this type: a 2x4 (3 1/2") bay is the
# manufacturers' minimum and needs their 2x4 outlet kit, because 3" DWV is 3.5" OD and
# 90 mm HDPE is 3.54" — the pipe is as wide as the cavity. A 2x6 (5 1/2") bay is the
# comfortable detail and the only one that takes Geberit's LH/RH horizontal offset
# connectors. Grade the host wall against ``advisory.wet_wall_depth`` before using this.
#
# Sources: Geberit GNA7225 (Duofix 2x4, 111.798.00.1) and GNA7274 (optional waste fittings);
# TOTO SS-01413 (WT172M) / SS-01448 (WT171M); Zurn Specification Drainage Engineering Guide,
# carrier systems; Minn. R. 4714.0702 Table 702.1.
TOILET_WALL_HUNG = FixtureType(
    tag="FX-TOILET-WH", name="Wall-hung water closet (compact)",
    footprint=(inch(15), inch(19.3)), height=inch(13.625),
    plan_symbol="toilet-wall-hung", basin=False,
    needs=frozenset({Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    clearances=(water_closet_required_clearance(inch(19.3)),),
    mount=Mount(kind=MountKind.WALL, elevation=inch(1.375)),
    # Geberit's Duofix element is 500 mm (19 11/16") wide across the frame's uprights, and
    # TOTO's DuoFit is within an eighth of it, so the clear bay between the flanking studs
    # is the real constraint on where this fixture can go — not the china's 15" footprint.
    # 19.75" rounds Geberit's 500 mm up to the nearest sixteenth. ``framing/carriers.py``
    # turns this into a stud keepout and frames the bay; nothing else in the catalog sets it.
    carrier_bay_width=inch(19.75),
    # Local product frame: the bowl faces -y (the clearance zone above is drawn that way),
    # so +y is into the wall and the back of the china is at +9.65" (half of 19.3"). The
    # waste and vent are both a further 2 1/4" back — 1/2" of gypsum plus the frame's own
    # 1 3/4" — which is 11.9" from the bowl centre. Port z is from the body base, which the
    # mount sets 1 3/8" over the floor, so every height below subtracts it.
    ports=(
        # z=-1 3/8": the drop crosses the floor plane here. This is the point a ``drain_position``
        # override and any sleeve/joist-bay penetration must land on.
        ServicePort(tag="waste", service=Service.DRAIN,
                    position=(inch(0), inch(11.9), inch(-1.375)), connection_size=inch(3),
                    notes="3\" (90 mm) vertical drop through the deck inside the carrier "
                          "frame; the long-turn to the branch is below the floor"),
        # The individual vent is a tapping ON the waste fitting, just above the bend — 2" NH
        # on a Zurn carrier, 2" NPTF on the Geberit cast-iron bend — so it rises in the same
        # bay the drop falls in, not in whatever chase the room happens to have.
        ServicePort(tag="vent", service=Service.VENT,
                    position=(inch(0), inch(11.9), inch(2.625)), connection_size=inch(2),
                    notes="2\" vent takeoff integral to the carrier's waste fitting"),
        # Behind the actuator plate, which is the only opening in the finished wall: Geberit
        # puts that opening 26 3/8" above the base of the frame, and the angle stop is
        # reached through it. Concealed but accessible, which is what UPC 402.4 is after.
        ServicePort(tag="cold", service=Service.WATER_COLD,
                    position=(inch(0), inch(11.9), inch(25)), connection_size=inch(0.5),
                    notes="1/2\" fill supply to the concealed tank, with its angle stop "
                          "reached through the actuator-plate opening"),
    ),
    source='TOTO RP compact wall-hung class, 15" x 19.3" china on a Geberit Duofix / TOTO '
           'DuoFit class in-wall carrier: 3" (90 mm) waste dropping through the deck '
           '1 3/4" behind the frame face, 2" vent takeoff at the fitting, 1/2" fill to the '
           'concealed tank, 15" finished rim height (frames adjust 15"-19"). Needs a '
           '3 1/2" bay as an absolute minimum and wants a 5 1/2" one.',
)
LAVATORY_COMPACT = FixtureType(
    tag="FX-LAV-COMPACT", name="Compact lavatory", footprint=(ft(1, 6), inch(14)),
    height=ft(2, 10), plan_symbol="lavatory", basin=True,
    # VENT belongs here: a fixture that drains is vented, and leaving VENT off does not make
    # the vent unnecessary, only unchecked. `mep.trap_arm_length` walks DRAIN fixtures, so it
    # would ask for this lavatory's vent, while `mep.vent_reachability`, which walks VENT
    # fixtures, would skip it entirely without this flag.
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    source='Compact powder-room lavatory, 18" x 14"; final fixture selection by owner.',
)
# The point of this type is what is *not* in ``needs``: only WATER_COLD. A frost-free
# hydrant drains through its own weep at the buried shutoff, not into the sanitary system,
# so the sleeve check correctly declines to demand a drain sleeve for it. The envelope
# is the closed product above grade, including its lever and bare hose nozzle.
WALL_HYDRANT = FixtureType(
    tag="FX-HYDRANT-Y34SS", name='Woodford Y34-6-SS frost-free yard hydrant, 3/4" inlet',
    footprint=(inch(Y34SS.width), inch(Y34SS.depth)),
    height=inch(Y34SS.height), plan_symbol="woodford-y34ss",
    basin=False,
    needs=frozenset({Service.WATER_COLD}),
    hose_outlet=(inch(0), inch(-Y34SS.nozzle_forward), inch(Y34SS.nozzle_height)),
    bury_depth=ft(6),
    # The inlet is the buried valve foot, one bury length below grade. APPROXIMATE because
    # a plan may draw the barrel as its supply's terminal standpipe (catlin does, and
    # `mep.hydrant_freeze_depth` exempts it), so the run ends on the upper barrel, not here.
    ports=(ServicePort(tag="inlet", service=Service.WATER_COLD,
                       position=(inch(0), inch(0), ft(-6)), connection_size=inch(0.75),
                       direction=(0, 0, -1),
                       notes="3/4\" inlet at the valve foot, 6' bury"),),
    source='Woodford Y34-6-SS yard hydrant: 1-inch 304 stainless casing, 3/4-inch inlet '
           'and brass hose nozzle; 6-foot bury. Nozzle 27 1/2 inches above grade, closed '
           'lever 36 1/2 inches above grade (Woodford Y34.111 Rev. 9/25). Specify the '
           "manufacturer's supplemental epoxy coating over the buried barrel where the "
           "floor runs salt slush (the standard finish is not rated for chloride "
           "immersion), and a screw-on hose-bib vacuum breaker on the outlet — required "
           "backflow protection for a hose connection.",
)
# The other way to make a hydrant frost-free, and the one a wall in a heated building
# allows: a Woodford Model 19. ``WALL_HYDRANT`` above is a *yard* hydrant: its seat is 6'
# down, below the frost line, and the barrel drains to it. This one's seat is at the inboard
# end of the barrel,
# inside the conditioned envelope, and the barrel pitches outward so it drains itself the
# moment the handle closes. There is no bury depth to specify because there is no bury —
# which is why ``mep.hydrant_freeze_depth`` exempts these and
# ``mep.exterior_hydrant_protection`` grades them on the penetration instead.
#
# What that trades away is the wall it goes through. A metal tube from outside air to inside
# air is a thermal bridge, so the installation is as much of the product as the hydrant is:
# transition to PEX at the seat rather than continuing in metal, sleeve the barrel, and seal
# the hole with a gasket, a bracket and closed-cell foam. Those parts ride the
# ``PipeAccessory(PENETRATION_SEAL)`` at each hydrant, not this type — the same hydrant
# through a different wall takes a different kit.
#
# The barrel axis stays at 24" above the deck; the body base is lower by the
# modeled axis offset. The rear footprint edge is the inlet, 10.25" behind the flange.
WALL_HYDRANT_SELF_DRAINING = FixtureType(
    tag="FX-HYDRANT-SD34", name='Self-draining frost-free wall hydrant, 3/4", anti-siphon',
    footprint=(inch(MODEL_19.width), inch(MODEL_19.depth)),
    height=inch(MODEL_19.height), plan_symbol="hydrant",
    basin=False,
    needs=frozenset({Service.WATER_COLD}),
    mount=Mount(kind=MountKind.WALL, elevation=inch(24 - MODEL_19.barrel_axis_height)),
    integral_vacuum_breaker=True,
    # The seat is one barrel length inboard, and the barrel is chosen per wall stack.
    ports=(ServicePort(tag="inlet", service=Service.WATER_COLD,
                       position=(inch(0), inch(MODEL_19.depth / 2),
                                 inch(MODEL_19.barrel_axis_height)),
                       connection_size=inch(0.75),
                       direction=(0, 1, 0),
                       notes="3/4\" NPT seat at the inboard end of the barrel; its depth "
                             "behind the escutcheon is the barrel length the wall takes"),),
    source="Woodford Model 19 self-draining frost-free wall faucet, 3/4\" NPT inlet, MHT "
           "outlet, integral anti-siphon vacuum breaker (ASSE 1019 Type C), barrel length chosen "
           "for the wall stack it passes (here 2x6 + 4\" continuous exterior insulation + "
           "rainscreen ~= 10\"). The breaker ships on the faucet body — do not schedule a "
           "second, screw-on one. The seat sits inside the conditioned envelope and the "
           "barrel pitches outward to drain; specify the PEX transition at the seat, a "
           "sleeve over the barrel, and the manufacturer's gasketed escutcheon over a "
           "foamed penetration.",
)

# --- laundry ------------------------------------------------------------------------
# The freestanding utility tub: a deep single basin in its own cabinet, standing on the floor
# rather than dropped into a counter, which is why it is a fixture with a plinth and not a
# sink plus a ``sink-base``.
#
# ``height`` is 43" and the cabinet is 34". That is not a contradiction, it is this module's
# stated convention (see the docstring): the declared box has to contain the spout, and a
# laundry faucet is a tall gooseneck standing 9" over the rim so a bucket fits under it. The
# ``laundry-sink`` symbol puts its deck at 34/43 of the declared height, so the rim lands at
# the cabinet's real 34" and the faucet occupies the band above.
#
# Its ``DRAIN``/``VENT`` pair is what lets it serve as an indirect-waste receptor: an air-gapped
# condensate or appliance discharge wants a *trapped* receptor that sees water in normal use,
# which a laundry tub is and a finished-room lavatory is not.
LAUNDRY_SINK = FixtureType(
    tag="FX-LAUNDRY-SINK-24", name="Laundry utility sink with cabinet",
    footprint=(inch(24), inch(21)), height=inch(43), plan_symbol="laundry-sink",
    # Not a lavatory: 210.52(D) is a basin rule and a laundry tub is served by 210.52(F).
    basin=False,
    needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
    source='Glacier Bay QL033Y class: 24" x 21" x 34" stainless laundry tub in a white '
           'cabinet, with faucet. The 43" declared height is the box including the '
           "gooseneck; the rim is at 34\". Final fixture selection by owner.",
)

STARTER_FIXTURE_TYPES = (TOILET, LAVATORY, VANITY, TUB, TUB_SHOWER, SHOWER, KITCHEN_SINK,
                         FLOOR_DRAIN, TOILET_WALL_HUNG, LAVATORY_COMPACT, WALL_HYDRANT,
                         WALL_HYDRANT_SELF_DRAINING, LAUNDRY_SINK)


# --- vanity ladder ----------------------------------------------------------------------
#
# Sink-base vanities at the stock widths (24/30/36/48/60). ``-SHALLOW`` is 18" deep — the depth
# the boxed big-box combos (cabinet and top together) come in — and ``-SINGLE`` 21". The 21"
# front zone is a design convention, not a code minimum: UPC 402.5 names water closets and
# bidets only. No product: a house names its own with ``model_copy(update={"product_ref": ...})``.
# Opt-in (``VANITY_TYPES``), not in STARTER_FIXTURE_TYPES.
_VANITY_SOURCE = ('Vanity sink base with a one-piece top and integral bowl, finished counter '
                  '36" (NKBA Bathroom Planning Guideline 7 allows 32"-43")')


def _vanity(width: int, depth: int, name: str, kind: str) -> FixtureType:
    return FixtureType(
        tag=f"FX-VANITY-{width}-{kind}", name=name,
        footprint=(inch(width), inch(depth)), height=inch(41.5),
        plan_symbol="vanity", basin=True,
        needs=frozenset({Service.WATER_HOT, Service.WATER_COLD, Service.DRAIN, Service.VENT}),
        ports=(*lav_drain(depth),
               *water_stubs(depth / 2, LAV_STUB_AFF_IN, note=LAV_STUB_NOTE)),
        clearances=(front_zone(inch(width), inch(depth), inch(21), "lavatory front clearance"),),
        source=_VANITY_SOURCE,
    )


VANITY_24_SHALLOW = _vanity(24, 18, 'Vanity, 24" single basin, shallow', "SHALLOW")
VANITY_30_SHALLOW = _vanity(30, 18, 'Vanity, 30" single basin, shallow', "SHALLOW")
VANITY_30_SINGLE = _vanity(30, 21, 'Vanity, 30" single basin', "SINGLE")
VANITY_36_SHALLOW = _vanity(36, 18, 'Vanity, 36" single basin, shallow', "SHALLOW")
VANITY_48_SINGLE = _vanity(48, 21, 'Vanity, 48" single basin with drawer bank', "SINGLE")
VANITY_60_SINGLE = _vanity(60, 21, 'Vanity, 60" single basin with two drawer banks', "SINGLE")
VANITY_TYPES = (VANITY_24_SHALLOW, VANITY_30_SHALLOW, VANITY_30_SINGLE, VANITY_36_SHALLOW,
                VANITY_48_SINGLE, VANITY_60_SINGLE)
