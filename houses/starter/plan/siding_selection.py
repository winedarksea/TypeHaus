"""The starter's siding selection (notes/vinyl_siding.md); the library rows stay generic.

CertainTeed Monogram XL Double 4" in Colonial White: 0.046", the 20' length for the fewest
seams. Snow, Monogram's other white, is not made in XL. Every window and door is framed in a
3-1/2" lineal and every outside corner is a 6" SuperCorner (``VINYL_LINEAL_KIT``). The
soffit, gutters, leaders, fascia wrap and drip edge match the siding.
"""

from typehaus import Product, ft
from typehaus.model.cladding_trim import VINYL_LINEAL_KIT

_SPEC26 = "CertainTeed 2026 Siding Spec Guide"
_ESR = "ICC-ES ESR-1066 (reissued 05/2026, revised 06/2026)"
# Mean sRGB of the Colonial White (01) chip in CertainTeed's siding colour pocket guide
# (04-08-31, 2023; simulated colour, so confirm on a sample). Snow (31) reads #f3f4f2.
COLONIAL_WHITE = "#f6f5f2"

MONOGRAM_XL_D4 = Product(
    tag="PROD-CT-MONOGRAM-XL-D4-20-CW", brand="CertainTeed", model="33139",
    name='Monogram XL Double 4" Clapboard, 20 ft, Colonial White (01)',
    stock_length=ft(20), url="https://certainteed.com/siding/products/monogram/",
    source=f"{_SPEC26} p. 25: 33139, rough cedar, 0.046 in., 8 in. exposure, 3/4 in. "
           f"projection, 15 panels / 2 squares per carton. {_ESR} Table 2 (33139, 0.046, "
           "20-0), Table 3 (Monogram XL D4, nails 16 in. o.c. to studs: 126.5 psf under the "
           "2012-2018 IRC, 91.1 psf under 2021/2024). Monogram XL spec sheet (01/24): .092 in. "
           "RigidForm nail hem, ASTM D3679, VSI/Intertek PCL-0504, lifetime limited warranty "
           "with PermaColor fade protection.",
)
PERIMETER_SOFFIT = Product(
    tag="PROD-CT-PERIMETER-46230-CW", brand="CertainTeed", model="46230",
    name='Perimeter Triple 3-1/3" Hidden Vent Soffit, Colonial White (01)',
    stock_length=ft(12),
    source=f"{_SPEC26} p. 35: 46230, matte, 0.040 in., 12 ft, 9.65 sq in. NFA per sq ft, "
           "soffit use only; Colonial White listed.",
)
SIDING_PRODUCTS = (MONOGRAM_XL_D4, PERIMETER_SOFFIT)

_XL = {
    "color": COLONIAL_WHITE, "product_ref": MONOGRAM_XL_D4.tag, "trim_kit": VINYL_LINEAL_KIT,
    "siding_wind_rating_psf": 126.5,
    "source": f"{_ESR} Table 3 (Monogram XL D4, 16 in. nail to studs, 2012-2018 column), "
              "s.4.2.1 (1/32 in. under the head, 1 in. end laps, 1/4 in. clear of "
              "accessories), s.4.4 (0.120 in. shank, 0.313 in. head); CTS205 (nails 16 in. "
              "o.c., 1-1/4 in. into solid framing); double 4 in. = 8 in. per course",
}
_OVERRIDES = {
    "vinyl-lap-siding": {
        **_XL, "name": 'Vinyl lap siding, CertainTeed Monogram XL Double 4" (0.046 in.), '
                       "20 ft, Colonial White"},
    "vinyl-lap-siding-over-foam": {
        **_XL, "name": 'Vinyl lap siding, CertainTeed Monogram XL Double 4" (0.046 in.), '
                       "20 ft, Colonial White, over foam"},
    "vinyl-soffit-vented": {
        "color": COLONIAL_WHITE, "product_ref": PERIMETER_SOFFIT.tag,
        "name": 'Vented vinyl soffit, CertainTeed Perimeter Triple 3-1/3" hidden vent, '
                "Colonial White"},
    # Gutters, 3x4 leaders, fascia wrap and drip edge: one coil, matched to the siding.
    "aluminum-coil-prefinished": {
        "color": COLONIAL_WHITE,
        "name": "Prefinished aluminium coil stock, 0.019 in., colour-matched to CertainTeed "
                "Colonial White (01) (gutters, leaders, fascia wrap, drip edge)"},
}


def with_selected_siding(materials):
    """The library rows with the starter's siding, soffit and coil colour swapped in."""
    return tuple(m.model_copy(update=_OVERRIDES[m.tag]) if m.tag in _OVERRIDES else m
                 for m in materials)
