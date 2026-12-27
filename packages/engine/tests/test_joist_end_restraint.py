"""A joist end is held by its own hanger, a full-depth crossing member or a doubled joist."""

from types import SimpleNamespace as NS

from typehaus.joints.joist_ends import loose_joist_ends
from typehaus.resolve.joist_end_blocks import END_BLOCK_PREFIX, end_key, loose_ends


def _member(category, p0, p1, key="m", z=(0.0, 0.24)):
    return NS(category=category, p0=(*p0, 0.0), p1=(*p1, 0.0), child_key=key, parent_uid="F",
              profile="2x10", z0_m=z[0], z1_m=z[1], z0_end_m=None, z1_end_m=None)


def _loose(members, hung=()):
    floor = NS(tag="FS-1", storey="main", members=members)
    model = NS(floors=[floor], walls=[])
    return [(j.child_key, p) for j, p in
            loose_ends(model, floor, {end_key(f"F:{k}", p) for k, p in hung})]


def test_what_holds_a_joist_end():
    a, b = _member("joist", (0, 0), (2, 0), "a"), _member("joist", (0, 0.4), (2, 0.4), "b")
    rim = _member("rim", (0, -0.5), (0, 0.9))
    assert len(_loose([a, b])) == 4
    assert _loose([a, b, rim]) == [("a", (2, 0)), ("b", (2, 0.4))]
    # A hanger holds the joist it carries and no neighbour in its line.
    assert _loose([a, b, rim], hung=[("a", (2, 0))]) == [("b", (2, 0.4))]
    # A shallow strip under the subfloor keeps no joist from rolling.
    assert len(_loose([a, b, _member("rim", (0, -0.5), (0, 0.9), z=(0.2, 0.24))])) == 4
    # A tight ply is one piece with the joist beside it.
    ply = _member("sister_joist", (0, 0.038), (2, 0.038), "ply")
    assert _loose([a, ply, rim], hung=[("ply", (2, 0.038))]) == []


def test_shared_bearing_lines_with_no_wall_above_are_blocked(catlin_model_ro):
    loose = loose_joist_ends(catlin_model_ro, catlin_model_ro.floors)
    assert not any(loose.values()), loose
    assert any(m.child_key.startswith(END_BLOCK_PREFIX)
               for f in catlin_model_ro.floors for m in f.members)
