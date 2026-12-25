"""Which finish and stock each generated stair member carries."""

from __future__ import annotations

from dataclasses import replace

from typehaus.model.spatial import Stair
from typehaus.resolve.model import FramedMember, ResolvedModel
from typehaus.resolve.stairs.common import _millwork_standard


def _same_riser(face, lip) -> bool:
    """A riser's covering and a lip over it share their plan edge."""
    from shapely.geometry import Polygon

    return Polygon(face.outline).distance(Polygon(lip.outline)) < 1e-4


def _head_nosing_material(model: ResolvedModel, stair: Stair) -> str | None:
    """The authored stairhead nosing, else the flight's own tread stock, else the house tread
    stock for a flight it scopes. A covered tread's stock is a substrate, not a nosing."""
    if stair.head_nosing_material is not None:
        return stair.head_nosing_material
    if stair.tread_material is not None and stair.finish_material is None:
        return stair.tread_material
    standard = _millwork_standard(model)
    if standard is not None and stair.tag in standard.tread_stairs:
        return standard.tread_material_ref
    return None


def _finish_materials(model: ResolvedModel,
                      stair: Stair) -> tuple[str | None, str | None, str | None]:
    """``(tread, landing, riser)`` finish refs: the flight's own ``tread_material``, else the house
    ``MillworkStandard`` that scopes it — so the treads the viewer textures are the ones
    ``haus millwork`` cuts, declared once."""
    standard = _millwork_standard(model)
    tread = stair.tread_material
    scoped = standard is not None and stair.tag in standard.tread_stairs
    if tread is None and scoped:
        tread = standard.tread_material_ref
    riser = stair.riser_material
    if riser is None and scoped:
        riser = standard.riser_material_ref
    deck = standard.landing_deck if standard is not None else None
    # A declared landing deck is a floor-board field; its nosing is a millwork detail.
    landing = (deck.field_material_ref if deck is not None and stair.tag in deck.stair_refs
               else tread)
    return tread, landing, riser


def _in_stair_material(stair: Stair, members: tuple[FramedMember, ...],
                       finish: tuple[str | None, str | None, str | None] = (None, None, None),
                       ) -> tuple[FramedMember, ...]:
    """Stamp the flight's materials onto every member it generated.

    Applied here, once, rather than threaded through twenty ``FramedMember`` constructions
    across ``straight`` / ``u_split`` / ``winder`` / ``bearing``: the material is a property
    of the flight, not of any one stringer, and a member the *bearing* pass posts down under
    a PT flight is PT for the same reason its stringers are. A generator that has already
    named a material for a member keeps it — nothing here overrides a more specific answer.
    Walking surfaces and risers take ``finish`` (tread, landing, riser) where declared.
    """
    tread, landing, riser = finish
    if (stair.material is None and stair.stringer_material is None and tread is None
            and landing is None and riser is None):
        return members

    def material(member: FramedMember) -> str | None:
        if member.category in ("tread", "winder"):
            return tread or stair.material
        if member.category == "landing":
            return landing or stair.material
        if member.category == "stringer":
            return stair.stringer_material or stair.material
        if member.category == "riser":
            return riser or stair.material
        return stair.material

    return tuple(member if member.material is not None
                 else replace(member, material=material(member)) for member in members)
