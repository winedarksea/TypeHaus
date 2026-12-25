"""Air, vapour and water control membranes and foundation protection."""

from __future__ import annotations

from typehaus.model import Material

MATERIALS: tuple[Material, ...] = (
    Material(
        tag="epdm", name="EPDM accessory gasket / rubber foot", hatch="membrane",
        color="#242629",
        source="S-5! ColorGard SnoClip rubber foot; appearance only, thermal properties unset",
    ),
    Material(
        tag="air-barrier",
        name="Air/weather-resistive barrier",
        r_per_inch=0.0,
        # 1.8 oz/yd2 basis weight (TAPPI T-410), the same HomeWrap sheet.
        areal_density_kg_m2=0.061,
        vapor_permeance_perms=54.0,
        hatch="membrane",
        color="#4a4a4a",
        source="DuPont Tyvek HomeWrap physical-properties data sheet: 54 perm by "
        "ASTM E96-05 Method B (56 perm Method A) — a sheet rating, not perm-in",
    ),
    # BELOW-GRADE WATERPROOFING, and it is a different product from `air-barrier` above in
    # every way that matters: 0.05 perm against 54, adhered against hung, and required
    # rather than optional. Minnesota deleted IRC R406.1 outright (Minn. R. 1309.0406
    # subp. 1) and subp. 2 puts WATERPROOFING on every exterior foundation wall that
    # retains earth and encloses below-grade space — no high-water-table precondition, and
    # crawl spaces named. Authoring the layer as housewrap was how a 54-perm sheet came to
    # stand in for the one product the state does not let you omit.
    #
    # 60-mil rubberised-asphalt peel-and-stick sheet: item 5 of subp. 2's eight acceptable
    # materials ("40 mil polymer modified asphalt"), and the strongest published numbers of
    # the eight. Bituthene 3000 is the reference; Polyguard 650 and Carlisle MiraDRI 860
    # are equals. Specify `Bituthene Low Temperature` with `Primer B2 LVC` for a pour that
    # lands below 40 F — the standard grade gates the whole foundation on a warm week.
    Material(
        tag="waterproofing",
        name="Below-grade waterproofing (60 mil self-adhered rubberised asphalt)",
        r_per_inch=0.0,
        density=1100.0,
        vapor_permeance_perms=0.05,
        hatch="membrane",
        color="#2f2b2a",
        source="GCP Bituthene 3000 data sheet: 0.05 perm (ASTM E96 B), 300% "
        "elongation (D412), 200 ft hydrostatic head (D5385), 50 lb puncture "
        "(E154), crack-cycled 100x at -25 F unaffected (C836), 60 mil",
    ),
    # The sprayed form of subp. 2's item 5 itself: 40 mil (dry) polymer-modified asphalt, the
    # cheaper membrane a foundation sub sprays from a rig. No product is selected; the mil
    # thickness and the polymer modification are the specification.
    Material(
        tag="waterproofing-spray",
        name="Below-grade waterproofing (40 mil polymer-modified asphalt, spray-applied)",
        r_per_inch=0.0,
        # Tremco TUFF-N-DRI QC 90 data sheet: 60 mil wet, 8.2 lb/gal, 68% solids by weight = 1.0
        # kg/m2 cured.
        areal_density_kg_m2=1.0,
        hatch="membrane",
        color="#2a2726",
        source="Minn. R. 1309.0406 subp. 2 item 5, '40 mil polymer modified asphalt': a "
        "specification, not a product reading",
    ),
    # A capillary break on the footing top, brushed on before the wall is poured, so the wall
    # cannot wick footing moisture (BSC BSI-003). A coating: no depth of its own.
    Material(
        tag="footing-capillary-coating",
        name="Footing-top capillary break (brushed elastomeric/cementitious coating)",
        hatch="membrane",
        color="#3a3a3a",
        coating=True,
        source="specification, not a product reading: a capillary-break coating on the "
        "footing top under the foundation wall pour (BSC BSI-003)",
    ),
    # The drained plane on a retained face: a dimpled HDPE core with a bonded non-woven
    # filter fabric on the soil side. It is not a membrane and does not try to be — it
    # protects the membrane behind it and gives water a vertical path to the collector at
    # the footing, which is the thing a retaining-wall calculation assumes when it declines
    # to run a hydrostatic case. `vapor_permeance_perms` is deliberately high: a drainage
    # composite must not trap water against the waterproofing it protects.
    Material(
        tag="drainage-composite",
        name="Dimpled drainage composite with bonded filter fabric (0.4 in core)",
        r_per_inch=0.0,
        density=45.0,
        vapor_permeance_perms=10.0,
        hatch="membrane",
        color="#3f5a6b",
        source="generic HDPE dimple-sheet class (e.g. Cosella-Dorken Delta-Drain / "
        "Mar-flex ShoreDri): 0.4 in core, >=15 gal/min/ft in-plane flow at 1 ft "
        "head (ASTM D4716), 3,000+ psf compressive (D1621), AASHTO M288 class 2 "
        "non-woven bonded to the soil face. A PRODUCT CLASS, not a selection — "
        "the submittal is the engineer's",
    ),
    # Plain dimpled foundation membrane — the standard "dimpleboard": an HDPE sheet hung dimples
    # to the wall, no bonded fabric. The air gap behind it carries water down to the footing
    # drain. The sheet itself is vapour-tight; the permeance is the sheet's, not the gap's.
    Material(
        tag="dimple-board",
        name="Dimpled HDPE foundation membrane (5/16 in dimple)",
        r_per_inch=0.0,
        density=45.0,
        vapor_permeance_perms=0.1,
        hatch="membrane",
        color="#2f3a33",
        source="generic HDPE dimple-sheet class (e.g. Dorken DELTA-MS): 8 mm (5/16 in) "
        "dimple, ~5,200 psf compressive (ASTM D6364), 0.13 gal/SF air-gap "
        "volume, water- and vapour-impermeable sheet. A PRODUCT CLASS, not a "
        "selection",
    ),
    # The wet/humid-room air+vapour barrier: the layer a room run at 55-70% RH depends on,
    # and the one `building_science.humid_room_liner` keys on. Authored as a
    # **specification**, not a datasheet reading — 0.05 perm is the loosest a submitted
    # product may test at and still be IRC R702.7.1 Class I (<= 0.1 perm) with margin. That
    # is a different kind of number from the rest of this file and the `source` says so;
    # replace it with the selected product's own ASTM E96 result when one is chosen.
    #
    # It exists as a separate material from `air-barrier` (54 perm) precisely because those
    # two are opposites: one is a vapour-open weather barrier for the cold side, this is a
    # vapour-closed barrier for the warm side, and confusing them is the classic way to
    # build a wall that cannot dry in either direction.
    # Under-slab vapour retarder. There was no polyethylene in this catalog at all — the only
    # hit for the word was the radon sump basin — which is why the layer below every slab in
    # every house was simply absent, and why ``sheet.foundation.vapour_retarder`` fired
    # UNKNOWN on the permit sheet and nowhere else.
    #
    # 10 mil, Class A per ASTM E1745. The class is the specification that matters: E1745
    # grades a sheet on water-vapour transmission (0.01 perms or less after conditioning),
    # tensile strength and puncture resistance together, and Class A is the tier that
    # survives being walked on and having rebar chairs set on it. A 6-mil builder's poly is
    # the same polymer and none of the same product.
    Material(
        tag="polyethylene",
        name="Under-slab vapour retarder (10 mil, ASTM E1745 Class A)",
        r_per_inch=0.0,
        density=940.0,
        vapor_permeance_perms=0.01,
        hatch="membrane",
        color="#2e3d34",
        source="ASTM E1745 Class A: <=0.01 perms by ASTM E96 after the standard's "
        "conditioning, >=45 lbf/in tensile (E154), >=2,200 g puncture (D1709). "
        "IRC R506.2.3 requires a vapour retarder in contact with a slab's base "
        "course; ACI 302.2R and E1745 are what specify which one",
    ),
    # The batt's kraft facing, stapled to the stud faces: its own layer so the drawings name
    # the Class II retarder Minn. R. 1309.0702 requires them to (decision #163). Bought with
    # the batt, so it is never billed apart from it.
    Material(
        tag="kraft-facing",
        name="Kraft facing (Class II vapour retarder) on the cavity batt",
        r_per_inch=0.0,
        # 17.6 lb/1,000 sf: Johns Manville OEM kraft facing (JM_OEM_KFBI_DS), asphalt coat included.
        areal_density_kg_m2=0.0859,
        vapor_permeance_perms=1.0,
        hatch="membrane",
        color="#b08a5a",
        source="Owens Corning Fiberglas Batts & Rolls data sheet 10021569-H (07/2026): "
        "'Water Vapor Permeance 1 perm'; 'Kraft facing is a Class II vapor retarder. "
        "Cannot be left exposed'",
    ),
    # A variable-perm (smart) Class II retarder: closed in winter, opens to inward drying in
    # summer. The engine reads one permeance, so it carries the dry-cup (winter) figure.
    Material(
        tag="smart-vapor-retarder",
        name="Smart vapour retarder membrane (CertainTeed MemBrain)",
        r_per_inch=0.0,
        vapor_permeance_perms=1.0,
        hatch="membrane",
        color="#d8e4ea",
        source="CertainTeed MemBrain spec sheet 30-26-074 (07/2019): under 1 perm ASTM E96 "
        "dry cup, over 10 perm wet cup; the dry figure is the winter case (notes/p0_reads.md)",
    ),
    Material(
        tag="intello-plus",
        name="Smart vapour retarder membrane (pro clima INTELLO PLUS)",
        r_per_inch=0.0,
        # 0.36 oz/sf (110 g/m2, EN 1849-2), INTELLO PLUS spec sheet.
        areal_density_kg_m2=0.11,
        vapor_permeance_perms=0.23,
        hatch="membrane",
        color="#d8e4ea",
        source="pro clima INTELLO technical specs (proclima.com/products/internal-sealing/"
        "intello/technical-specs): 0.23 perm ASTM E96-A dry cup, the winter case; <0.13-13 "
        "perm humidity-variable (EN ISO 12572); ICC-ES ESR-4854",
    ),
    Material(
        tag="humid-room-membrane",
        trade="insulation",
        name="Self-adhered air/vapour barrier membrane (Class I)",
        r_per_inch=0.0,
        density=1000.0,
        vapor_permeance_perms=0.05,
        hatch="membrane",
        color="#3f4a52",
        source="specification, not a product datasheet: a fully-adhered sheet "
        "air/vapour barrier tested to ASTM E96 desiccant method at 0.05 perm "
        "or tighter, i.e. Class I per IRC R702.7.1 with margin",
    ),
    Material(
        tag="tile-uncoupling-membrane",
        name='Uncoupling membrane, 1/8"',
        hatch="membrane",
        color="#d9662a",
        source='companion layer under `tile` — Schluter DITRA or equivalent 1/8" '
        "polyethylene dimpled sheet, bedded in thinset. Carried so a takeoff "
        "orders it with the tile: it is what lets porcelain go over a wood "
        "deck without a crack-isolation gamble, and it is not in the tile "
        "row's own rate",
    ),
    Material(
        tag="roof-deck-vapor-barrier",
        name="Self-adhered roof deck vapour barrier",
        r_per_inch=0.0,
        vapor_permeance_perms=0.04,
        hatch="membrane",
        color="#4a4a4a",
        source="Published SBS self-adhered deck vapour barriers, ASTM E96 0.03-0.05 perm.",
    ),
    Material(
        tag="roof-vent-mat",
        name="Ventilated underlayment mat (nylon matrix)",
        r_per_inch=0.0,
        permeability_perm_in=120.0,
        hatch="membrane",
        color="#8a8f94",
        source=(
            "Open nylon-matrix ventilation mat; air permeance per ASHRAE/UAF still-air reference."
        ),
    ),
    Material(
        tag="roof-adhered-butyl-ht",
        name="High-temp self-adhered butyl roof membrane",
        r_per_inch=0.0,
        vapor_permeance_perms=0.05,
        hatch="membrane",
        color="#2f3134",
        source=(
            "GRACE ULTRA dimensional basis: 30 mil installed, 300 F; ASTM E96 "
            "and ASTM D1970."
        ),
    ),
    Material(
        tag="roof-adhered-asphalt-ht",
        name="High-temp self-adhered rubberized-asphalt roof underlayment",
        r_per_inch=0.0,
        vapor_permeance_perms=0.05,
        hatch="membrane",
        color="#2f3134",
        source=("GRACE Ice & Water Shield HT: 40 mil installed, rubberized asphalt, "
                "260 F service temperature, ASTM D1970; maximum ASTM E96 permeance 0.05 perm. "
                "https://ca.gcpat.com/en/solutions/products/"
                "grace-ice-water-shield-roofing-underlayment/grace-ice-water-shield-ht"),
    ),
    Material(
        tag="roof-underlayment-synthetic",
        name="Vapour-permeable synthetic roof underlayment",
        r_per_inch=0.0,
        # 20 lb per 500 sf roll: Malarkey Secure Start Permeable data sheet, SKU 1035.
        areal_density_kg_m2=0.195,
        vapor_permeance_perms=20.0,
        hatch="membrane",
        color="#3b3b3b",
        source="Vapour-permeable synthetic roof-underlayment technical data, ASTM E96.",
    ),
    Material(
        tag="foundation-coating-acrylic",
        trade="paint",
        name='Trowel-applied acrylic foundation coating over mesh (1/8")',
        r_per_inch=0.0,
        density=1400.0,
        vapor_permeance_perms=5.0,
        coating=True,
        hatch="concrete",
        color="#8e8f8c",
        source=(
            "Acrylic foundation-coating product data and exterior acrylic/stucco vapour references."
        ),
    ),
    Material(
        tag="foundation-protection-panel",
        name='Aluminium-faced foundation protection panel (1/2")',
        r_per_inch=0.0,
        density=1100.0,
        hatch="metal",
        color="#1c1f24",
        source=(
            "Aluminium-faced foundation-protection panel product class; no installed "
            "ASTM E96 value published."
        ),
    ),
    # The opening perimeter membrane and sill pan (resolve/opening_flashing.py): one
    # monolithic liquid application at every flashed rough opening.
    Material(
        tag="fluid-applied-flashing",
        name="Fluid-applied opening flashing membrane (AC148)",
        r_per_inch=0.0,
        vapor_permeance_perms=12.0,
        hatch="membrane",
        color="#7a2e26",
        source=(
            "Product class: a fluid-applied flashing evaluated to ICC-ES AC148 (e.g. "
            "PROSOCO R-Guard FastFlash, ESR-4363; Tremco ExoAir LF). 12 perms is the "
            "FastFlash TDS (ASTM E96 B) at its 12-15 mil film; AC148 grades water "
            "resistance only."
        ),
    ),
    # A concrete-wall window's buck wrap (resolve/concrete_window_buck.py, decision #172):
    # lapped from the buck face onto the foundation waterproofing.
    Material(
        tag="self-adhered-flashing",
        name="Self-adhered butyl/rubberized-asphalt opening flashing tape",
        r_per_inch=0.0,
        hatch="membrane",
        color="#2f2f33",
        source="Product class: self-adhered flashing to ASTM D1970 / AAMA 711 (e.g. Grace "
               "Vycor Plus, Protecto Wrap BT20XL); compatible with asphalt waterproofing",
    ),
    # The annulus seal where a run passes a fireblock (IRC R302.11 item 4). Billed by the
    # lineal foot of penetration perimeter (``takeoff/fireblocking.py``).
    Material(
        tag="firestop-sealant",
        name="Firestop sealant (intumescent / elastomeric, gun grade)",
        hatch="membrane",
        color="#c2402f",
        source=(
            "Product class: a sealant tested to ASTM E814 / UL 1479 through-penetration "
            "systems (e.g. 3M Fire Barrier Sealant FD 150+, Hilti CP 606). IRC R302.11 "
            "item 4 exempts the annular fill from ASTM E136; no vapour value is published."
        ),
    ),
    # The gasket under a PT sill plate on concrete, drawn as the return's 1/16" solid
    # (``resolve/sill_solids.py``). The product is billed by name in ``[sill_gaskets]``.
    Material(
        tag="sill-seal",
        name="Sill seal gasket (closed-cell foam or peel-and-stick, compressed)",
        hatch="membrane",
        color="#5f7f9a",
        source=(
            "Product class: a closed-cell polyethylene foam sill sealer, or a self-adhered "
            "sill membrane where the plate joint is the air barrier. A capillary and air "
            "break under the IRC R317.1 treated plate; no vapour value is published."
        ),
    ),
)
