"""``integrity.dormer`` — a Dormer's refs resolve and its roof really cuts its host.

Its host and own roof are Roofs, its front and cheek walls are Walls, the dormer roof bears
on the cheeks, and resolution found where it meets the host (``resolve/roof_intersection.py``:
valleys, and a hole in the host deck), its ridge standing below the host's so it dies into
the host plane short of the host ridge. A ``cut_in`` dormer needs a rafter host (a truss is
never cut); an ``overframed`` one has its walls seated on the host deck's top: the front
wall's base at the deck under its structure's high edge, a cheek's no higher than the deck
at its low end, and a cheek ending where its plates meet the deck. N/A only when no Dormer
is authored.
"""

from __future__ import annotations

from typehaus.checks.registry import CheckContext, Tier, check
from typehaus.findings import failed, not_applicable, passed
from typehaus.model.elements import Wall
from typehaus.model.enums import RoofForm
from typehaus.model.spatial import Roof
from typehaus.resolve.roof_intersection import dormers

_CID = "integrity.dormer"


@check(Tier.INTEGRITY, _CID)
def dormer(ctx: CheckContext) -> list:
    authored = dormers(ctx.plan)
    if not authored:
        return [not_applicable(_CID, "no Dormer is authored")]
    roofs = {r.tag: r for r in ctx.model.roofs}
    out = []
    for item in authored:
        own = ctx.plan.by_tag(item.roof)
        if isinstance(own, Roof) and own.form is not RoofForm.GABLE:
            continue  # resolution refused it: ``roof_intersection.dormer_form_errors``
        miss = []
        for ref in (item.host_roof, item.roof):
            if not isinstance(ctx.plan.by_tag(ref), Roof):
                miss.append(f"{ref} is not a Roof")
        for ref in (*item.front_wall, *item.cheek_walls):
            if not isinstance(ctx.plan.by_tag(ref), Wall):
                miss.append(f"{ref} is not a Wall")
        if isinstance(own, Roof) and set(own.bearing_refs) != set(item.cheek_walls):
            miss.append(f"{item.roof} bears on {', '.join(own.bearing_refs)}, not its cheeks")
        host, resolved = roofs.get(item.host_roof), roofs.get(item.roof)
        if not miss and (resolved is None or resolved.host_roof != item.host_roof
                         or host is None or not any(p.holes for p in host.planes)):
            miss.append(f"{item.roof} does not resolve into {item.host_roof}'s plane")
        if not miss and resolved.ridge_z_m >= host.ridge_z_m - _TOL_M:
            inch = 1 / 0.0254
            miss.append(f"{item.roof}'s ridge {resolved.ridge_z_m * inch:.2f}\" is not below "
                        f"{item.host_roof}'s {host.ridge_z_m * inch:.2f}\": it runs over the "
                        "host ridge; lower its plates or pitch, or move it down the slope")
        if not miss:
            miss += _framing(ctx, item, host)
        if miss:
            out.append(failed(_CID, f"{item.tag}: " + "; ".join(miss), (item.tag,)))
        else:
            valleys = sum(1 for j in host.junctions
                          if j.kind == "valley" and j.dormer == item.tag)
            out.append(passed(_CID, f"{item.tag}: {item.roof} cuts {item.host_roof} "
                              f"({valleys} valleys, front {', '.join(item.front_wall)}; "
                              f"{item.framing.replace('_', '-')})",
                              (item.tag,)))
    return out


_TOL_M, _SEAT_IN = 0.0032, 0.0254  # 1/8" on a seat; 1" of plate stack past the deck
_PLATES_M = 3 * 0.0381  # sole + double top plate where a cheek dies into the deck


def _framing(ctx: CheckContext, item, host) -> list[str]:
    from typehaus.resolve.framing.dormer_overframe import deck_top_at
    from typehaus.resolve.roof_geometry import roof_structure_framing

    spec = roof_structure_framing(ctx.model, host)
    if item.framing != "overframed":
        if spec is not None and spec.roof_frame == "truss":
            return [f"{item.host_roof} is trussed and a truss is never cut: author "
                    "framing='overframed'"]
        return []
    record = next((r for r in getattr(ctx.model, "overframed_dormers", ())
                   if r.dormer == item.tag), None)
    if record is None:
        return [f"{item.tag} found no opening in {item.host_roof} to overframe"]
    miss = []
    for tag in (*item.front_wall, *item.cheek_walls):
        wall = ctx.model.wall(tag)
        pts = [p for layer in wall.layers if layer.function == "structure"
               for p in layer.polygon] if wall is not None else []
        if not pts:
            miss.append(f"{tag} has no structure layer to seat on the deck")
            continue
        deck = [deck_top_at(record.deck_top, *p) for p in pts]
        inch = 1 / 0.0254
        if tag in item.front_wall and abs(wall.z0_m - max(deck)) > _TOL_M:
            miss.append(f"{tag}'s base is {wall.z0_m * inch:.2f}\", not the deck top under "
                        f"its high edge, {max(deck) * inch:.2f}\"")
        elif tag in item.cheek_walls:
            if wall.z0_m > min(deck) + _TOL_M:
                miss.append(f"{tag}'s base {wall.z0_m * inch:.2f}\" stands above the deck "
                            f"at its low end, {min(deck) * inch:.2f}\"")
            if max(deck) + _PLATES_M > wall.z1_m + _SEAT_IN:
                miss.append(f"{tag} runs past where its plates meet the deck (deck "
                            f"{max(deck) * inch:.2f}\" under a {wall.z1_m * inch:.2f}\" "
                            "plate top): shorten its run up the slope")
    return miss
