"""Insulation: batts, boards, sprayed and blown."""

from __future__ import annotations

from typehaus.library.materials._common import _UAF
from typehaus.model import Material
from typehaus.quantities import inch

MATERIALS: tuple[Material, ...] = (
    Material(
        tag="polyiso",
        name="Polyisocyanurate CI",
        r_per_inch=5.6,
        # 2.0 pcf overall, nominal (ASTM D1622): Rmax Thermasheath data sheet.
        density=32.0,
        permeability_perm_in=1.0,
        hatch="rigid",
        color="#e8d64f",
        foam_plastic=True,
        air_impermeable=True,
        source=f"{_UAF}: 'Expanded polyurethane, R-11, board stock' 0.4-1.6 perm-in; "
        "midpoint of the published range",
    ),
    Material(
        tag="fiberglass",
        name="Fiberglass batt",
        r_per_inch=3.7,
        permeability_perm_in=116.0,
        density=16.0,
        hatch="batt",
        color="#f3c6d0",
        source="AHFC Alaska Building Manual Appendix 2: 100 mm (4 in.) glass fibre "
        "wool 28.97 perm = 116 perm-in; density 16 kg/m3 (1.0 pcf) as `fiberglass-r13`",
    ),
    # The acoustic partition's batt (INT_2X4_BATT_HALF): its density feeds wall dead load.
    Material(
        tag="fiberglass-r13",
        name="Fiberglass batt, R-13 unfaced, 3-1/2 in.",
        r_per_inch=13.0 / 3.5,
        permeability_perm_in=116.0,
        density=16.0,
        hatch="batt",
        color="#f3c6d0",
        source="Owens Corning Fiberglas Batts & Rolls 10021569-H (07/2026): R-13 unfaced for "
        "2x4; density 16 kg/m3 (1.0 pcf), within ASHRAE Fundamentals' 0.4-2.0 pcf "
        "glass-fibre batt range, so the dead load is not understated; permeability as `fiberglass`",
    ),
    # 5-1/2 in. R-20 for a 2x6 bay; its kraft facing is the `kraft-facing` layer.
    Material(
        tag="fiberglass-r20-kraft",
        name="Fiberglass batt, R-20 kraft-faced, 5-1/2 in.",
        r_per_inch=20.0 / 5.5,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="Owens Corning Fiberglas Batts & Rolls 10021569-H (07/2026): R-20 kraft, "
        "5.5 in. for 2x6; permeability as `fiberglass`",
    ),
    # The same batt, unfaced: the ISS wall's retarder is a membrane (decision 167).
    Material(
        tag="fiberglass-r20",
        name="Fiberglass batt, R-20 unfaced, 5-1/2 in.",
        r_per_inch=20.0 / 5.5,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="Owens Corning Fiberglas Batts & Rolls 10021569-H (07/2026): R-20 unfaced, "
        "5.5 in. for 2x6; permeability as `fiberglass`",
    ),
    # ZIP-R3's foam, inboard of the panel's OSB; authored as its own layer so the panel's
    # nominal R-3 and its low-perm facers each sit where they are.
    Material(
        tag="zip-r3-foam",
        name="ZIP System R-sheathing R-3, polyiso layer (1/2 in.)",
        r_per_inch=6.0,
        # 2.0 pcf, as `polyiso`.
        density=32.0,
        vapor_permeance_perms=1.0,
        foam_plastic=True,
        bonded_to_sheathing=True,
        hatch="rigid",
        color="#e8d64f",
        source="Huber ZIP System R-sheathing install manual HUB 3021: R-3 panel = 7/16 in. "
        "OSB + 1/2 in. foam, 15/16 in. overall; foam facer under 1 perm (notes/p0_reads.md)",
    ),
    Material(
        tag="zip-r6-foam",
        name="ZIP System R-sheathing R-6, polyiso layer (1 in.)",
        r_per_inch=6.0,
        # 2.0 pcf, as `polyiso`.
        density=32.0,
        # Huber states one ceiling for every thickness; taken at it, as `zip-r3-foam`.
        vapor_permeance_perms=1.0,
        foam_plastic=True,
        bonded_to_sheathing=True,
        hatch="rigid",
        color="#e8d64f",
        source="Huber ZIP System R-sheathing install manual HUB 3021: R-6 panel = 7/16 in. "
        "OSB + 1 in. foam, 1-7/16 in. overall; foam under 1 perm (notes/p0_reads.md)",
    ),
    Material(
        tag="fiberglass-r13-kraft",
        name="Fiberglass batt, R-13 kraft-faced, 3-1/2 in.",
        r_per_inch=13.0 / 3.5,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="R-13 kraft-faced batt for a 2x4 bay, the labelled R at 3.5 in. (FTC R-value "
        "rule, 16 CFR 460); permeability as `fiberglass`",
    ),
    Material(
        tag="mineral-wool",
        name="Mineral wool batt",
        r_per_inch=4.2,
        # 2 pcf (ASTM C167): ROCKWOOL Comfortbatt, Canadian data sheet; the US one says over 1.8.
        density=32.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#c7c2bd",
        source=f"{_UAF}: 'Mineral wool, unprotected' 116 perm-in; AHFC Appendix 2 "
        "gives 28.97 perm at 100 mm (4 in.), the same 116 perm-in",
    ),
    # Closed-cell (2 lb) spray polyurethane foam — what fills a rim cavity that no sheet
    # membrane can reach. It is the insulation, the air barrier AND the vapour retarder in
    # one bonded, seamless application, which is exactly why it is specified where a floor
    # band interrupts a wall's control layers: 3" runs about 0.53 perm, a Class II retarder,
    # with no seam to fail. `resolve/construction_rim.py` bills it by the lineal foot of rim.
    _CCSPF := Material(
        tag="closed-cell-spray-foam",
        name="Closed-cell spray polyurethane foam (2 lb)",
        r_per_inch=6.5,
        density=32.0,
        permeability_perm_in=1.6,
        hatch="batt",
        color="#e8d9b5",
        finish="spray-foam",
        foam_plastic=True,
        air_impermeable=True,
        source="published ccSPF range R-5.9 to R-7.0 per inch and ASTM E96 permeance "
        "1.2-2.0 perm at 1 in.; midpoints of the published ranges, per this "
        "file's convention",
    ),
    Material(
        tag="icf-eps",
        name="ICF EPS form",
        r_per_inch=4.0,
        # 1.5 pcf nominal, Type II: Intertek CCRR-1003 (BuildBlock).
        density=24.0,
        permeability_perm_in=3.9,
        hatch="rigid",
        color="#f0f0e6",
        foam_plastic=True,
        source=f"{_UAF}: 'Expanded polystyrene, bead' 2.0-5.8 perm-in; midpoint of "
        "the published range",
    ),
    Material(
        tag="eps",
        name="EPS rigid insulation",
        r_per_inch=4.0,
        # 1.5 pcf nominal, Type II: Cellofoam EPS physical properties, 2022-01-10.
        density=24.0,
        permeability_perm_in=3.9,
        hatch="rigid",
        color="#eef0f2",
        foam_plastic=True,
        source=f"{_UAF}: 'Expanded polystyrene, bead' 2.0-5.8 perm-in (midpoint); "
        'Type II datasheets publish 5.0 perm at 1", inside that band',
    ),
    Material(
        tag="xps",
        name="XPS rigid insulation",
        r_per_inch=5.0,
        # 1.45 pcf minimum, Type IV: Owens Corning 10015702, the ASTM C578-23 table.
        density=23.0,
        permeability_perm_in=1.2,
        hatch="rigid",
        color="#f2b8c6",
        foam_plastic=True,
        source=f"{_UAF}: 'Expanded polystyrene, extruded' 1.2 perm-in; Owens Corning "
        'FOAMULAR publishes 1.1 perm max at 1" by ASTM E96',
    ),
    # Intrinsic catalog facts are shared; each assembly carries its own thickness and use.
    Material(
        tag="eps-deck-form",
        name="BuildDeck EPS deck form",
        r_per_inch=2.9,
        permeability_perm_in=3.9,
        hatch="rigid",
        color="#f0f0e6",
        foam_plastic=True,
        source=(
            "BuildDeck installed-section R-values; EPS permeance from ASHRAE/UAF bead-EPS range."
        ),
    ),
    Material(
        tag="pet-felt-panel",
        trade="carpentry",
        name='PET acoustic felt panel, 1/2" (9mm+ compressed)',
        r_per_inch=3.5,
        density=200.0,
        permeability_perm_in=10.0,
        hatch="insulation",
        color="#6f7a72",
        finish="felted",
        source="Recycled-PET architectural acoustic panel technical data.",
    ),
    _POLYISO_FOIL := Material(
        tag="polyiso-foil",
        name="Foil-faced polyisocyanurate",
        r_per_inch=6.0,
        # 2.0 pcf, as `polyiso`.
        density=32.0,
        permeability_perm_in=0.03,
        hatch="rigid",
        color="#d9d2a8",
        foam_plastic=True,
        source="Foil-faced polyisocyanurate product data.",
    ),
    Material(
        tag="blown-fiberglass",
        name="Blown (loose-fill) fiberglass",
        r_per_inch=2.5,
        # R-49 at 0.735 lb/sf and 16.5 in. = 0.53 pcf: Owens Corning AttiCat coverage chart.
        density=8.6,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f6d9e1",
        source="NAIMA/manufacturer loose-fill fiberglass settled-density data.",
    ),
    Material(
        tag="blown-cellulose",
        name="Blown (loose-fill) cellulose, attic",
        r_per_inch=60.0 / 17.3,
        # 2.16 lb/sf at 17.3 in. = 1.5 pcf, the same card.
        density=24.0,
        permeability_perm_in=75.0,
        hatch="batt",
        color="#c9b79c",
        source="GreenFiber Sanctuary coverage card: R-60 at 17.3 in. installed, 86 bags/1000 sf "
        "(notes/p0_reads.md §3)",
    ),
    Material(
        tag="fiberglass-r19",
        name='Fiberglass batt, R-19 (6-1/4")',
        r_per_inch=3.04,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="R-19 fiberglass batt published loft and R-value.",
    ),
    # 10-1/4 in. for a 2x12 bay; a 1-1/2 in. baffle channel above it leaves 9-3/4 in.
    Material(
        tag="fiberglass-r38c-kraft",
        name="Fiberglass cathedral batt, R-38C kraft-faced, 10-1/4 in.",
        r_per_inch=38.0 / 10.25,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="Owens Corning Fiberglas Batts & Rolls 10021569-H (07/2026): R-38C kraft, "
        "10.25 in., 15.5/23.75 in. x 48 in.; permeability as `fiberglass`",
    ),
    Material(
        tag="fiberglass-r30c",
        name='Fiberglass cathedral batt, R-30C compressed to 6-7/8"',
        r_per_inch=3.78,
        # 1.0 pcf, as `fiberglass-r13`.
        density=16.0,
        permeability_perm_in=116.0,
        hatch="batt",
        color="#f3c6d0",
        source="Manufacturer compressed-batt R-value charts for R-30 cathedral batts.",
    ),
    # Polyiso foil-faced on BOTH faces with its own interior-exposure listing: the one board
    # here that may stand in a room without a thermal barrier (IRC R316.6 specific approval),
    # which is why it is a separate row and not the generic ``polyiso-foil`` above. The
    # thermal numbers are ``polyiso-foil``'s; the published R-6.5/in is not claimed.
    _POLYISO_FOIL.model_copy(update={
        "tag": "polyiso-foil-thermax",
        "name": "DuPont Thermax Sheathing, foil-faced polyiso",
        "thermal_barrier_listing": (
            "Intertek CCRR-0435 (rev. 2026-06-19) §5.5: Thermax boards may be installed "
            "without the IRC R316.4 / IBC 2603.4 thermal barrier; §5.1: max 4 in., any wall "
            "or floor/ceiling assembly, any type of structure, interior fasteners max 24 in. "
            "o.c. across / 48 in. along the board (NFPA 286, UL 1715)"),
        "source": (
            "DuPont Thermax Sheathing PIS 43-D100094 (2025-07-25): R-13 at 2 in., 0.03 perm, "
            "1 mil aluminum both faces; max use temperature 250 F per Thermax Heavy Duty PIS "
            "43-D100093"),
    }),
    # Rmax TSX-8500: glass-fibre-reinforced foil both faces, the board decision #164 leaves
    # exposed on the inside of a basement wall. The listing waives R316.4 on walls only and
    # only to 4 1/2", so those are fields (``code.R316_4`` grades the thickness), not prose.
    Material(
        tag="polyiso-tsx-8500",
        name="Rmax TSX-8500, glass-reinforced foil-faced polyiso",
        r_per_inch=16.7 / 2.5,
        # 2.0 pcf, as `polyiso`: the same maker.
        density=32.0,
        permeability_perm_in=0.03,
        hatch="rigid",
        color="#c9c7c0",
        foam_plastic=True,
        thermal_barrier_listing=(
            "DrJ TER 1309-03 (rev. 2026-06-09, renewal 2027-07-01) §6.6.2.1: TSX-8500 'up to "
            "4.5\" in walls only, or up to 12\" in ceilings only, are approved for use "
            "without a thermal barrier or ignition barrier' (UL 1715); §12.2.10 interior side "
            "of basement walls (ICC-ES ESR-1864 §4.3.1, Feb 2022, says the same)"),
        exposed_ok_walls_max=inch(4.5),
        source="DrJ TER 1309-03 §6.2 table: 2.50 in. R-16.7 (ASTM C518, 75 F); foil "
        "permeance as `polyiso-foil`. "
        "https://usa.sika.com/dam/dms/us01/6/RmaxTER1309-03_TS_TS-XP_TSX_FR_FRW.pdf",
    ),
    # DuPont FROTH-PAK: the two-cylinder closed-cell kit a crew sprays a rim with. ESR-3228
    # §4.6 lets 2" of it stand on sill plates and band joists with no barrier (R316.5.11).
    _CCSPF.model_copy(update={
        "tag": "ccspf-froth-pak",
        "name": "DuPont FROTH-PAK closed-cell spray foam (1.75 pcf)",
        "r_per_inch": 6.0,
        "density": 1.75 * 16.0185,
        "e84_indices": (25.0, 450.0),
        "e84_max_thickness": inch(2.0),
        "source": (
            "ICC-ES ESR-3228 (reissued Jan 2026, renewal Jan 2027): §3.1 1.75 pcf; §3.2 FSI "
            "<=25 / SDI <=450 (ASTM E84) at max 2 in.; Table 1 R-12 at 2 in.; §4.6 2 in. max "
            "on sill plates, band joists and headers without a barrier (IRC R316.5.11). "
            "Permeance as `closed-cell-spray-foam`. "
            "https://icc-es.org/wp-content/uploads/report-directory/ESR-3228.pdf"),
    }),
)
