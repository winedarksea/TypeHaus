"""Closed enums shared across the element model."""

from __future__ import annotations

from enum import Enum, auto


class LayerFunction(Enum):
    """The role a layer plays in an assembly stack (ordered outboard-ish)."""

    STRUCTURE = "structure"
    SHEATHING = "sheathing"
    MEMBRANE = "membrane"
    #: A drained plane: a dimpled composite, a drainage board, a filtered aggregate face.
    #: **Not a MEMBRANE and not an AIRGAP**, and the distinction is what it exists for. A
    #: membrane STOPS water; this one MOVES it, and every retaining-wall calculation in this
    #: engine assumes something does — ``retaining_wall._one`` presumes "the drainage behind
    #: the wall works perfectly" and runs no hydrostatic case on the strength of it. Until
    #: 2026-09-14 that assumption pointed at nothing: ``SUNKEN_GARDEN_WALL`` had exactly two
    #: layers, wash and concrete, over 9.12 ft of retained face.
    #:
    #: An AIRGAP is the wrong spelling for it. A rainscreen cavity is ventilated to dry a
    #: cladding; a drainage plane is buried, carries water down a head of soil to a
    #: collector, and is the thing whose failure the blocked-drain case models.
    DRAINAGE = "drainage"
    INSULATION = "insulation"
    AIRGAP = "airgap"
    FURRING = "furring"
    CLADDING = "cladding"
    FINISH = "finish"


class LayerDatum(Enum):
    """What a :class:`~typehaus.model.assembly.LayerBound` measures from.

    An ``Assembly`` is a *type*: many walls share one, and it cannot know its own z. So a
    layer's vertical extent is stated against a datum the wall resolves, never as an
    absolute elevation. ``GRADE`` is the one that makes "above grade" expressible on a type
    at all, and it is what a foundation-protection band, a water table, or a splash course
    is actually described by on a drawing.

    ``LINE_BASE``/``LINE_TOP`` measure from the wall's *layout line* — the derived chain of
    collinear, stacked walls it belongs to (→ ``resolve/layout_lines.py``) — rather than from
    the wall itself. That is what makes a band describable against the *building*: brick
    coursing on a 2 2/3" module, or a siding band, runs grade to eave without the author
    chunking walls to match. The type/instance discipline this docstring defends is
    untouched: the assembly still knows no elevation, and it is still the wall that resolves
    the datum — now by asking its line instead of only itself. A band is clamped to its host
    wall either way, so a wall outside the band's reach simply carries no layer for it.
    """

    WALL_BASE = "wall_base"
    WALL_TOP = "wall_top"
    GRADE = "grade"
    LINE_BASE = "line_base"
    LINE_TOP = "line_top"


class ControlLayer(Enum):
    """Which building control layer(s) a layer provides (→ 11b continuity checks)."""

    AIR = "air"
    WATER = "water"
    VAPOR = "vapor"
    THERMAL = "thermal"
    #: Provides a DRAINED path, which is a different claim from stopping water. A layer may
    #: hold both — a composite with a bonded filter fabric drains and also protects the
    #: membrane behind it — and a layer may hold this one alone, which a free-draining
    #: aggregate face does.
    DRAINAGE = "drainage"


class JunctionPolicy(Enum):
    """How layers meet at a plan junction."""

    STRUCTURE_BUTTS_FINISH_WRAPS = auto()
    FINISH_BUTTS = auto()


class Occupancy(Enum):
    """Room occupancy — closed enum (feeds R310 egress + future ventilation, #41)."""

    BEDROOM = "bedroom"
    BATHROOM = "bathroom"
    KITCHEN = "kitchen"
    LIVING = "living"
    DINING = "dining"
    UTILITY = "utility"
    MECHANICAL = "mechanical"
    GARAGE = "garage"
    STORAGE = "storage"
    #: A closet (reach-in or walk-in, a pantry): NEC 210.12(B) names closets outright.
    CLOSET = "closet"
    HALLWAY = "hallway"
    #: An entry foyer, not part of a hallway: NEC 210.52(I) grades it by its own rule.
    FOYER = "foyer"
    STAIR = "stair"
    MEDIA = "media"
    OFFICE = "office"
    #: A habitable, non-sleeping room for craft or hobby work; graded as an office.
    HOBBY = "hobby"
    #: A finished, occupied closet fitted for desk work, too small to be a room: one of
    #: R202's "similar areas" that are not habitable space, so R304/R305 do not reach it.
    STUDY_CLOSET = "study_closet"
    LAUNDRY = "laundry"
    UNCONDITIONED = "unconditioned"


class ShelfProcurement(str, Enum):
    """How a :class:`ShelfBank`'s boards reach the project.

    A shelf's material and its fabrication are separate facts.  A factory shelf panel may
    be bought as a distinct order, included in a cabinet system, or a custom piece can go to
    the mill.  Treating every species-bearing shelf as the last case is what made ordinary
    builder shelving look like owner-milled stock.
    """

    PURCHASED_SEPARATELY = "purchased_separately"
    INCLUDED_IN_HOST = "included_in_host"
    CUSTOM_MILLED = "custom_milled"


# Sleeping rooms for R310 egress applicability.
SLEEPING_OCCUPANCIES = frozenset({Occupancy.BEDROOM})

#: Rooms whose ceiling is a service plane, not a finish: pipe, duct and raceway hang in the
#: open there by design, and no rule about a run crossing a finished volume applies. A fact
#: about the vocabulary rather than a list inside one check —
#: ``mep.run_in_finished_volume`` is the first consumer and will not be the last.
#:
#: Everything absent from this set is finished, including the ones it is tempting to add:
#: a hallway is a room people look up in, and a stairwell is the one place a bulkhead is at
#: head height. Both stay graded.
EXPOSED_SERVICE_OCCUPANCIES = frozenset({
    Occupancy.UTILITY, Occupancy.MECHANICAL, Occupancy.GARAGE,
    Occupancy.STORAGE, Occupancy.CLOSET, Occupancy.UNCONDITIONED,
})


class HumidityClass(Enum):
    """How wet a room's air is *run*, as a separate axis from :class:`Occupancy`.

    Occupancy describes use; this describes the vapour drive the room's own bounding
    assemblies have to survive. They are genuinely independent — a plant room held at 70%
    RH is an ``Occupancy.LIVING`` room and a sauna is an ``Occupancy.BATHROOM``, and it is
    this axis, not that one, that the showers, the sauna and the plant room share.

    ``WET`` is intermittent (a shower or a sauna session wets the room, then it dries);
    ``HUMID`` is continuous, which is the case with no drying window and so no forgiveness
    in the assembly behind the finish.
    """

    NORMAL = "normal"
    WET = "wet"
    HUMID = "humid"


# The design interior relative humidity each class is analysed at. ``NORMAL`` is absent on
# purpose: an ordinary room is analysed at the house's own
# ``Preferences.interior_relative_humidity``, which is a house-level decision, while these
# two are properties of how the room is operated. A room may still override its own number
# with ``Room.design_relative_humidity``.
#
# 0.55 for WET: a bathroom or a sauna spikes far above that during a session, but a Glaser
# walk is a steady-state screening tool and the steady state of an intermittently wet room
# is its daily mean, not its peak. 0.70 for HUMID is the plant-room setpoint itself,
# because there the peak *is* the steady state.
HUMIDITY_CLASS_DESIGN_RH: dict[HumidityClass, float] = {
    HumidityClass.WET: 0.55,
    HumidityClass.HUMID: 0.70,
}


class Service(Enum):
    """Services a fixture/furniture type may require."""

    WATER_HOT = "water_hot"
    WATER_COLD = "water_cold"
    DRAIN = "drain"
    GAS = "gas"
    REFRIGERANT_LIQUID = "refrigerant_liquid"
    REFRIGERANT_VAPOR = "refrigerant_vapor"
    POWER_120 = "power_120"
    POWER_240 = "power_240"
    POWER_24 = "power_24"  # Class 2 DC lighting feeds, separate from line-voltage trunks
    # PV source/output circuits (NEC 690): DC, upstream of the inverter, own SPD class.
    POWER_DC = "power_dc"
    SUPPLY_AIR = "supply_air"
    RETURN_AIR = "return_air"
    TRANSFER_AIR = "transfer_air"
    VENT = "vent"
    # Structured cabling (CAT6 and successors). Its own service rather than a flavour of
    # POWER_120 because NEC 722.15(A) forbids comms and power conductors sharing a
    # raceway: a run carrying this may never also carry power, and saying so in the type
    # system is what makes that unrepresentable rather than merely undrawn.
    DATA = "data"
    # The two outdoor-side legs of a balanced ventilator. Named here because a port on a
    # piece of equipment has to be able to say what it is: an ERV has four, and with only
    # SUPPLY_AIR/RETURN_AIR to spell them the outdoor pair could not be modeled at all —
    # which is precisely why the Catlin ERV's intake and discharge did not exist.
    OUTDOOR_AIR = "outdoor_air"  # in from the intake hood
    EXHAUST_AIR = "exhaust_air"  # out to the discharge hood
    # A burner's own pipes (decision #179): never ``VENT``, which is DWV only.
    FLUE = "flue"
    COMBUSTION_AIR = "combustion_air"


class DoorOperation(str, Enum):  # noqa: UP042 — not StrEnum: str() of a member differs
    """How a door leaf moves — drives the plan symbol, framing pattern and IFC export.

    The ``str`` mixin is deliberate: this value crosses three untyped boundaries (the
    plan/model JSON, the UI catalog, the glTF emitter) where it is compared against and
    serialized as a bare string, so widening ``DoorType.operation`` from ``str`` to this
    enum stays backward compatible in both directions.
    """

    SWING = "swing"
    DOUBLE_SWING = "double_swing"  # French pair: two leaves, each single-swing
    SLIDE = "slide"
    POCKET = "pocket"
    BIFOLD = "bifold"
    OVERHEAD = "overhead"  # sectional garage door, panels running up onto ceiling track


class WindowOperation(str, Enum):  # noqa: UP042 — not StrEnum: str() of a member differs
    """How a window sash moves — drives the plan symbol, the schedule and the IFC export.

    The ``str`` mixin is deliberate, for the same reason ``DoorOperation`` carries one: the
    value crosses the plan/model JSON, the UI catalog and the drawing emitters as a bare
    string, so widening ``WindowType.operation`` from ``str`` to this enum is backward
    compatible in both directions.

    ``FIXED`` is a picture window — no sash, no hardware, and no ventilation or egress
    credit — which is why it must be a distinct type from an operable unit of the same size
    rather than a trim note on one.

    ``TILT_TURN`` is the European dual-axis unit: one sash on hardware that swings it
    bottom-hung for trickle ventilation or side-hung for a full door-like leaf. The second
    mode is what separates it from ``AWNING``, which is bottom-hung only — a tilt-turn opens
    the *entire* rough opening, so it carries full ventilation and egress credit.
    """

    FIXED = "fixed"
    CASEMENT = "casement"
    DOUBLE_HUNG = "double_hung"
    SLIDER = "slider"
    AWNING = "awning"
    TILT_TURN = "tilt_turn"


class AlarmKind(Enum):
    """Residential life-safety alarm types (R314/R315).

    ``HEAT`` is a rate-of-rise/fixed-temperature detector, not a smoke alarm: it is what a
    garage gets, where exhaust, dust and cold would nuisance-trip a smoke head. It is a kind
    of ``Alarm`` rather than a ``DeviceKind`` because a detector is life-safety equipment
    keyed to a room, and ``DeviceKind``'s docstring argues for keeping that enum flat and
    differentiating by ``type_ref``. R314's bedroom rule filters on (SMOKE, COMBO), so a HEAT
    detector is correctly invisible to it.

    ``LEAK`` (water sensor), ``FREEZE`` (low-temperature sensor) and ``TEMPERATURE`` (a
    room thermometer that notifies, never a ``HEAT`` alarm) are property-protection
    devices, not life safety. They are members here because they are the same *thing* — a
    detector keyed to a room, drawn on the plan sheet, and scheduled — and because R314/R315
    both filter on explicit tuples of (SMOKE, CO, COMBO), so none becomes a phantom
    life-safety device by being added.
    """

    SMOKE = "smoke"
    CO = "co"
    COMBO = "combo"
    HEAT = "heat"
    LEAK = "leak"
    FREEZE = "freeze"
    TEMPERATURE = "temperature"


class StructuralRole(Enum):
    """Authored bearing intent — the derived load path never guesses (#27)."""

    BEARING = "bearing"
    NONBEARING = "nonbearing"
    UNKNOWN = "unknown"


class SliceKind(Enum):
    PLAN = "plan"
    SECTION = "section"
    DETAIL = "detail"
    ELEVATION = "elevation"


class FloorOpeningPurpose(Enum):
    STAIR = "stair"
    CHASE = "chase"
    HATCH = "hatch"
    # A planting pocket in a walk slab (a sonotube void). Not framed, not a hole to fall in.
    PLANTING = "planting"


class RadiantSystem(Enum):
    ELECTRIC = "electric"
    HYDRONIC = "hydronic"


class RacewayMaterial(Enum):
    """What a ``ConduitRun`` is made of: it decides the OD, the bend article and the parts."""

    EMT = "emt"  # NEC 358
    ENT = "ent"  # NEC 362, flexible: bends without a part
    PVC = "pvc"  # NEC 352, rigid Schedule 40


class PartitionLayout(Enum):
    """Framing layout for a STRUCTURE layer (#50 acoustic partitions)."""

    SINGLE = "single"
    STAGGERED = "staggered"
    DOUBLE = "double"


class RoofForm(Enum):
    GABLE = "gable"
    SHED = "shed"


class PipeSystem(Enum):
    """Plumbing systems an authored ``PipeRun`` carries (→ MEP Phase 2)."""

    DRAIN = "drain"
    VENT = "vent"
    WATER_HOT = "water_hot"
    WATER_COLD = "water_cold"
    GAS = "gas"
    RADON = "radon"  # passive soil-gas vent, routed alongside the plumbing vent
    # A sump pump's pressure line. Stormwater, not DWV: every DWV rule filters on "drain",
    # so this is excluded from them by construction, and IFC files it under Stormwater.
    SUMP_DISCHARGE = "sump_discharge"
    # A mini-split lineset: liquid + vapour copper, insulated, bundled (decision #139).
    REFRIGERANT = "refrigerant"
    # A burner's vent and its combustion-air intake (decision #179). Not ``VENT``: every DWV
    # rule filters on "vent", so a flue never reaches them.
    FLUE = "flue"
    COMBUSTION_AIR = "combustion_air"


class PipeAccessoryKind(Enum):
    """In-line devices on a ``PipeRun`` — the things a supply system is judged by.

    A pipe run says where water goes; none of these say that, and all of them are what an
    inspector looks for. They are one element rather than seven because they share every
    field that matters (a host run, a point on it, a model number, what it protects) and
    differ only in what IFC class and code section they answer to.
    """

    MAIN_SHUTOFF = "main_shutoff"            # UPC 606.2 — the one valve for the whole house
    SHUTOFF = "shutoff"                      # UPC 606.5 — a branch/fixture control valve
    BACKFLOW_PREVENTER = "backflow_preventer"  # UPC 603 — cross-connection control
    VACUUM_BREAKER = "vacuum_breaker"        # UPC 603.5.7 — hose-connection backflow
    WATER_HAMMER_ARRESTOR = "water_hammer_arrestor"  # UPC 609.10 — quick-acting valves
    RO_STUB = "ro_stub"                      # capped tee, provision for a future RO tap
    PENETRATION_SEAL = "penetration_seal"    # the gasket/bracket/foam kit at an envelope pass
    # P2717.2 / IPC 1002.4 — the small line that keeps a seldom-used floor drain's trap
    # sealed. A dry trap is an open hole into the DWV system, and the only thing that
    # distinguishes a floor drain in a room nobody washes down from a vent terminal is
    # whether one of these feeds it. The member exists so a primer can be modeled at all;
    # no rule reads it yet, deliberately (a "dry room needs a primer" rule needs a notion
    # of which rooms are wetted, which this model does not have).
    TRAP_PRIMER = "trap_primer"
    # UPC 608.3 — thermal expansion on a closed system (a check or backflow device upstream).
    EXPANSION_TANK = "expansion_tank"
    # UPC 608.2 — static pressure over 80 psi.
    PRV = "prv"
    UNION = "union"                          # the joint that lets a part out without a cut
    BACKWATER_VALVE = "backwater_valve"      # UPC 710 — on a drain, against a sewer backup


class DuctSystem(Enum):
    """HVAC air-side system a ``DuctRun``/``Register`` belongs to (→ MEP Phase 3)."""

    SUPPLY = "supply"
    RETURN = "return"
    # The stale-air side of a balanced HRV/ERV pair (and any dedicated exhaust pull, e.g.
    # a shower takeoff). No separate HRV member: an HRV/ERV is modeled as its SUPPLY and
    # EXHAUST sides.
    EXHAUST = "exhaust"
    # Clothes-dryer exhaust. Its own member rather than a flavour of EXHAUST because M1502
    # makes it a genuinely independent system: it may not join any other duct, it may not
    # terminate anywhere another exhaust does, and its length is limited by a rule no other
    # run obeys. One enum member is the entire schema cost of checking all three.
    DRYER = "dryer"
    # Air moved from one room to another and never out of the house. A passive louver
    # moves it on pressure difference alone and carries no ``duct_ref``; a fan-driven
    # transfer run (an ``EquipmentKind.FAN`` on a duct) does, and its grilles name that run.
    # Either way it needs a member of its own: filed as RETURN it
    # would be counted as an ERV stale pickup by the ventilation checks and printed as one
    # on the register schedule, crediting a room with an extract it does not have. The
    # checks that look for a fresh-air supply or a bathroom exhaust match on their own
    # member and skip this one; the garage separation check deliberately does *not*, since
    # a hole in the R302.5.1 wall is the plainest form of the opening R302.5.2 forbids.
    TRANSFER = "transfer"
    # Outdoor air drawn in from a wall or gable hood to the supply side of an HRV/ERV. Its
    # own member rather than SUPPLY because nothing about it is a supply run: it carries
    # outdoor-temperature air through conditioned space (so it must be insulated and vapour
    # sealed, which SUPPLY is not), it terminates at a hood rather than a grille, and the
    # separation rules that govern where it may end — 10 ft from any exhaust, 3 ft from any
    # plumbing vent — apply to it and to nothing else. Filed as SUPPLY it would be counted
    # as conditioned air delivered to a room by every ventilation check in the house.
    OUTDOOR_AIR = "outdoor_air"


#: Which air-side ``DuctSystem`` a ``ServicePort``'s ``Service`` has to be reached by.
#:
#: The two enums grew independently — ``Service`` describes what a *product* connects to,
#: ``DuctSystem`` what a *run* belongs to — and nothing had ever needed to state the
#: correspondence, which is why an ERV could stand with four declared air ports and no duct
#: arriving at any of them while every check passed. Air services only: POWER/DRAIN/GAS
#: ports are connected by something that is not a duct, and a map entry for them would be
#: a claim this table cannot make.
AIR_SERVICE_DUCT_SYSTEM = {
    Service.TRANSFER_AIR: DuctSystem.TRANSFER,
    Service.SUPPLY_AIR: DuctSystem.SUPPLY,
    Service.RETURN_AIR: DuctSystem.RETURN,
    Service.EXHAUST_AIR: DuctSystem.EXHAUST,
    Service.OUTDOOR_AIR: DuctSystem.OUTDOOR_AIR,
}


class DuctRouting(Enum):
    """How a duct run is concealed — ``JOIST_BAY`` is checked against framing."""

    JOIST_BAY = "joist_bay"
    SOFFIT = "soffit"
    CHASE = "chase"
    EXPOSED = "exposed"


class EquipmentKind(Enum):
    FURNACE = "furnace"
    AIR_HANDLER = "air_handler"
    WATER_HEATER = "water_heater"
    ERV = "erv"
    HEAT_PUMP = "heat_pump"  # minisplit outdoor condenser
    # The indoor half of a split system, split in two because they are different products a
    # plan reader places differently: a wall-mount head hangs high on a wall and blows into
    # the room it is in, a concealed ducted air handler sits above a ceiling and feeds a
    # duct system. Both pair back to a HEAT_PUMP condenser via ``Equipment.outdoor_ref``.
    INDOOR_HEAD = "indoor_head"
    DUCTED_AIR_HANDLER = "ducted_air_handler"
    # Hard-wired electric sauna heater. Equipment rather than Appliance because it takes no
    # receptacle — the circuit lands in a junction box at the heater — and ``Equipment`` is
    # the placeable that carries a ``circuit`` reference for exactly that case.
    SAUNA_HEATER = "sauna_heater"
    # Fixed electric resistance space heating that is not a floor zone: a wall-mount
    # fireplace, a garage unit heater, a baseboard run. One member rather than several
    # because the product is named by the ``type_ref`` (the same rule ``DeviceKind`` uses
    # for EV receptacles), and because every ``Equipment`` kind emits as an
    # IfcBuildingElementProxy regardless. The service-load takeoff reads this kind to put
    # the load under NEC 120.82(C) instead of the fixed-appliance bucket in (B)(3).
    SPACE_HEATER = "space_heater"
    # Energy-storage battery module and the hybrid inverter it pairs with. Flat kinds: the
    # product (EG4 PowerPro, EG4 12kPV) is named by the ``type_ref``, per the same rule
    # ``DeviceKind`` uses for EV receptacles. Capacity and inverter ratings live on
    # ``EquipmentType``, so a second battery module is one more placement, not a new kind.
    BATTERY = "battery"
    INVERTER = "inverter"
    # A box where a ventilator's fresh-air leg joins an air handler's return. Equipment
    # rather than a duct fitting because it is an enclosure with a footprint that occupies
    # space like the air handler beside it; whether it carries a damper does not define it.
    # Passive like PLENUM: no backing, walked through by the interlock graph.
    MIXING_BOX = "mixing_box"
    # A passive shop-made air box: no fan, no dampers (an air handler's supply box). Walked
    # through by the interlock graph, never wall-backed; one an ERV feeds is MIXING_BOX.
    PLENUM = "plenum"
    # A radial-distribution plenum: one collared trunk connection, N small round takeoffs.
    # The thing that makes a semi-rigid radial install a radial install, and a real box with
    # a real footprint that has to fit the space it hangs in.
    DUCT_MANIFOLD = "duct_manifold"
    # The water-side twin: one supply inlet, N branch outlets (a hot-water header or a PEX
    # home-run manifold). Its outlets are exact ports, so each branch tees off a port, and
    # `haus route --manifold` routes the branches together.
    WATER_MANIFOLD = "water_manifold"
    # A remote or inline fan moving air through a duct of its own — a stall-drying or
    # transfer fan, not a ventilator. It earns no ventilation credit: its run is filed under
    # the duct system it serves (often ``DuctSystem.TRANSFER``), and only ERV is counted.
    FAN = "fan"
    # A spa or hot tub body (NEC Art. 680 Part IV): the footprint its inside walls are measured
    # from. ``Equipment.circuit`` is its supply; ``EquipmentType.spa_self_contained`` its listing.
    SPA = "spa"
    # A combustion appliance's sidewall vent or combustion-air terminal. It names its appliance
    # in ``Equipment.vent_of_ref`` and its role in ``vent_role``; passive, never backed.
    VENT_TERMINAL = "vent_terminal"


class BackupTier(Enum):
    """Which half of the two-tier backup scheme a circuit sits in.

    ALWAYS_ON rides the inverter's load output for the whole event, and is what battery
    autonomy is graded on. SURPLUS sits behind a relay or contactor that closes on battery
    only when PV is strong and the battery near full; it is never counted against autonomy.
    The tier is authored, never derived: whether a load is worth carrying through an outage
    is an owner decision, not a property of the load.
    """

    ALWAYS_ON = "always_on"
    SURPLUS = "surplus"


class DeviceKind(Enum):
    """Electrical device vocabulary — symbols plus the service-entrance kinds.

    EV chargers are ``RECEPTACLE_240`` distinguished by their device *type* (NEMA
    configuration lives on ``ElectricalDeviceType.nema``), not a kind of their own.
    """

    # This enum is the *symbol* axis — what glyph the plan draws and which discipline layer
    # it lands on. It is deliberately not the IFC axis: ``ElectricalDeviceType.ifc_entity``
    # overrides the export class per product, which is how one ``DATA_OUTLET`` kind covers a
    # patch enclosure, an access point and a PoE camera while each still reaches Revit as its
    # own category.

    RECEPTACLE = "receptacle"
    RECEPTACLE_GFCI = "gfci"
    RECEPTACLE_240 = "receptacle_240"
    SWITCH = "switch"
    LIGHT = "light"
    PANEL = "panel"
    JUNCTION_BOX = "junction_box"  # NEMA 3R weatherproof exterior box (blank/gasketed)
    METER = "meter"  # utility meter or combination meter-main, distinct from a load centre
    DISCONNECT = "disconnect"  # equipment disconnect (heat pump, hot tub, WH)
    # Any low-voltage structured-cabling endpoint: patch enclosure, wireless access point,
    # data jack, PoE camera. One kind, because they share a plan glyph and the E-COMM layer;
    # the product identity (and the IFC class) rides ``type_ref``.
    DATA_OUTLET = "data_outlet"
    # Surge protective device (NEC 242 / 230.67): its class rides ``spd_class`` on the type.
    SPD = "spd"
    # 24 V LED gear (decision #137): a driver with its AC splice box, and the controller
    # between it and the tape. Graded for access by ``electrical.led_gear_access``.
    LED_DRIVER = "led_driver"
    LED_CONTROLLER = "led_controller"


class LuminaireForm(Enum):
    """The physical form of a light fixture — drives its plan glyph and its schedule row.

    Deliberately *not* ten new ``DeviceKind`` members. E-sheet markers key off
    ``DeviceKind.value`` and three mirrored IFC/diff maps do the same, so ten more kinds
    would ripple through all of them for no IFC gain: every form below exports as one
    ``IfcLightFixture``. This is the EV-charger precedent (``DeviceKind`` docstring) —
    the kind stays flat, the product *type* differentiates.

    ``STRIP`` is the one form with no point instance: it is authored as a ``LightRun``
    polyline and priced per lineal foot off ``LuminaireType.watts_per_ft``.
    """

    RECESSED_CAN = "recessed_can"
    TRACK = "track"
    PANEL = "panel"
    STRIP = "strip"
    SCONCE = "sconce"
    PENDANT = "pendant"
    CHANDELIER = "chandelier"
    LINEAR_TUBE = "linear_tube"
    WALL_LAMP = "wall_lamp"
    MIRROR_LIGHT = "mirror_light"
    CEILING_FAN_LIGHT = "ceiling_fan_light"


class ConnectorKind(Enum):
    """Modeled connection hardware (→ IfcMechanicalFastener / IfcDiscreteAccessory)."""

    JOIST_HANGER = "joist_hanger"          # e.g. Simpson LUS/HUS face-mount hanger
    HURRICANE_TIE = "hurricane_tie"        # e.g. Simpson H2.5A rafter/joist-to-plate tie
    KNEEBRACE = "kneebrace"                # e.g. Simpson APVKB angled knee brace
    POST_BASE = "post_base"                # standoff post base (e.g. Simpson ABU/CBSTQ)
    HOLD_DOWN = "hold_down"                # beam-to-post uplift strap (e.g. Simpson KBS/LSTA)
    # The cap a beam lands ON at the top of a post. Its own kind, not HOLD_DOWN: a strap
    # ties a beam down to a post it runs past, a cap seats a beam that stops there. They
    # are different parts for different joints and a drawing that calls one the other is
    # telling the framer to build the wrong connection.
    POST_CAP = "post_cap"                  # post-to-beam cap (e.g. Simpson PC/CC/CCQ)
    # A cast-in threaded rod with its plate washer. Kept apart from the MASA mudsill anchor
    # (which the take-off derives from the sill run and no house authors) because a bolt is
    # what the FOUNDATION schedule has to name a diameter, an embedment and a spacing for —
    # see ``emit/draw/foundation_schedule.py``, which reported the absence of this kind.
    ANCHOR_BOLT = "anchor_bolt"            # cast-in sill anchor bolt + plate washer
    # A sealed fastener holding a piece of MECHANICAL EQUIPMENT (or its stand) down through
    # a deck. Its own kind, deliberately not POST_BASE: a post base is a formed stirrup
    # selected by the post SECTION, and it is bought, drawn and inspected as a bracket.
    # This is a gasketed lag selected by the
    # SEAL and the alloy, and the BOM printed both under one heading — "8 modeled post base
    # connector(s)" against a lag screw's part number, next to ten real ABU66SS. A reader
    # cannot order from that, and a framer reading the schedule would look for a bracket
    # that does not exist. See ROLE_DECK_EQUIPMENT_ANCHOR in hardware/catalog.py for
    # the same split on the catalog side, and library/hardware/ for the part.
    EQUIPMENT_ANCHOR = "equipment_anchor"  # gasketed through-deck equipment fastener
    # The shim pack that holds a wood beam soffit clear of the pour it lands on. Not a
    # POST_BASE: a base is a formed stirrup selected by the post SECTION, bought and
    # inspected as a bracket. This is a stack of plates selected by the GAP and the alloy,
    # and it is what makes an R317.1.4 standoff a countable part instead of a sentence in
    # an assembly's ``source``. See ROLE_BEARING_STANDOFF in hardware/catalog.py.
    BEARING_STANDOFF = "bearing_standoff"  # stainless/HDG shim pack under a beam seat
    # A post held DOWN to the framing it stands on. Deliberately neither of its neighbours:
    # HOLD_DOWN is a strap tying a beam to a post it runs PAST (and ``_POST_TOP_KINDS``
    # already claims it), and POST_BASE is a stirrup on CONCRETE. A wood post bearing
    # directly on a wood beam is a third joint, and the tie that makes it is a different
    # part with a different rating.
    TENSION_TIE = "tension_tie"            # post-to-framing tie: a face strap or an L-angle
    # A treated block a tie part fastens to where the tied member cannot meet it. Lumber,
    # not a tie: it joins nothing to the other structure, so ``deck_tie_basis`` skips it.
    TIE_BLOCK = "tie_block"
    STANDING_SEAM_CLAMP = "standing_seam_clamp"  # S-5!-style seam clamp on the siding
    # A pipe/conduit/leader strap that reaches the building THROUGH an exposed-fastener
    # panel, on a standoff block, rather than by gripping a seam. Its own kind because the
    # seam clamp above is defined by the thing it grips, and a PBR wall has no seam: filing
    # a strap as a seam clamp would label it "seam_clamp" in the drawings and draw it at a
    # seam clamp's 1.6" x 0.39" footprint, neither of which is true of it. Its resolved
    # SOLID category is "panel_strap", not "pipe_strap": "pipe_*" marks a routed pipe run.
    PIPE_STRAP = "pipe_strap"
    SNOW_GUARD = "snow_guard"              # e.g. S-5! ColorGard snow-retention rail


class RailingKind(Enum):
    """Guard-rail construction the resolver frames into posts/rails."""

    METAL_FASCIA_MOUNT = "metal_fascia_mount"  # aluminum guard, fascia-mounted brackets
    METAL_SURFACE_MOUNT = "metal_surface_mount"  # aluminum guard, deck-surface base plates
    MASONRY = "masonry"                          # solid masonry parapet guard


class TrimKind(Enum):
    """Envelope edge trim/roofing accessory kinds along a deck or roof edge."""

    FASCIA = "fascia"                    # PVC/wood fascia board
    SOFFIT = "soffit"                    # panel closing the underside of an overhang
    GUTTER = "gutter"                    # hung gutter channel
    DOWNSPOUT = "downspout"              # vertical leader carrying a gutter down to grade
    DRIP_FLASHING = "drip_flashing"      # front-edge drip flashing into the gutter
    WRB_COUNTERFLASHING = "wrb_counterflashing"  # rear flashing tucked into the house WRB
    # Formed cap over the top of a built-up beam. The seams between the plies of a site-built
    # multi-ply beam hold water and the debris that stops it drying, which is the documented
    # rot path on an exposed deck beam; a cap sheds it before it reaches the seam. It runs
    # ALONG a member rather than along a deck edge, which is the only way it differs from the
    # rest of this family — same authored polyline, same lineal-foot billing.
    BEAM_CAP = "beam_cap"
    # Multiwall-glazing extrusions. A panel edge is never left open: an open flute end wicks
    # water and grows algae, so every edge is capped by one of these.
    GLAZING_CHANNEL = "glazing_channel"  # U / H / F extrusion capping a panel edge
    GLAZING_BAR = "glazing_bar"          # capped bar joining or closing panel edges
    # A rainscreen cavity must stay open at its base to drain and to draw ventilation air,
    # which makes it an insect route straight up behind the cladding unless the opening is
    # screened. The closure is a lineal run, not a piece of hardware, so it lives here with
    # the other edge runs rather than in ``ConnectorKind``.
    BUG_SCREEN = "bug_screen"            # perforated rainscreen screen or panel-end strip
    # The vertical closure where two wall cladding runs meet at a building corner. The
    # engine models no wall-to-wall corner trim of its own: ``corner_trim`` in
    # ``takeoff/edge_trim.py`` is exclusively the ROOF-edge piece derived by
    # ``resolve/roof_trim.py`` from the ROOF's cladding, and it never consults wall
    # materials — so a corner where two different wall panels meet did not error and did not
    # pick wrong, it simply billed nothing. Its own kind rather than ``DRIP_FLASHING`` for
    # two reasons: the price key IS the category, so it would otherwise disappear into the
    # roof's drip-edge row; and ``DRIP_FLASHING`` is a BANDED section (a bent angle with a
    # turn-down, ``_BANDED_SECTIONS`` in resolve/edge_runs.py), which is not the section a
    # corner closure has. Authored with ``Flashing(vertical=True)``.
    WALL_CORNER = "wall_corner"
    # A sealant-over-compressible-filler joint where a masonry wythe ends against something
    # it must not push on (BIA TN 18A). Authored as ``MovementJoint``; the mason's order.
    MOVEMENT_JOINT = "movement_joint"
    # A flat strip over a walking joint or a bare board, fixed along one side only.
    JOINT_COVER = "joint_cover"


class UtilityKind(Enum):
    """Site utility service kinds (→ Permit-ready plan set Phase 4)."""

    WATER = "water"
    SEWER = "sewer"
    GAS = "gas"
    POWER = "power"


class ConditionKind(Enum):
    """Derived boundary-condition kinds keyed for Transition matching."""

    ASSEMBLY_CHANGE = "assembly_change"
    WALL_FOUNDATION = "wall_foundation"
    WALL_SLAB = "wall_slab"
    WALL_ROOF = "wall_roof"
    OPENING_PERIMETER = "opening_perimeter"
    STOREY_STACK = "storey_stack"
    STACK_WIDTH_CHANGE = "stack_width_change"
    ROOF_RIDGE = "roof_ridge"


class RatingBasis(Enum):
    """Where one row of a heat pump's capacity table came from.

    A **provenance** column, not a quality ranking, and the distinction is the point. AHRI
    215213329 certifies a FLEXX Ultra's SEER2/EER2/HSPF2 and its 47 °F and 17 °F capacity
    points and nothing else; the −15 °F figure the same unit is sized against here is
    manufacturer data with no certificate behind it; NEEP's ccASHP database republishes a
    third set, usually more conservative than the manufacturer's own. All three are real and
    they disagree, and a reviewer at plan review needs to know which one a number came from
    before deciding whether to accept it.

    The rule when sources disagree at one temperature is **one row, one basis**: author the
    row the house sizes against and record the other in the row's ``citation`` prose. Never
    blend them — an average of two published numbers is a number nobody published.
    """

    #: AHRI-certified, with a certificate number in the citation. The only basis that can be
    #: pointed at during plan review without a caveat.
    AHRI = "ahri"
    #: The manufacturer's own extended-ratings table or submittal. Real data, no certificate.
    MANUFACTURER = "manufacturer"
    #: NEEP's cold-climate ASHP database (ashp.neep.org). The one public source that
    #: publishes a MINIMUM capacity column, which is why the turndown check exists at all.
    NEEP = "neep"
