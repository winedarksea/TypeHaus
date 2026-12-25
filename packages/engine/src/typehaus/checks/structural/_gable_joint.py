"""What joins a gable-end wall to its roof, in words: the gable leg of ``uplift_path``."""

from __future__ import annotations

from typehaus.model.enums import LayerFunction


def gable_joint(model, end) -> tuple[str, str | None, str | None]:
    """(the joint, what connects it, why it cannot be read) for one ``GableEnd``."""
    ties = len(end.stations_m)
    feet = f"{end.length_m * 3.28084:.1f} ft of"
    if end.plate_seats:
        return _to_deck(model, end, ties, feet)
    hardware = (f"{ties} derived LTP4 tying {end.gable_truss}" if end.gable_truss
                else f"{ties} derived gable-end ties") if ties else None
    return f"gable-end wall {end.wall_tag} to {end.roof_tag} over {feet} top plate", hardware, None


def _to_deck(model, end, ties: int, feet: str) -> tuple[str, str | None, str | None]:
    """No rafter is over this wall: studs to its raked plate, and the deck nailed into that."""
    name = f"gable-end wall {end.wall_tag} to the deck of {end.roof_tag} over {feet} raked plate"
    roof = next(r for r in model.roofs if r.tag == end.roof_tag)
    assembly = model.plan.library.resolve_assembly(roof.assembly)
    nails = next((layer.nailing for layer in assembly.layers
                  if layer.function is LayerFunction.SHEATHING and layer.nailing), None)
    if nails is None:
        return name, None, ("the deck is nailed straight into the wall's raked plate, and the "
                            "roof assembly states no nailing for its deck")
    return name, (f"{ties} derived ties, stud to raked plate, and the deck's {nails.part} nails "
                  f'into that plate at {nails.edge_oc_in:g}" o.c.'), None
