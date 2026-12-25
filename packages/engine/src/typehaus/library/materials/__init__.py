"""The shared material catalog, in part ported from ifcplot/assemblies.py.

Water-vapour ratings follow the two-field split on ``Material``: ``permeability_perm_in`` is
permeability in US perm-inch for bulk substances, ``vapor_permeance_perms`` is the
thickness-independent ASTM E96 permeance of a finished sheet. Every value below cites the
published test or manufacturer datasheet it came from, per CONTRIBUTING §3. Where the
source publishes a *range* rather than a point value, the midpoint of that published range
is used and the range is quoted in ``source`` so the reader can see the spread; nothing
here is estimated from first principles. A material with no locatable source leaves the
field unset so the Glaser walk reports UNKNOWN naming it (#32) instead of guessing.
"""

from __future__ import annotations

from typehaus.library.decking import TREX_ENHANCE_BASICS, TREX_ENHANCE_BASICS_PRODUCT
from typehaus.library.materials import cladding as _cladding
from typehaus.library.materials import concrete_masonry as _concrete_masonry
from typehaus.library.materials import drywall_accessories as _drywall_accessories
from typehaus.library.materials import finishes as _finishes
from typehaus.library.materials import framing as _framing
from typehaus.library.materials import gypsum as _gypsum
from typehaus.library.materials import hardwoods as _hardwoods
from typehaus.library.materials import insulation as _insulation
from typehaus.library.materials import membranes as _membranes
from typehaus.library.materials import roofing as _roofing
from typehaus.library.materials import sheathing as _sheathing
from typehaus.library.materials import site as _site
from typehaus.model import Material, Product

# Each category keeps its rows in catalog order. ``_ORDER`` is the catalog order as it stood
# at the split, so every emitted listing reads as before; a row added since appends after
# it, in category order.
_ALL = (
    _framing.MATERIALS
    + _sheathing.MATERIALS
    + _insulation.MATERIALS
    + _membranes.MATERIALS
    + _cladding.MATERIALS
    + _roofing.MATERIALS
    + _gypsum.MATERIALS
    + _finishes.MATERIALS
    + _drywall_accessories.MATERIALS
    + _concrete_masonry.MATERIALS
    + _site.MATERIALS
    + _hardwoods.MATERIALS
    + (TREX_ENHANCE_BASICS,)
)
_ORDER = (
    "spf",
    "df-l-no2",
    "lsl",
    "lvl",
    "kdat",
    "pt-syp",
    "glulam-treated",
    "glulam-treated-df",
    "osb",
    "struct-1-plywood",
    "zip-r",
    "zip-sheathing",
    "polyiso",
    "fiberglass",
    "mineral-wool",
    "gwb",
    "gwb-x",
    "resilient-channel",
    "air-barrier",
    "waterproofing",
    "drainage-composite",
    "dimple-board",
    "closed-cell-spray-foam",
    "polyethylene",
    "capillary-break-stone",
    "footing-crushed-stone",
    "humid-room-membrane",
    "pvc-panel",
    "fiber-cement",
    "steel-stud",
    "standing-seam",
    "corrugated-panel-26",
    "corrugated-vent-strip",
    "concrete",
    "icf-eps",
    "plywood-subfloor",
    "eps",
    "xps",
    "cedar-tg",
    "cmu",
    "grout",
    "mortar",
    "stucco",
    "retaining-block",
    "composite-deck",
    "aluminum-deck",
    "polycarbonate-multiwall",
    "polycarbonate-solid",
    "aluminum-extrusion",
    "equipment-stand-aluminum",
    "latex-paint",
    "gwb-primer",
    "silicate-wash-white",
    "silicate-wash-white-block",
    "silicate-wash-white-brick",
    "oak",
    "lvp",
    "lvp-underlayment",
    "carpet",
    "carpet-pad",
    "tile",
    "tile-uncoupling-membrane",
    "sealed-concrete",
    "polished-concrete",
    "coated-concrete",
    "rubber",
    "vinyl-sheet",
    "eps-deck-form",
    "rootzone-sand",
    "usga-choker-sand",
    "usga-bridging-gravel",
    "geotextile-separation",
    "kbg-sod",
    "roof-deck-vapor-barrier",
    "roof-vent-mat",
    "roof-adhered-butyl-ht",
    "df-select-s4s",
    "cabinet-plywood",
    "cdx-plywood",
    "siding-303-mdo",
    "plywood-underlayment-sanded",
    "sauna-shiplap",
    "pet-felt-panel",
    "polyiso-foil",
    "blown-fiberglass",
    "fiberglass-r19",
    "fiberglass-r30c",
    "roof-underlayment-synthetic",
    "brick",
    "foundation-coating-acrylic",
    "foundation-protection-panel",
)
_BY_TAG = {m.tag: m for m in _ALL}
assert len(_BY_TAG) == len(_ALL) and set(_ORDER) <= set(_BY_TAG)
ALL_MATERIALS: tuple[Material, ...] = (
    tuple(_BY_TAG[t] for t in _ORDER)
    + tuple(m for m in _ALL if m.tag not in set(_ORDER))
)
#: The products those rows name. ``Library.product`` reads them after the house's own, so a
#: house that takes ``ALL_MATERIALS`` need not list them.
MATERIAL_PRODUCTS: tuple[Product, ...] = (TREX_ENHANCE_BASICS_PRODUCT,)
