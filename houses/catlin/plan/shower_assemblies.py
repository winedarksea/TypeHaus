"""House mounting choices; hardware is included in existing fixture package quantities."""

from plan.bath_finish import THEME, themed

from typehaus.model import ShowerAssemblySpec, ShowerComponent, inch

# The rough valve in every shower here (``products_showering.py``).
VALVE_ROUGH = "PROD-DELTA-R10000-UNWS"
# RM-M-BATH2's trim and head follow finish.bath_theme.
THERMO_TRIM = themed("PROD-DELTA-T17T", "PROD-DELTA-T17T-SS")
_THERMO_HEAD = themed("PROD-MOEN-26008", "PROD-MOEN-26008SRN")


def combo(valve_face, wall_direction, *, thermo=False, standing=2):
    head_ref = _THERMO_HEAD if thermo else "PROD-MOEN-26010SRN"
    controls = ((ShowerComponent(name="volume", kind="volume", product_ref=THERMO_TRIM),
                 ShowerComponent(name="temperature", kind="temperature", vertical_offset=inch(1.5),
                                 product_ref=THERMO_TRIM)) if thermo else
                (ShowerComponent(name="control", kind="control"),))
    return ShowerAssemblySpec(
        valve_face=tuple(inch(value) for value in valve_face), wall_direction=wall_direction,
        standing_surface_height=inch(standing), finish=THEME if thermo else "brushed-nickel",
        valve_product_ref=VALVE_ROUGH,
        components=(*controls, ShowerComponent(name="head", kind="head", product_ref=head_ref),
                    ShowerComponent(name="handheld", kind="handheld", lateral_offset=inch(3.5),
                                    vertical_offset=inch(-3), relative_to_connection=True,
                                    product_ref=head_ref, connection="head")))


# RM-B-BATH's shower (2026-11-25; the sauna rinse until then): valve on the pan's south wall,
# W-B-SA-N. Body base is the slab; standing surface is the 2 in. pan, valve 51 7/16 in. over
# the slab, 4 in. east of the pan's centre to sit mid-bay between W-B-SA-N's 134" and 150"
# studs. No valve pocket: the wall is an ordinary 2x6 now, not a sauna liner.
BASEMENT_SHOWER = combo((4, -18, 51.4375), (0, -1))
# The neo-angle pan in the SE corner (rotation 270, 2026-12-21): W-B-SA-N is local +x, and the
# valve is 7 in. east of centre (local +y), x=201 3/4", between stud-005 and the condensate drop.
# It sprays north at the pan's fixed north glass, beside W-B-CS3's acrylic panel; the door is on
# the NW diagonal, west of the spray.
BASEMENT_NEO_SHOWER = combo((18, 7, 51.4375), (1, 0))
BATH2_SHOWER_ASSEMBLY = combo((0, 18, 48), (0, 1), thermo=True, standing=1.5)
ATTIC_SHOWER = combo((0, 18, 48), (0, 1))
TUB_SHOWER_ASSEMBLY = ShowerAssemblySpec(
    valve_face=(inch(-30), inch(0), inch(30)), wall_direction=(-1, 0),
    # Illustrative base thickness pending the delivered Sterling section.
    standing_surface_height=inch(2), valve_product_ref=VALVE_ROUGH,
    components=(ShowerComponent(name="control", kind="control", product_ref="PROD-DELTA-T14459-SS"),
                ShowerComponent(name="diverter", kind="diverter", vertical_offset=inch(12)),
                ShowerComponent(name="head", kind="head", product_ref="PROD-DELTA-52535-SS",
                                connection="diverter"),
                ShowerComponent(name="spout", kind="spout", vertical_offset=inch(-10),
                                product_ref="PROD-DELTA-T14459-SS"),
                ShowerComponent(name="handheld-connection", kind="outlet",
                                lateral_offset=inch(-8), vertical_offset=inch(18),
                                connection="diverter"),
                ShowerComponent(name="handheld", kind="handheld", lateral_offset=inch(-8),
                                vertical_offset=inch(26), connection="handheld-connection")))
# The right-drain twin (RM-S-SUITEBATH, 2026-11-28): valve at the +x end, handshower toward the
# back. Its metal follows finish.bath_theme.
THEME_TUB_TRIM = themed("PROD-DELTA-T14459", "PROD-DELTA-T14459-SS")
_THEMED = {"PROD-DELTA-T14459-SS": THEME_TUB_TRIM,
           "PROD-DELTA-52535-SS": themed("PROD-DELTA-52535", "PROD-DELTA-52535-SS")}
TUB_SHOWER_ASSEMBLY_RH = TUB_SHOWER_ASSEMBLY.model_copy(update={
    "valve_face": (inch(30), inch(0), inch(30)), "wall_direction": (1, 0), "finish": THEME,
    "components": tuple(c.model_copy(update={
        "lateral_offset": -c.lateral_offset,
        "product_ref": _THEMED.get(c.product_ref, c.product_ref)})
                        for c in TUB_SHOWER_ASSEMBLY.components)})
