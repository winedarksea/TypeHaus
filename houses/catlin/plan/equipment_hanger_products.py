"""Strut hardware: EQ-B-ERV's trapeze (rod, strut, bridge lag) and RM-M-PANTRY's shelf post.

The maker's rows are the library's; ``structural.equipment_hangers`` grades them against the
case weight over the rod count. The pantry's bracket (FT-KIT-PANTRY-STRUT: one under each
shelf, cut to 15 5/8") and lag are read by hand in notes/pantry_climbable_shelving.md.
"""

from typehaus.library.hardware.strut import P1000_STRUT, STRUT_PRODUCTS
from typehaus.library.overrides import with_updates
from typehaus.model import Product

LAG_3_8_X_5 = Product(
    tag="PROD-LAG-3-8X5-ZN", brand="Generic", model="3/8\" x 5\" hex lag screw, zinc",
    name="3/8\" x 5\" hex lag screw with washer, through the strut web and 1/2\" gypsum "
         "into a 2x6 stud (13/32\" hole in the web, 1/4\" lead hole)",
    source="Commodity part. Withdrawal is NDS 12.2.1's W = 1800 G^1.5 D^0.75 over 2.78\" "
           "of thread (3\" less the tip), worked in notes/pantry_climbable_shelving.md.",
)

EQUIPMENT_HANGER_PRODUCTS = (
    *with_updates(STRUT_PRODUCTS, {P1000_STRUT.tag: {
        "source": P1000_STRUT.source + " Not graded: the trapeze spans 25\" and 47 lb; the "
                  "pantry post is lagged at every bracket."}}),
    LAG_3_8_X_5)
