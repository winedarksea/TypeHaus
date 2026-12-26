"""IKEA HAVBÄCK wall-hung vanities on an ORRSJÖN top and RÄNNILEN trap (decision #180).

Opt-in (``HAVBACK_TYPES``, ``HAVBACK_PRODUCTS``), not in ``STARTER_FIXTURE_TYPES``. A row
carries the cabinet, top and trap; the house adds its faucet, pulls and wall-stub ports
with ``model_copy``. Each hangs on its rail with the rim at 36 in. AFF.
"""

from __future__ import annotations

from typehaus.library.placeables._zones import front_zone
from typehaus.library.placeables.fixtures import (
    LAV_STUB_AFF_IN,
    LAV_STUB_NOTE,
    lav_drain,
)
from typehaus.library.placeables.ports import water_stubs
from typehaus.model import (
    FixtureType,
    Footprint2D,
    Material,
    ModelRepresentation,
    Mount,
    Product,
    ProductPart,
    Service,
    inch,
    pt,
)

NEEDS = frozenset({Service.DRAIN, Service.WATER_HOT, Service.WATER_COLD, Service.VENT})

HAVBACK_36_CABINET = Product(
    tag="PROD-IKEA-HAVBACK-36-BEIGE", brand="IKEA", model="HAVBÄCK 36", sku="305.740.11",
    name="HAVBÄCK 36 x 21 x 25 1/8 in. wall-hung two-drawer vanity, matte beige",
    url="https://www.ikea.com/us/en/p/havbaeck-bathroom-vanity-with-drawers-beige-30574011/",
    source="IKEA US 305.740.11 and AA-2400661-2, read 2026-11-21. Rear plumbing space, "
           "supplied suspension rail and 5/8 in. drawer fronts. Cabinet, ORRSJÖN and "
           "RÄNNILEN are sold together as 396.344.35. BAGGANÄS pulls are separate.",
)
HAVBACK_30_CABINET = Product(
    tag="PROD-IKEA-HAVBACK-30-BEIGE", brand="IKEA", model="HAVBÄCK 30", sku="505.740.10",
    name="HAVBÄCK 30 x 21 x 25 1/8 in. wall-hung two-drawer vanity, beige",
    url="https://www.ikea.com/us/en/p/havbaeck-bathroom-vanity-with-drawers-beige-50574010/",
    source="IKEA US 505.740.10 and AA-2400661-2, read 2026-12-21: 30 x 21 x 25 1/8 in., "
           "5/8 in. drawer fronts, suspension rail included; piping passes the back, wall "
           "or floor outlet. No rear plumbing dimension is published. Sold with ORRSJÖN 31 "
           "and RÄNNILEN as 996.299.59. Pulls and legs are separate.",
)
ORRSJON_37 = Product(
    tag="PROD-IKEA-ORRSJON-37", brand="IKEA", model="ORRSJÖN 37", sku="705.451.06",
    name="ORRSJÖN 37 x 21 3/4 in. white ceramic single bowl top, overflow, single faucet hole",
    url="https://www.ikea.com/us/en/p/orrsjoen-sink-white-70545106/",
    source="IKEA US 705.451.06 and AA-2376395-4, read 2026-11-21: "
           "37 x 21 3/4 in., centered single bowl and faucet. Ceramic rises 2 1/2 in. above "
           "the cabinet. RÄNNILEN separately packaged. No dimensioned bowl/drain center or "
           "fixed wall stub elevation in the installation sheet; house setout in lav_types.py.",
)
ORRSJON_31 = Product(
    tag="PROD-IKEA-ORRSJON-31", brand="IKEA", model="ORRSJÖN 31", sku="706.054.40",
    name="ORRSJÖN 31 x 21 3/4 in. white ceramic single bowl top, overflow, 8 in. widespread",
    url="https://www.ikea.com/us/en/p/orrsjoen-sink-white-70605440/",
    source="IKEA US 706.054.40 and AA-2553395-2, read 2026-12-21: 31 x 21 3/4 x 2 1/2 in., "
           "for a 30 in. cabinet; drilled for an 8 in. widespread faucet (three holes on "
           "the sheet's 30 in. figure), overflow ring included. Bowl size and drain centre "
           "are unpublished.",
)
RANNILEN = Product(
    tag="PROD-IKEA-RANNILEN", brand="IKEA", model="RÄNNILEN 1-bowl", sku="504.224.13",
    name="RÄNNILEN single-bowl space-saving water trap",
    url="https://www.ikea.com/us/en/assembly_instructions/raennilen-water-trap-1-bowl__AA-2141893-6-100.pdf",
    source="IKEA US AA-2141893-6, read 2026-10-24, archived in notes/assets: "
           "1 1/2 in. wall outlet; cut-to-fit horizontal/vertical tubes, no fixed AFF outlet. "
           "IKEA US pairs it with ORRSJÖN; accepted under owner policy.",
)
BAGGANAS_PULL_BLACK = Product(
    tag="PROD-IKEA-BAGGANAS-PULL-BLACK", brand="IKEA", model="BAGGANÄS black handle",
    sku="803.384.13", name="BAGGANÄS black pull, 5 5/8 inches, with washers", pack_quantity=2,
    url="https://www.ikea.com/us/en/p/bagganaes-handle-black-80338413/",
    source="IKEA US read 2026-10-22: length 5 5/8, hole spacing 5 1/16, projection 1 1/4, "
           "width 3/8 inch; $9/2-pack. One horizontal pull per kitchen drawer front. "
           "Use the included washers. The custom garage retains its lift/roll-up operation.",
)
# Single hole: fits ORRSJÖN 37, not the 8 in. drilled ORRSJÖN 31.
MOEN_6702 = Product(
    tag="PROD-MOEN-6702", brand="Moen", model="Genta LX 6702", sku="6702",
    name="Genta LX single-hole lavatory faucet, chrome, metal pop-up included",
    url="https://www.moen.com/products/6702",
    source="Moen 6702sp.pdf, read 2026-10-24, notes/assets/moen-6702-spec.pdf: "
           "8 7/16 in. overall, 4 9/16 in. reach, 3/8 compression supplies; optional "
           "4 in. centerset plate. 2 1/2 in. recommended rear clearance. Not for 8 in. drilling.",
)
FAUCET_CHROME = Material(tag="faucet-chrome", name="Polished chrome faucet finish",
                         color="#cbd2d8", finish="polished")


def havback(width_in: int, top_in: int, cabinet: Product, top: Product, source: str) -> FixtureType:
    """A HAVBÄCK on its ORRSJÖN: the case is flush with the top's back edge."""
    half, front, back = width_in / 2, 21.75 / 2 - 21, 21.75 / 2
    return FixtureType(
        tag=f"FX-HAVBACK-{width_in}",
        name=f"HAVBÄCK {width_in} matte beige with ORRSJÖN {top_in} single-bowl top",
        footprint=(inch(top_in), inch(21.75)), height=inch(27.625 + 8.4375),
        flood_rim_height=inch(27.625),  # 36 in. rim AFF on its 8 3/8 in. mount
        mount=Mount(elevation=inch(8.375)),
        plan_symbol="drawer-vanity", basin=True, needs=NEEDS,
        ports=(*lav_drain(21.75, mount=8.375),
               *(water_stubs(21.75 / 2, LAV_STUB_AFF_IN - 8.375, note=LAV_STUB_NOTE)
                 if width_in == 30 else ())),
        product_ref=cabinet.tag,
        parts=(ProductPart(role="basin", product_ref=top.tag),
               ProductPart(role="trap", product_ref=RANNILEN.tag)),
        cabinet_body_footprint=Footprint2D(points=(
            pt(inch(-half), inch(front)), pt(inch(half), inch(front)),
            pt(inch(half), inch(back)), pt(inch(-half), inch(back)),
        )),
        model_representation=ModelRepresentation(
            symbol="havback-vanity", material_refs={"faucet": FAUCET_CHROME.tag},
        ),
        clearances=(front_zone(inch(top_in), inch(21.75), inch(21), "lavatory front clearance"),),
        source=source,
    )


_HEIGHT = " Cabinet 25 1/8 + top 2 1/2 = 27 5/8 in.; the height adds an 8 7/16 in. faucet band."
HAVBACK_36 = havback(36, 37, HAVBACK_36_CABINET, ORRSJON_37,
                     "IKEA US combination 396.344.35, cabinet assembly AA-2400661-2." + _HEIGHT)
HAVBACK_30 = havback(30, 31, HAVBACK_30_CABINET, ORRSJON_31,
                     "IKEA US combination 996.299.59, cabinet assembly AA-2400661-2, read "
                     "2026-12-21. The top takes an 8 in. widespread faucet." + _HEIGHT)
HAVBACK_TYPES = (HAVBACK_36, HAVBACK_30)
HAVBACK_PRODUCTS = (HAVBACK_36_CABINET, HAVBACK_30_CABINET, ORRSJON_37, ORRSJON_31, RANNILEN,
                    BAGGANAS_PULL_BLACK, MOEN_6702)
