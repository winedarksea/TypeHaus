"""Equivalence gate for the in-memory op applicator (→ responsiveness plan, Phase 2b risk).

The fast edit path applies ops to the pydantic ``PlanModel`` in memory; the background path
writes the ops to source with libcst and reloads. These two must produce the *same* plan or
the in-memory model silently diverges from the ground truth on disk. This test asserts exactly
that over a corpus of ops (the plan's mandated apply-in-memory-vs-apply-to-source check).
"""

from __future__ import annotations

from pathlib import Path


from typehaus.source import load_plan
from typehaus.source.coordinator import ProjectCoordinator
from typehaus.source.inmemory import apply_ops_to_plan, can_apply_in_memory
from typehaus.model.ids import new_uid
from typehaus.source.macros import draw_wall, move_nodes, place_stair
from typehaus.source.ops import PatchOp


def _elements_by_tag(plan) -> dict[str, dict]:
    """{tag: element dump} across all storeys — order-independent structural comparison."""
    out: dict[str, dict] = {}
    for el in plan.all_elements():
        out[el.tag] = el.model_dump(mode="python")
    return out


def _assert_equivalent(starter_copy: Path, ops: list[PatchOp]) -> None:
    base = load_plan(starter_copy)
    assert base.plan is not None

    # Path B (in memory) first — before source changes underneath us.
    assert can_apply_in_memory(base.plan, ops)
    mem_plan, _minted = apply_ops_to_plan(base.plan, ops)

    # Path A (source writeback + reload).
    ProjectCoordinator(starter_copy).apply_patch(ops, None)
    reloaded = load_plan(starter_copy)
    assert reloaded.plan is not None, [f.message for f in reloaded.findings]

    assert _elements_by_tag(mem_plan) == _elements_by_tag(reloaded.plan)


def test_move_node_update_equivalent(starter_copy: Path):
    base = load_plan(starter_copy).plan
    ops = move_nodes(base, "main", ["N-2"], "1'-0\"", 0.0).ops
    assert ops and ops[0].op == "update"
    _assert_equivalent(starter_copy, ops)


def test_update_field_equivalent(starter_copy: Path):
    # Change a window's authored width via a hand update op.
    ops = [PatchOp("update", "Window", "WIN-101", {"sill_height": "3'-0\""})]
    _assert_equivalent(starter_copy, ops)


def test_delete_equivalent(starter_copy: Path):
    ops = [PatchOp("delete", "Window", "WIN-101", {})]
    _assert_equivalent(starter_copy, ops)


def test_multi_node_move_equivalent(starter_copy: Path):
    base = load_plan(starter_copy).plan
    ops = move_nodes(base, "main", ["N-2", "N-3"], 0.0, "-0'-6\"").ops
    _assert_equivalent(starter_copy, ops)


def test_draw_wall_add_equivalent(starter_copy: Path):
    # draw_wall adds a Node + Wall. Pin uids into the add ops so both paths (writeback mints,
    # in-memory mints) agree on identity — the same pinning the fast path uses in production.
    base = load_plan(starter_copy).plan
    ops = draw_wall(base, "main", ("20'-0\"", 0.0), ("24'-0\"", 0.0),
                    assembly="EXT").ops
    for op in ops:
        if op.op == "add" and "uid" not in op.fields:
            op.fields["uid"] = new_uid()
    _assert_equivalent(starter_copy, ops)


def test_place_placeable_add_equivalent(starter_copy: Path):
    from typehaus.source.macros import place_placeable

    base = load_plan(starter_copy).plan
    ops = place_placeable(base, "main", type_ref="FURN-SOFA-84", position=(3.0, 2.0),
                          rotation=90).ops
    for op in ops:
        op.fields["uid"] = new_uid()
    _assert_equivalent(starter_copy, ops)


_IMPORTS = "from plan.storeys import basement, garage, garage_foundation, main, upper"


def _wire_empty_attic(starter_copy: Path) -> None:
    """A third storey whose module holds only empty lists (what Add floor writes)."""
    (starter_copy / "plan/storeys/attic.py").write_text(
        "# haus: editable\nfrom typehaus import Node, Wall\n\nNODES = []\nWALLS = []\n")
    manifest = starter_copy / "plan/manifest.py"
    src = manifest.read_text()
    upper = ('    Storey(uid="STUPPRAAAA", tag="upper", elevation=inch(109.75),\n'
             '           default_ceiling_height=inch(97.875)),\n')
    assert _IMPORTS in src and upper in src
    src = src.replace(_IMPORTS, _IMPORTS.replace("import ", "import attic, "))
    src = src.replace(upper, upper + '    Storey(uid="STATTCAAAA", tag="attic", '
                      'elevation=ft(18), default_ceiling_height=ft(8)),\n')
    src = src.rstrip().removesuffix(")") + '    .with_elements("attic", [*attic.NODES, *attic.WALLS])\n)\n'
    manifest.write_text(src)


def test_add_to_empty_storey_lands_on_that_storey(starter_copy: Path):
    _wire_empty_attic(starter_copy)
    base = load_plan(starter_copy).plan
    ops = draw_wall(base, "attic", (0.0, 0.0), (3.0, 0.0), assembly="EXT").ops
    assert {op.storey for op in ops} == {"attic"}
    mem_plan, _ = apply_ops_to_plan(base, ops)
    assert {e.tag for e in mem_plan.storey_elements("attic")} == {op.tag for op in ops}


def test_draw_wall_routes_into_empty_nodes_list(starter_copy: Path):
    _wire_empty_attic(starter_copy)
    base = load_plan(starter_copy).plan
    ops = draw_wall(base, "attic", (0.0, 0.0), (3.0, 0.0), assembly="EXT").ops
    assert all(op.hint_file == "plan/storeys/attic.py" for op in ops)
    # Tags are minted plan-wide: main already holds N-1.. and W-1..
    main_tags = {e.tag for e in base.all_elements()}
    assert not main_tags & {op.tag for op in ops}
    for op in ops:
        op.fields["uid"] = new_uid()
    _assert_equivalent(starter_copy, ops)
    reloaded = load_plan(starter_copy).plan
    assert {e.tag for e in reloaded.storey_elements("attic")} == {op.tag for op in ops}


def test_place_stair_files_both_adds_on_the_storey_above(starter_copy: Path):
    """A stair tapped on `main` belongs to `upper`, opening and all.

    ``macros_api._stamp_storey`` fills a blank ``storey`` with the request's own, so a stair
    left unstamped lands on the wrong floor in memory and only rights itself on the reload.
    """
    base = load_plan(starter_copy).plan
    ops = place_stair(base, "main", seed=(1.0, 1.0)).ops
    adds = [op for op in ops if op.op == "add"]
    assert len(adds) == 2
    assert {op.storey for op in adds} == {"upper"}
    mem_plan, _ = apply_ops_to_plan(base, ops)
    assert {op.tag for op in adds} <= {e.tag for e in mem_plan.storey_elements("upper")}

    # The garage stands between them in elevation, but on the main level.
    below = place_stair(base, "basement", seed=(1.0, 1.0)).ops
    assert {op.storey for op in below if op.op == "add"} == {"main"}
