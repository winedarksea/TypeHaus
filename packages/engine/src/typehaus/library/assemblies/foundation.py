"""Foundation walls: cast concrete per IRC Table R404.1.2, and grouted block."""

from __future__ import annotations

from typehaus.library.assemblies._layers import (
    CONCRETE_BEARING,
    MASONRY_BEARING,
)
from typehaus.model import (
    Assembly,
    ConcreteSpec,
    ControlLayer,
    Layer,
    LayerFunction,
    MasonrySpec,
    inch,
)

# Minn. R. 1309.0402 (Table R402.2), severe weathering. The wall's top stands out of the
# ground: 3,000 psi with 5-7% air (fn. d). The slab needs 2,500; 3,000 is one strength to
# order, with no air under a troweled finish. No ACI exposure class is claimed: F1 asks 3,500.
_BASEMENT_WALL_MIX = ConcreteSpec(
    fc_psi=3000.0, air_content_pct=6.0, air_tolerance_pct=1.0,
    source="Minn. R. 1309.0402 Table R402.2, walls exposed to the weather, severe: 3,000 psi, "
           "5-7% total air (fn. d)")
_BASEMENT_SLAB_MIX = ConcreteSpec(
    fc_psi=3000.0,
    source="Minn. R. 1309.0402 Table R402.2, basement slab: 2,500 psi minimum, 3,000 ordered; "
           "no entrained air (troweled finish)")

# --- cast concrete foundation walls ----------------------------------------------
#
# The generic 8"/12" family. A house draws the pour from here rather than re-minting it,
# and adds its own outermost protective skin (parge, panel, veneer) on top of a ``_CORE``
# tuple where it wants one — that skin is a colour and exposure decision, which is a house
# decision, while the pour, the waterproofing, the two staggered 2" XPS courses and the
# bearing face are not.
#
# **8" vs 12" is a soil/height question, never a default.** IRC Table R404.1.2(8) is what
# decides it: at 45 psf/ft equivalent fluid density, a 10' wall retaining 7' of unbalanced
# fill takes 12" plain but 8" reinforced #6 @ 48" o.c. vertical. The 12" members here exist
# for the cases the table (or a cast deck bearing on the wall top beside the sill) actually
# earns them; picking one without reading the row for the wall's own height, backfill and
# soil class is how an unreinforced 8" wall gets built where the table required steel.
# ``structural.foundation_unbalanced_fill`` grades this from the STRUCTURE layer, so the
# thickness authored here is the thickness that gets checked.

_R404_SOURCE = ("IRC Table R404.1.2(8), plain and minimally reinforced concrete "
                "foundation walls: 45 psf/ft equivalent fluid density, 10 ft maximum "
                "wall height, 7 ft unbalanced backfill")

# Bare pours for interior cross / bearing walls — soil on neither face.
#
# **The ``INT`` token is load-bearing and must stay underscore-delimited.**
# ``mn_energy._is_interior_assembly`` is literally ``"INT" in tag.split("_")``; without it
# a bare concrete wall between two conditioned rooms is graded as basement envelope and
# fails on R-1.5. The token must not lead the tag either — ``INT_*`` is the acoustic
# namespace, whose test demands a published STC and a URL, and a cast wall has no lab test
# to cite.
FOUNDATION_WALL_8_INT = Assembly(
    tag="FOUNDATION_WALL_8_INT",
    role="foundation_wall",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
              function=LayerFunction.STRUCTURE),
    ),
    interfaces=(CONCRETE_BEARING,),
    source=_R404_SOURCE + "; 8 in. requires #6 at 48 in. o.c. vertical",
)

FOUNDATION_WALL_12_INT = Assembly(
    tag="FOUNDATION_WALL_12_INT",
    role="foundation_wall",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(12.0),
              function=LayerFunction.STRUCTURE),
    ),
    interfaces=(CONCRETE_BEARING,),
    source=_R404_SOURCE + "; 12 in. reads NR (no vertical reinforcement required)",
)

# A grouted block wall for a crawl space or a frost stem, waterproofed on the earth side. Its
# table is the masonry one, not R404.1.2(8): the house reads its own row for height and fill.
FOUNDATION_WALL_CMU_8 = Assembly(
    tag="FOUNDATION_WALL_CMU_8",
    role="foundation_wall",
    layers=(
        Layer(name="cmu", material_ref="cmu", thickness=inch(7.625),
              function=LayerFunction.STRUCTURE,
              masonry=MasonrySpec(unit_size="8x8x16 CMU", coursing=inch(8.0), core_fill=True)),
        Layer(name="waterproofing", material_ref="waterproofing-spray", thickness=inch(0.04),
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
    ),
    interfaces=(MASONRY_BEARING,),
    source="8 in. nominal block, 7 5/8 in. actual, every cell grouted; 40 mil polymer-modified "
           "asphalt waterproofing (Minn. R. 1309.0406 subp. 2 item 5)",
)

# Below-grade envelope cores, interior→exterior from the pour outward: whatever is inboard
# of the concrete is the consuming house's business, and so is whatever protects the foam
# outboard of it. Exported as bare layer tuples so a house can splat one and append its own
# skin without re-typing the pour — ``FOUNDATION_WALL_*_XPS4`` below are the skinless
# assemblies for a house that wants the core as-is.
#
# 2 x 2" rather than one 4" board: staggered joints, and 2" is the stocked thickness.
# Waterproofing outboard of the pour and inboard of the foam is where Minn. R. 1309.0406
# subp. 2 puts it, and it is also GCP's own instruction: "Insulation, if used, must be
# applied over the membrane."
#: Everything OUTBOARD of the pour, published separately because a house that states its own
#: mix has to author its own concrete layer and cannot splat one that carries somebody else's.
#: A ``ConcreteSpec`` is a purchase decision — one ticket from one plant — so it belongs to
#: the house, and the library must not put one in a shared core. Slicing this out of the core
#: at the point of use is not open to a house either: ``plan/*.py`` is the constrained
#: editable dialect, which forbids subscripting.
FOUNDATION_WALL_XPS4_OUTBOARD = (
    Layer(name="waterproofing", material_ref="waterproofing", thickness=inch(0.06),
          function=LayerFunction.MEMBRANE,
          control={ControlLayer.AIR, ControlLayer.WATER}),
    Layer(name="xps-a", material_ref="xps", thickness=inch(2.0),
          function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
    Layer(name="xps-b", material_ref="xps", thickness=inch(2.0),
          function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
)

FOUNDATION_WALL_8_XPS4_CORE = (
    Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
          function=LayerFunction.STRUCTURE),
    *FOUNDATION_WALL_XPS4_OUTBOARD,
)

FOUNDATION_WALL_12_XPS4_CORE = (
    Layer(name="concrete", material_ref="concrete", thickness=inch(12.0),
          function=LayerFunction.STRUCTURE),
    *FOUNDATION_WALL_XPS4_OUTBOARD,
)

# 8" + waterproofing + 4" XPS = 12.06" total, ~R-21.8.
FOUNDATION_WALL_8_XPS4 = Assembly(
    tag="FOUNDATION_WALL_8_XPS4",
    role="foundation_wall",
    layers=FOUNDATION_WALL_8_XPS4_CORE,
    interfaces=(CONCRETE_BEARING,),
    source=_R404_SOURCE + "; 8 in. requires #6 at 48 in. o.c. vertical. Exterior "
                          "insulation 2 x 2 in. XPS over waterproofing per Minn. R. "
                          "1309.0406 subp. 2, which deletes IRC R406.1",
)

# 12" + the same tail = 16.06".
FOUNDATION_WALL_12_XPS4 = Assembly(
    tag="FOUNDATION_WALL_12_XPS4",
    role="foundation_wall",
    layers=FOUNDATION_WALL_12_XPS4_CORE,
    interfaces=(CONCRETE_BEARING,),
    source=_R404_SOURCE + "; 12 in. reads NR (no vertical reinforcement required). "
                          "Exterior insulation 2 x 2 in. XPS over waterproofing per "
                          "Minn. R. 1309.0406 subp. 2, which deletes IRC R406.1",
)

# --- the Cape basement (decision #164) -------------------------------------------
#
# Interior -> exterior: exposed TSX-8500 (R-16.7) tight to the pour, the pour, 40 mil sprayed
# polymer-modified asphalt (Minn. R. 1309.0406 subp. 2 item 5) and DELTA-MS dimple board
# (ESR-2303 §5.7) against the backfill. The membrane's wall-top wrap is the sill gasket the
# PT sill rule derives (full width, closed cell). The foam stays exposed only under its
# listing: walls only, 4 1/2" max (DrJ TER 1309-03 §6.6.2.1), which ``code.R316_4`` grades.
FOUNDATION_WALL_8_WP_DIMPLE_POLYISO = Assembly(
    tag="FOUNDATION_WALL_8_WP_DIMPLE_POLYISO",
    role="foundation_wall",
    layers=(
        Layer(name="polyiso", material_ref="polyiso-tsx-8500", thickness=inch(2.5),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
              function=LayerFunction.STRUCTURE, concrete=_BASEMENT_WALL_MIX),
        Layer(name="waterproofing", material_ref="waterproofing-spray", thickness=inch(0.04),
              function=LayerFunction.MEMBRANE,
              control={ControlLayer.AIR, ControlLayer.WATER}),
        Layer(name="dimple-board", material_ref="dimple-board", thickness=inch(0.3125),
              function=LayerFunction.DRAINAGE, control={ControlLayer.DRAINAGE}),
    ),
    interfaces=(CONCRETE_BEARING,),
    source=_R404_SOURCE + "; 8 in. requires #6 at 48 in. o.c. vertical. 2 1/2 in. Rmax "
                          "TSX-8500 inboard per Minn. R. 1322 R402.1.1.5 (tight to the wall, "
                          "edges sealed); 40 mil polymer-modified asphalt waterproofing "
                          "(Minn. R. 1309.0406 subp. 2 item 5) under Delta-MS (ESR-2303)",
)

# The basement slab (IRC R506): 4" concrete on a 10 mil E1745 Class A retarder (R506.2.3)
# on 4" of clean #57 stone, which is also the radon gas-permeable layer (1303.2402 subp. 1).
SLAB_4_POLY10_STONE4 = Assembly(
    tag="SLAB_4_POLY10_STONE4",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE),
        Layer(name="vapour-retarder", material_ref="polyethylene", thickness=inch(0.01),
              function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR}),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="IRC R506.1 4 in. slab; R506.2.3 vapour retarder (10 mil, ASTM E1745 Class A, "
           "laps 12 in. per Minn. R. 1303.2402 subp. 2); R506.2.2 4 in. base course",
)

# The two-storey starter's slab: the same pour, retarder and stone, over 2" of XPS (ASTM
# C578 Type IV, 25 psi). Not code-required below 24" of grade; an owner pick (R-10).
SLAB_4_XPS2_POLY10_STONE4 = Assembly(
    tag="SLAB_4_XPS2_POLY10_STONE4",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(4.0),
              function=LayerFunction.STRUCTURE, concrete=_BASEMENT_SLAB_MIX),
        Layer(name="vapour-retarder", material_ref="polyethylene", thickness=inch(0.01),
              function=LayerFunction.MEMBRANE, control={ControlLayer.VAPOR}),
        Layer(name="xps", material_ref="xps", thickness=inch(2.0),
              function=LayerFunction.INSULATION, control={ControlLayer.THERMAL}),
        Layer(name="capillary-break", material_ref="capillary-break-stone", thickness=inch(4.0),
              function=LayerFunction.SHEATHING),
    ),
    source="IRC R506.1 4 in. slab; R506.2.3 vapour retarder (10 mil, ASTM E1745 Class A); "
           "2 in. XPS ASTM C578 Type IV (25 psi), R-10, optional below 24 in. of grade "
           "(Minn. R. 1322 Table R402.1.2 note); R506.2.2 4 in. base course",
)

# Minn. R. 1309.0402 (Table R402.2) asks 5,000 psi of a footing at every weathering level;
# fn. g's 2,500 psi needs an approved admixture. Below frost, so no entrained air.
_FOOTING_MIX = ConcreteSpec(
    fc_psi=5000.0, exposure_f="F0", exposure_s="S0", exposure_w="W1", exposure_c="C1",
    chloride_ion_max_pct=0.30,
    source="Minn. R. 1309.0402 Table R402.2 footings row, 5,000 psi; ACI 318-19 Table "
           "19.3.2.1 F0/S0/W1/C1; no air, fiber or SCM asked for")

# A plain strip footing; the depth is the Footing's own.
FOOTING_STRIP = Assembly(
    tag="FOOTING_STRIP",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
              function=LayerFunction.STRUCTURE, concrete=_FOOTING_MIX),
    ),
    source="plain concrete strip footing (IRC R403.1)",
)

# The same strip with a capillary-break coating on its top, under the wall pour.
FOOTING_CAPILLARY_COAT = Assembly(
    tag="FOOTING_CAPILLARY_COAT",
    layers=(
        Layer(name="concrete", material_ref="concrete", thickness=inch(8.0),
              function=LayerFunction.STRUCTURE, concrete=_FOOTING_MIX),
        Layer(name="capillary-break", material_ref="footing-capillary-coating",
              thickness=inch(0.0625), function=LayerFunction.MEMBRANE,
              control={ControlLayer.WATER}),
    ),
    source="plain concrete strip footing (IRC R403.1) with a brushed capillary-break coat "
           "on its top before the wall is poured",
)
