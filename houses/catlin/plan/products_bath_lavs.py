"""Bathroom component identities; published sheets archived in notes/assets, read 2026-10-24.

The HAVBÄCK, ORRSJÖN, RÄNNILEN and Moen 6702 rows are the shared library's (decision #180).

Rough-in stations are installation design, not dimensions inferred from product photos.
Purchased top/basin combinations include their overflow and drain hardware.
"""

from library.placeables import HAVBACK_36_CABINET as HAVBACK_36
from library.placeables import MOEN_6702, ORRSJON_37, RANNILEN

from typehaus.model import Product

MOEN_6702BN = MOEN_6702.model_copy(update={
    "tag": "PROD-MOEN-6702BN", "model": "Genta LX 6702BN", "sku": "6702BN",
    "name": "Genta LX single-hole lavatory faucet, brushed nickel, metal pop-up included",
})
KRAUS_INDY = Product(
    tag="PROD-KRAUS-KBF-1401-SFS", brand="Kraus", model="Indy KBF-1401SFS", sku="KBF-1401SFS",
    name="Indy single-hole basin faucet, spot-free stainless steel",
    url="https://www.kraususa.com/media/catalog/product/documentation/KBF-1401-Spec-Sheet.pdf",
    source="Kraus KBF-1401 specification, read 2026-10-24, notes/assets/kraus-kbf-1401-spec.pdf: "
           "6 1/4 in. high, 5 1/8 in. reach, 4 5/8 in. spout height; 23 5/8 in. "
           "integrated supplies, 3/8 compression, 1 1/2 in. maximum deck. Drain separate.",
)
CHULTON_30 = Product(
    tag="PROD-KOHLER-REC39579", brand="Kohler", model="Chulton K-REC39579-ASB-0",
    name="Chulton 30 in. white floor vanity, quartz top and undermount vitreous china bowl",
    url="https://www.kohler.com/en/products/vanities/shop-vanities/chulton-30-bathroom-vanity-cabinet-with-sink-and-quartz-top-rec39579-asb",
    source="Kohler white-model dimensioned image, read 2026-10-24, "
           "notes/assets/kohler-chulton-30-dimensions.jpg: 30 15/16 x 22 7/16 in., "
           "39 5/16 in. overall including backsplash; ONE faucet hole, so 6702 fits. "
           "Kohler spec sheet K-REC39579-ASB US-CA p.1-3, read 2026-11-07: top 35 5/16 in. "
           "AFF under the 4 in. backsplash; rough-in area 27 in. wide, 7 3/16-32 1/4 in. AFF. "
           "p.1/p.3 one hole but p.2 says 3 holes on 8 in.: confirm one-hole top on delivery. "
           "https://techcomm.kohler.com/techcomm/pdf/K-REC39579-ASB_spec_US-CA_Kohler_en.pdf",
)
SEKTION_30 = Product(
    tag="PROD-IKEA-SEKTION-WALL-30-AXSTAD", brand="IKEA", model="SEKTION 30x15x30 AXSTAD",
    sku="694.614.71", name="SEKTION 30 x 14 3/4 x 30 in. wall cabinet, two AXSTAD matte white doors",
    url="https://www.ikea.com/us/en/p/sektion-wall-cabinet-with-2-doors-white-axstad-matte-white-s69461471/",
    source="IKEA US listing, read 2026-10-24; shelf/hinges included, suspension rail separate. "
           "House-fabricated plumbing chase and Corian bowl setout, not an IKEA bathroom assembly.",
)
SEKTION_24 = SEKTION_30.model_copy(update={
    "tag": "PROD-IKEA-SEKTION-WALL-24-AXSTAD", "model": "SEKTION 24x15x30 AXSTAD",
    "sku": "594.645.35", "name": "SEKTION 24 x 14 3/4 x 30 in. wall cabinet, two AXSTAD matte white doors",
    "url": "https://www.ikea.com/us/en/p/sektion-wall-cabinet-with-2-doors-white-axstad-matte-white-s59464535/",
})
HOUSE_TRAP = Product(
    tag="PROD-DEARBORN-707BN-1", brand="Dearborn", model="707BN-1", sku="707BN-1",
    name="1 1/4 in. 17 ga chrome-plated brass P-trap with cleanout and brass nuts; 1 1/2 in. wall adapter",
    url="https://www.oatey.com/products/P_041193054678/dearborn-114-in-brass-tubular-ptrap-with-cleanout",
    source="Oatey Dearborn 1 1/4 in. cleanout P-trap listing, read 2026-10-24; "
           "707BN-1, 17 ga chrome-plated brass. Installation uses a listed 1 1/2 in. "
           "wall transition; wall arm height is house installation design, not SKU geometry.",
)
SUNNERSTA_SINK = Product(
    tag="PROD-IKEA-SUNNERSTA-SINK", brand="IKEA", model="SUNNERSTA integral sink",
    name="SUNNERSTA kitchenette's included stainless sink (included in kitchenette price)",
    source="Owner selection 2026-10-24: existing SUNNERSTA sink; bowl station unverified, "
           "ports APPROXIMATE. IKEA AA-1851897-11 and the US page (art. 40313363) publish no "
           "bowl, drain or worktop station (read 2026-11-07): measure the owner's existing "
           "unit, then mark EXACT. This identity carries no separate sink charge.",
)
BATH_LAV_PRODUCTS = (MOEN_6702, MOEN_6702BN,
                     KRAUS_INDY, HAVBACK_36, ORRSJON_37, RANNILEN, CHULTON_30,
                     SEKTION_30, SEKTION_24, HOUSE_TRAP, SUNNERSTA_SINK)
