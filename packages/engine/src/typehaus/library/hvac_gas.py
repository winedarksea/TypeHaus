"""Dual-fuel gas and ventilation rows (decisions #165, #166): Goodman furnace, heat pump and
cased coil, Rheem power-vent water heater, Broan ERV, Panasonic bath fan, Broan ducted hood.

Maker facts only, each with the document it was read from (``houses/starter/notes/
sources_makers.md``). An unread value stays ``None`` and grades UNKNOWN. Port stations are
schematic (``APPROXIMATE``): no sheet here dimensions them.
"""

from __future__ import annotations

from typehaus import (
    ApplianceType,
    DuctSystem,
    EquipmentKind,
    EquipmentType,
    HeatPumpRating,
    PortCertainty,
    RatingBasis,
    RefrigerantLimits,
    RegisterType,
    Service,
    ServicePort,
    VentLengthRow,
    VentPiping,
    VentTerminalLimits,
    VentTerminationRule,
    ft,
    inch,
)
from typehaus.library.placeables._zones import front_zone

_GM9S96_SPEC = ("Goodman spec sheet SS-GM9S96/GC9S96 (2/22): "
                "https://cdn.shopify.com/s/files/1/0794/3104/1346/files/GM9S96_GC9S96_Spec_Sheet.pdf")
_GM9S96_IOM = ("Goodman IOG-2029A (02/2022), *M9S96/*C9S96 installation instructions: "
               "https://cdn.daikincloud.io/PIM/Assets/Documents/IOG-2029A.pdf")
_GLZS5_SPEC = ("Goodman SS-GLZS5B-R32 (2024): "
               "https://cdn.shopify.com/s/files/1/0785/1494/6352/files/GLZS5B_specs.pdf")
_TP110 = "Goodman TP-110 (May 2024): https://daikincomfort.com/docs/default-source/dx3sq/ag-tp-110.pdf"
_COIL_SPEC = ("Goodman SS-GCoil-R32 (06/24), CAPTA table: "
              "https://apps.goodmanmfg.com/brochures/files/66b687204a60bSS-GCoil-R32.pdf")
_RHEEM_SPEC = ("Rheem THD-PGPV N Rev. 12 (12/23), Home Depot copy: "
               "https://images.thdstatic.com/catalog/pdfImages/8d/8daba46c-36ca-4520-9738-d3d858dd288c.pdf")
_RHEEM_IOM = ("Rheem AP23057 Rev 01 (2022) power-vent use & care, family manual (does not name "
              "the model): https://files.myrheem.com/webpartners/ProductDocuments/"
              "9459A10D-EB67-4718-9238-F1BBFB6B430D.pdf")
_BROAN_ERV = ("Broan B130E65RT/RS spec (2023-02-06): "
              "https://www.hvacquick.com/catalog_files/Broan_B130E65RT_B130E65RS_Specs.pdf")


def _port(tag: str, service: Service, z_in: float = 0.0, size_in: float | None = None,
          direction=None) -> ServicePort:
    return ServicePort(tag=tag, service=service, position=(ft(0), ft(0), inch(z_in)),
                       connection_size=None if size_in is None else inch(size_in),
                       direction=direction,
                       notes="Schematic station; the sheet names the face, not the point.")


_G = "Goodman IOG-2029A (02/2022)"


def _goodman_vent(row_2in: tuple[int, ...], row_3in: tuple[int, ...]) -> VentPiping:
    """IOG-2029A pp.12-18, one Table 4 row (read off the page image)."""
    return VentPiping(
        materials=("pvc", "cpvc", "abs"), min_slope_in_per_ft=0.25, support_spacing=ft(5),
        min_elbows=1, pair_of_45s_is_one_90=True, outdoor_insulation=inch(0.5),
        lengths=(VentLengthRow(diameter=inch(2), max_by_elbows=tuple(ft(v) for v in row_2in),
                               min_equivalent=ft(5)),
                 VentLengthRow(diameter=inch(3), max_by_elbows=tuple(ft(v) for v in row_3in),
                               min_equivalent=ft(5))),
        terminations=(
            VentTerminationRule(arrangement="level", center_spacing_min=inch(10),
                                center_spacing_max=inch(24), height_difference_min=inch(0),
                                height_difference_max=inch(24), vent_projection_min=inch(8),
                                vent_projection_max=inch(12), intake_projection_max=inch(6)),
            VentTerminationRule(arrangement="raised", clear_spacing_min=inch(3),
                                clear_spacing_max=inch(24), height_difference_min=inch(12))),
        source=(_G + ' pp.12-13: PVC, CPVC or ABS (Sch 40 D1785/F891, SDR 21/26 D2241, fittings '
                'D2466); "All 90° elbows must be medium or long radius"; "Never common vent '
                'this appliance"; horizontal runs "supported every three to five feet"; '
                '"minimum 1/4 inch per foot downward slope toward the furnace"; "All vent '
                'piping exposed to freezing temperatures must be insulated with 1/2” thick '
                'closed cell foam". p.14 Table 4 (per pipe; "Minimum requirement for each '
                'vent pipe is five (5) feet in length and one elbow/tee"; the termination tee '
                'counts; two 45s are one 90). p.18 Fig. 17 (level: 10-24 in. on centre, '
                '0-24 in. vertical, vent 8-12 in. and intake 6 in. max off the wall) and '
                'Figs. 18-19 (vent turned up: 3-24 in. between pipes, 12 in. min vent over '
                'intake; no projection printed).'))


def _furnace(tag: str, model: str, input_btuh: int, output_btuh: int,
             width_in: float, height_in: float, pipe_centres_in: float,
             vent: VentPiping) -> EquipmentType:
    # SS-GM9S96 p.5: both 2 in. stubs on top, the flue 2 in. and the intake 2 5/8 in. back
    # from the 28 3/4 in. front (side views); the pair C apart, centred (front view: the flue
    # ~1 7/8 in. in from the right side, seen from the front, +x), the intake left of it.
    flue_x = width_in / 2 - 1.875
    stub_note = ("SS-GM9S96 p.5 dimension drawing: flue 2 in. and intake 2 5/8 in. from the "
                 "front, C apart; z is the 34 1/2 in. cabinet top.")

    def stub(name: str, service: Service, x_in: float, back_in: float) -> ServicePort:
        return ServicePort(tag=name, service=service, position=(inch(x_in), inch(-14.375 + back_in),
                           inch(34.5)), connection_size=inch(2), direction=(0, 0, 1),
                           certainty=PortCertainty.EXACT, notes=stub_note)

    return EquipmentType(
        tag=tag, kind=EquipmentKind.FURNACE,
        name=f"Goodman {model} gas furnace, {input_btuh // 1000}k, 96% AFUE, 2-pipe",
        # SS-GM9S96 p.5: 28 3/4 in. deep over the doors (23 in. is the side panel).
        footprint=(inch(width_in), inch(28.75)), height=inch(height_in),
        min_circuit_ampacity_a=10.3, max_overcurrent_a=15,  # p.3, both sizes
        plan_symbol="goodman-gm9s96-upflow", fuel="natural_gas", afue=0.96, venting="direct_vent",
        input_btuh=input_btuh, heating_output_btuh=output_btuh,
        utilization_connection="fastened",
        clearances=(front_zone(inch(width_in), inch(28.75), inch(24),
                               "24 in. front service clearance (spec sheet)"),),
        vent_terminal_limits=VentTerminalLimits(
            above_grade=inch(12), opening_beside=inch(12), opening_above=inch(12),
            forced_inlet_above=ft(3), forced_inlet_within=ft(10),
            source=_GM9S96_IOM + ' p.16-18: "at least 12” above ground level or the '
                   'anticipated snow level"; direct vent "at least 12” from any opening '
                   '... (door, window, or gravity air inlet)"; "at least 3 feet above any '
                   'forced air inlet located within 10 feet"; not over public walkways.'),
        vent_piping=vent,
        needs=frozenset({Service.GAS, Service.POWER_120, Service.DRAIN, Service.FLUE,
                         Service.COMBUSTION_AIR}),
        # Gas and power ship on the left panel (local -x); the drain exits either side.
        ports=(_port("gas", Service.GAS, 20, 0.5, (-1, 0, 0)),
               _port("power", Service.POWER_120, 20, None, (-1, 0, 0)),
               _port("condensate", Service.DRAIN, 10, 0.75, (1, 0, 0)),
               stub("flue", Service.FLUE, flue_x, 2.0),
               stub("combustion_air", Service.COMBUSTION_AIR, flue_x - pipe_centres_in, 2.625),
               _port("supply", Service.SUPPLY_AIR, height_in, None, (0, 0, 1)),
               _port("return", Service.RETURN_AIR, 0, None, (0, 0, -1))),
        source=(f"Goodman {model}: {input_btuh:,} Btu/h input, {output_btuh:,} output, 96% "
                f"AFUE; {width_in:g} in. wide, 34 5/8 in. high; upflow clearances 0 sides/rear, "
                "3 in. front, 1 in. top, 24 in. front for service. " + _GM9S96_SPEC + ". Vent 2 "
                "or 3 in. PVC, 1 or 2 pipes, tabled in vent_piping. " + _GM9S96_IOM + "."),
    )


# Table 4 rows and SS-GM9S96 p.5's C (centre to centre of the two stubs).
GOODMAN_GM9S96_40 = _furnace(
    "EQ-T-GOODMAN-GM9S960403AN", "GM9S960403AN", 40000, 38440, 14, 34.625, 10.5,
    _goodman_vent((75, 70, 65, 60, 55, 50, 45, 40), (114, 107, 100, 93, 86, 79, 72, 65)))
GOODMAN_GM9S96_60 = _furnace(
    "EQ-T-GOODMAN-GM9S960603BN", "GM9S960603BN", 60000, 57660, 17.5, 34.625, 13.875,
    _goodman_vent((45, 40, 35, 30, 25, 20, 15, 10), (168, 161, 154, 147, 140, 133, 126, 119)))

# Single-stage: each row's one published output is its minimum and its maximum.
_GLZS5_CITE = (_GLZS5_SPEC + ", heating with AMST24BU1300A (an air handler, not a "
               "cased coil on a furnace; the CAPTA pairing's AHRI rows are UNREAD), 70 F return.")
GOODMAN_GLZS5BA2410A = EquipmentType(
    tag="EQ-T-GOODMAN-GLZS5BA2410A", kind=EquipmentKind.HEAT_PUMP,
    name="Goodman GLZS5BA2410A R-32 heat pump, 2 ton",
    footprint=(inch(29), inch(29)), height=inch(39.5), plan_symbol="heat-pump-outdoor",
    fuel="electric", seer2=15.2, min_circuit_ampacity_a=13.8, max_overcurrent_a=20,
    utilization_connection="fastened", weight_lb=171,
    heating_ratings=tuple(HeatPumpRating(
        outdoor_db_f=t, minimum_btuh=btuh, rated_btuh=btuh, maximum_btuh=btuh,
        return_db_f=70.0, basis=RatingBasis.MANUFACTURER, citation=_GLZS5_CITE)
        for t, btuh in ((-5.0, 5670), (17.0, 13000), (47.0, 23000))),
    refrigerant_limits=RefrigerantLimits(
        max_total=ft(200), max_per_port=ft(200), max_rise_od_below=ft(80),
        # Outdoor-above rise is UNREAD: the TP-110 PDF returned no text to the fetch tool.
        precharged_length=ft(15), charge_oz_per_ft=0.55,
        source=_TP110 + ": <= 250 ft equivalent, <= 200 ft linear; outdoor below indoor <= "
               "80 ft; 0.55 oz/ft past 15 ft. " + _GLZS5_SPEC + ": charged for 15 ft. "
               "Outdoor-above rise and minimum length are UNREAD."),
    ports=(_port("power", Service.POWER_240, 12, None, (1, 0, 0)),
           _port("control", Service.POWER_24, 12, None, (1, 0, 0)),
           _port("liquid", Service.REFRIGERANT_LIQUID, 6, 0.375, (1, 0, 0)),
           _port("vapor", Service.REFRIGERANT_VAPOR, 8, 0.75, (1, 0, 0))),
    source=("Goodman GLZS5BA2410A: 24,000 Btu/h nominal, SEER2 15.2, single-stage, 29 x 29 x "
            "39 1/2 in., MCA 13.8 A / MOCP 20 A, 3/8 + 3/4 in. valves; airflow clearances "
            "10/10/18/20 in., 60 in. overhead. " + _GLZS5_SPEC + ". HSPF2 and the rated "
            "sensible cooling are UNREAD, so cooling_capacity_btuh is not stated. Equipment "
            "weight 171 lb (186 shipping): Goodman SS-GLZS5B-R32 p.3, "
            "https://www.goodmanmfg.com/docs/librariesprovider6/default-document-library/"
            "ss-glzs5b-r32.pdf (read 2026-12-25)."),
)

# Upflow cased A-coil, 17 1/2 in.: for a B (17 1/2) furnace, or an A (14) one, since
# IOG-2029A lets the coil be one size wider. The plan's CHPTA is the HORIZONTAL series.
GOODMAN_CAPTA2422B3 = EquipmentType(
    tag="EQ-T-GOODMAN-CAPTA2422B3", kind=EquipmentKind.AIR_HANDLER,
    name="Goodman CAPTA2422B3 cased upflow coil, R-32, 2 ton",
    footprint=(inch(17.5), inch(21)), height=inch(22),
    plan_symbol="goodman-capta-coil", weight_lb=40,
    ports=(_port("liquid", Service.REFRIGERANT_LIQUID, 11, 0.375, (-1, 0, 0)),
           _port("vapor", Service.REFRIGERANT_VAPOR, 13, 0.75, (-1, 0, 0)),
           _port("condensate", Service.DRAIN, 2, 0.75, (0, -1, 0)),
           # Cased coil: the furnace's supply air passes through it to the plenum on top.
           _port("supply", Service.SUPPLY_AIR, 22, None, (0, 0, 1))),
    source=("Goodman CAPTA2422B3: 17 1/2 W x 21 D x 22 H in., 1 1/2 - 2 ton, 3/8 in. liquid, "
            "3/4 in. suction, 40 lb, factory TXV. " + _COIL_SPEC + ". AHRI pairing with "
            "GLZS5BA2410A UNREAD."),
)

RHEEM_XG40T06PV40UO = EquipmentType(
    tag="EQ-T-RHEEM-XG40T06PV40UO", kind=EquipmentKind.WATER_HEATER,
    name="Rheem XG40T06PV40UO 40 gal power-vent water heater",
    footprint=(inch(19.75), inch(19.75)), height=inch(66.25), plan_symbol="water-heater",
    fuel="natural_gas", venting="power_vent", input_btuh=40000, storage_gallons=38,
    utilization_connection="cord_and_plug",
    vent_terminal_limits=VentTerminalLimits(
        above_grade=inch(12), opening_beside=ft(4), opening_above=ft(1),
        forced_inlet_above=ft(3), forced_inlet_within=ft(10),
        source=_RHEEM_IOM + ' p.18: "A= Clearance above grade ... 12 in"; operable window or '
               'door "4 ft (1.2 m) below or to side of opening; 1 ft (300 mm) above opening"; '
               '"K= ... mechanical air supply inlet 3 ft (91 cm) above if within 10 ft"; '
               'outside corner 24 in., inside corner 18 in., regulator vent 3 ft (not graded).'),
    needs=frozenset({Service.GAS, Service.POWER_120, Service.WATER_COLD, Service.WATER_HOT,
                     Service.FLUE}),
    # The spec sheet's equivalent lengths; material, slope and supports are UNREAD.
    vent_piping=VentPiping(
        lengths=(VentLengthRow(diameter=inch(2), max_equivalent=ft(55), min_equivalent=ft(7),
                               elbow_equivalent=ft(5)),
                 VentLengthRow(diameter=inch(3), max_equivalent=ft(150), min_equivalent=ft(7),
                               elbow_equivalent=ft(5))),
        source=_RHEEM_SPEC + ': vent 2 in. 7-55 ft, 3 in. 7-150 ft equivalent, "90 deg = 5 '
               'ft"; materials, slope, supports and 45s UNREAD.'),
    # Water: spec table E "Water Conn. Center" 8 in., A 66 1/4 in. to the top, 3/4 in. NPT;
    # the elevation draws hot on the left, cold on the right, seen from the front (+y local).
    ports=(_port("gas", Service.GAS, 14, 0.5, (1, 0, 0)),
           _port("power", Service.POWER_120, 60, None, (0, 0, 1)),
           ServicePort(tag="cold", service=Service.WATER_COLD,
                       position=(inch(4), ft(0), inch(66.25)), connection_size=inch(0.75),
                       direction=(0, 0, 1), certainty=PortCertainty.EXACT,
                       notes="Spec table E (8 in. centres) and A; cold right of centre."),
           ServicePort(tag="hot", service=Service.WATER_HOT,
                       position=(inch(-4), ft(0), inch(66.25)), connection_size=inch(0.75),
                       direction=(0, 0, 1), certainty=PortCertainty.EXACT,
                       notes="Spec table E (8 in. centres) and A; hot left of centre."),
           _port("flue", Service.FLUE, 66.25, 3, (0, 0, 1))),
    source=("Rheem XG40T06PV40UO: 40 gal nominal (38 rated), 40,000 Btu/h, UEF 0.69, FHR 86; "
            "66 1/4 in. to the top, 19 3/4 in. diameter, gas at 14 in., water 8 in. centres, "
            "T&P at 53 1/2 in.; vent 2 in. (7-55 ft) or 3 in. (7-150 ft) equivalent, "
            "90 deg = 5 ft. " + _RHEEM_SPEC + "."),
)

BROAN_B130E65RT = EquipmentType(
    tag="EQ-T-BROAN-B130E65RT", kind=EquipmentKind.ERV,
    name="Broan B130E65RT ERV, 119 cfm at 0.4 in. w.g., 5 in. top",
    # Height 21 1/2 vs 21 9/16 in. is UNREAD which; the larger is taken.
    footprint=(inch(16.125), inch(21)), height=inch(21.5625), plan_symbol="erv",
    fan_curve=((0.2, 131.0), (0.4, 119.0)), sensible_recovery_effectiveness=0.56,
    weight_lb=37, utilization_connection="cord_and_plug",
    ports=(_port("power", Service.POWER_120),
           *(_port(tag, service, 21.5625, 5, (0, 0, 1)) for tag, service in (
               ("supply", Service.SUPPLY_AIR), ("return", Service.RETURN_AIR),
               ("outdoor", Service.OUTDOOR_AIR), ("exhaust", Service.EXHAUST_AIR)))),
    source=("Broan B130E65RT: 35-131 cfm at 0.2 in. w.g., 35-119 at 0.4; 120 V, 2.4 A, 110 W; "
            "SRE 67% at 32 F and 56% at -13 F (66 cfm; the -13 F figure is the one authored); "
            "MERV 8; recirculation defrost; 5 in. top ports; 37 lb. " + _BROAN_ERV + ". HVI "
            "directory entry (1322.0403 R403.5.5 -13 F listing) UNREAD. Hoods per manual "
            "23832WEB rev. T 2.5: 18 in. above ground or snow, 6 ft intake to exhaust, intake "
            "10 ft from dryer, gas meter and combustion vents."),
)

PANASONIC_FV_0511VQ1 = RegisterType(
    tag="REG-T-PANASONIC-FV-0511VQ1", kind=DuctSystem.EXHAUST,
    name="Panasonic FV-0511VQ1 WhisperCeiling DC bath fan",
    footprint=(inch(13), inch(13)), height=inch(7.375), plan_symbol="register",
    needs=frozenset({Service.EXHAUST_AIR, Service.POWER_120}),
    ports=(_port("exhaust", Service.EXHAUST_AIR, 7.375, 4, (0, 0, 1)),
           _port("power", Service.POWER_120, 3.5)),
    source=("Panasonic FV-0511VQ1: Pick-A-Flow 50/80/110 cfm; < 0.3 sone at 0.1 in.; 4 or 6 "
            "in. duct; built-in damper; 10 1/4 x 10 1/4 x 7 3/8 in. housing, 13 x 13 in. "
            "grille; ENERGY STAR. Submittal IAQ19159ST, distributor copy: "
            "https://elliottelectric.com/Media/FV0511VQ1-PSN"),
)

# 260 cfm max, under the ~295 cfm at which decision #166's Table 501.4.1 asks for makeup air.
BROAN_BUEZ330SS = ApplianceType(
    tag="APPL-BROAN-BUEZ330SS", name='Broan BUEZ330SS 30" under-cabinet hood, 260 cfm, ducted',
    footprint=(inch(30), inch(17.5)), height=inch(6), plan_symbol="hood", exhaust_cfm=260,
    needs=frozenset({Service.POWER_120, Service.EXHAUST_AIR}),
    ports=(_port("power", Service.POWER_120, 6),
           _port("exhaust", Service.EXHAUST_AIR, 6, 7, (0, 0, 1))),
    source=('Broan BUEZ330SS: "Max. Blower Airflow 260 CFM" (not HVI certified); 3 1/4 x 10 '
            "in. rectangular or 7 in. round (BP87Q); 115 V, 1.8 A; 30 x 17 1/2 x 6 in.; 18-24 "
            "in. over the cooktop. Doc 99046091C, retailer copy: "
            "https://static.pcrichard.com/docs/BUEZ330SS_Specifications-Sheet_01.pdf"),
)

GAS_EQUIPMENT_TYPES = (GOODMAN_GM9S96_40, GOODMAN_GM9S96_60, GOODMAN_GLZS5BA2410A,
                       GOODMAN_CAPTA2422B3, RHEEM_XG40T06PV40UO, BROAN_B130E65RT)
