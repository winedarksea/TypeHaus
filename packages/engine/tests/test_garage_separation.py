"""R302.5/R302.6 on the starter's attached garage (decision 171): its own ``level`` storey,
the house wall lined by a gypsum skin wall on the garage storey."""

from __future__ import annotations

from typehaus.checks.code.mn_residential.fire_separation import garage_separation
from typehaus.checks.run import build_context
from typehaus.findings import Result
from typehaus.source.loader import load_plan


def test_house_wall_takes_its_garage_face_board_from_the_lining(starter_dir):
    ctx = build_context(load_plan(starter_dir).plan, starter_dir)[0]
    findings = [f for f in garage_separation(ctx) if "W-102" in f.message]
    assert findings and all(f.result is Result.PASS for f in findings)
    assert any("lined by W-1G-W" in f.message for f in findings)

    # The board is cut at D-108's rough opening and rakes to the deck under the ridge.
    boards = [(w, ly) for w in ctx.model.walls if w.tag.startswith("W-1G-W")
              for ly in w.layers if (ly.source_layer_name or ly.name) == "gwb"]
    door = next(o for o in ctx.model.openings if o.tag == "D-108")
    house = ctx.model.wall("W-102")
    y = house.axis[0][1] + door.center_along_m
    sill = house.base_ref_z_m + door.sill_m
    over = [ly.band(w) for w, ly in boards
            if min(p[1] for p in ly.polygon) <= y <= max(p[1] for p in ly.polygon)]
    assert over and all(z1 <= sill or z0 >= sill + door.height_m - 1e-6 for z0, z1 in over)
    assert max(w.top_z0_m for w, _ in boards) - min(w.top_z0_m for w, _ in boards) > 2.0

    # Without the lining, the house wall's board is on its dwelling face only: FAIL.
    ctx.model.walls[:] = [w for w in ctx.model.walls if not w.tag.startswith("W-1G-W")]
    failed = [f for f in garage_separation(ctx)
              if "W-102" in f.message and f.result is Result.FAIL]
    assert failed and "0.00\" of gypsum on its garage face" in failed[0].message


def test_a_room_over_the_garage_wants_type_x_on_the_ceiling_not_the_walls():
    """R302.6 (garage_reads.md §1): 1/2" on the garage side of the walls, 5/8" Type X only
    under a habitable room. No ceiling modeled there is a gap."""
    from types import SimpleNamespace as NS

    from typehaus.quantities import ft, inch

    def box(x0, x1):
        return [(x0, 0.0), (x1, 0.0), (x1, 6.0), (x0, 6.0)]

    rooms = [NS(tag="RM-G", storey="main", occupancy="garage", clear_face=box(0.0, 6.0)),
             NS(tag="RM-LIV", storey="main", occupancy="living", clear_face=box(6.2, 12.0)),
             NS(tag="RM-BONUS", storey="upper", occupancy="bedroom", clear_face=box(0.0, 6.0))]
    storeys = [NS(tag=t, elevation=ft(z), default_ceiling_height=ft(8), building="B")
               for t, z in (("main", 0), ("upper", 9))]
    boards = {"REG": NS(tag="REG", gypsum_type="regular"), "X": NS(tag="X", gypsum_type="type-x")}
    library = NS(materials=tuple(boards.values()), assemblies=(), door_types=())
    plan = NS(storeys=storeys, all_elements=lambda: [], library=library)

    def verdicts(wall_board, *ceiling):
        layer = NS(name="gwb", source_layer_name=None, material_ref=wall_board,
                   thickness_m=inch(0.5).meters,
                   polygon=[(6.0, 0.0), (6.0127, 0.0), (6.0127, 6.0), (6.0, 6.0)])
        wall = NS(tag="W-1", storey="main", axis=((6.1, 0.0), (6.1, 6.0)), thickness_m=0.2,
                  layers=[layer], assembly="A")
        ceilings = [NS(tag="CL-G", room_ref="RM-G", outline=box(0.0, 6.0),
                       layers=[NS(material_ref=ref, thickness=thick)]) for ref, thick in ceiling]
        model = NS(rooms=rooms, walls=[wall], openings=[], ceilings=ceilings,
                   attic_accesses=[], plan=plan)
        return [f.result for f in garage_separation(NS(plan=plan, model=model))
                if f.code_ref == "R302.6"]

    assert verdicts("REG", ("X", inch(0.625))) == [Result.PASS, Result.PASS]
    assert verdicts("X", ("REG", inch(0.625))) == [Result.PASS, Result.FAIL]
    assert verdicts("X") == [Result.PASS, Result.UNKNOWN]
