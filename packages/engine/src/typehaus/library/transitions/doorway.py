"""Opt-in doorway floor transitions: stock products and section builders for ``Door.doorway``.

Sections are schematic design selections, so a schedule keeps them pending until a supplier's
section replaces them. Section x is the wall normal with +x on the HIGH floor; ``sign`` is the
side of the host wall's normal that floor is on. Finish pairs and rises are the house's.
"""

from __future__ import annotations

from typehaus.model import DoorwayProductSpec, DoorwaySectionPart, Product

_IN = 0.0254
_DRAWING = "schematic design section; supplier section pending"

CARPET_ZBAR = Product(
    tag="PROD-CARPET-ZBAR", brand="Generic", name="Aluminium carpet Z-bar gripper, 36 in.",
    source="Carpet tucked into an aluminium Z-bar fastened to the subfloor against the hard "
           "floor's edge. Brand and section to the installer.")
OAK_REDUCER = Product(
    tag="PROD-OAK-REDUCER", brand="Site-milled", name="Site-milled oak reducer / saddle",
    source="Milled and finished with the floor by the floor installer.")
SCHIENE = Product(
    tag="PROD-SCHLUTER-SCHIENE", brand="Schluter", model="SCHIENE (aluminium)",
    name="Schluter-SCHIENE tile edge profile, height to the tile",
    url=("https://www.schluter.com/schluter-us/en_US/Profiles/For-Floors/"
         "Same-height-Transitions/Schluter%C2%AE-SCHIENE/p/A80"),
    source="Same-height transition: the anchoring leg sets in the tile bed and the oak "
           "butts the profile with a 1/4 in. silicone movement joint. Pick the height "
           "to the delivered tile (A80 is 5/16 in.).")
RUBBER_REDUCER = Product(
    tag="PROD-RUBBER-REDUCER", brand="Generic", name="Bevelled rubber reducer edge",
    source="Rubber reducer edge, height to suit, glued to the substrate. Brand to the "
           "installer; confirm the height range.")


def part(name: str, material: str, points_in) -> DoorwaySectionPart:
    """One section polygon from (x, z) inches."""
    return DoorwaySectionPart(name=name, material_ref=material,
                              polygon_m=tuple((x * _IN, z * _IN) for x, z in points_in))


def transition(product, variant, installation, *, sign, rise_in, max_in, pairs, edges_in,
               parts, min_in=0.0, url="", drawing=_DRAWING,
               purchase="separate") -> DoorwayProductSpec:
    return DoorwayProductSpec(
        product_ref=product.tag, variant=variant, role="transition", source_url=url,
        source_drawing=drawing, installation=installation, parts=parts,
        section_documented=True, datum="lower_floor", positive_normal_sign=sign,
        higher_floor_side=1, floor_contact_heights_m=(0.0, rise_in * _IN),
        minimum_floor_difference_m=min_in * _IN, maximum_floor_difference_m=max_in * _IN,
        compatible_finish_pairs=pairs, purchase=purchase,
        floor_finish_edges_m=(edges_in[0] * _IN, edges_in[1] * _IN))


def z_bar(product, variant, installation, *, sign, rise_in, max_in, pairs, **kw):
    """Carpet tucked into a Z-bar: web on the hard floor's edge, tooth flange under the carpet."""
    return transition(product, variant, installation, sign=sign, rise_in=rise_in,
                      max_in=max_in, pairs=pairs, edges_in=(0.0, 0.0),
                      parts=(part("z-bar", "aluminum-extrusion",
                                  ((0, -0.25), (0.0625, -0.25), (0.0625, -0.0625),
                                   (0.75, -0.0625), (0.75, 0), (0, 0))),), **kw)


def bevel_reducer(product, variant, installation, material, *, sign, rise_in, run_in,
                  depth_in, land_in, max_in, pairs, min_in=0.0, **kw):
    """A reducer seated ``depth_in`` below the low floor, bevelled ``run_in`` down to it."""
    return transition(product, variant, installation, sign=sign, rise_in=rise_in,
                      max_in=max_in, min_in=min_in, pairs=pairs, edges_in=(-run_in, land_in),
                      parts=(part("reducer", material,
                                  ((-run_in, -depth_in), (land_in, -depth_in),
                                   (land_in, rise_in), (0, rise_in), (-run_in, 0))),), **kw)


def flush_edge(product, variant, installation, *, sign, pairs, depth_in=0.3125,
               width_in=0.0625, **kw):
    """An edge profile between two floors on one plane."""
    return transition(product, variant, installation, sign=sign, rise_in=0.0, max_in=width_in,
                      pairs=pairs, edges_in=(0.0, width_in),
                      parts=(part("profile", "aluminum-extrusion",
                                  ((0, -depth_in), (width_in, -depth_in), (width_in, 0),
                                   (0, 0))),), **kw)
