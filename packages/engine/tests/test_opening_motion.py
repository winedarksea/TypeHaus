"""Door and window motion, posed from the exported fields alone (``resolve/opening_motion``)."""

from __future__ import annotations

import math

import pytest

from typehaus.resolve.geometry import opening_center, wall_frame
from typehaus.resolve.mep_door_swing import door_leaves
from typehaus.resolve.opening_motion import opening_motion

WORDS = {"north": (0, 1, 0), "south": (0, -1, 0), "east": (1, 0, 0), "west": (-1, 0, 0)}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=False))


def _sub(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def _value(motion, leaf, mode, fraction):
    """The joint's value with its driver ``fraction`` of the way to the far limit."""
    joint = next(m for m in leaf.modes if m.name == mode)
    if joint.follows:
        driver = next(other for other in motion.leaves if other.name == joint.follows)
        value = joint.ratio * _value(motion, driver, mode, fraction)[1]
    else:
        value = fraction * max(joint.range, key=abs)
    assert joint.range[0] - 1e-9 <= value <= joint.range[1] + 1e-9
    return joint, value


def _pose(motion, leaf, mode, fraction, point):
    """Where a closed-pose ``point`` of ``leaf`` goes: its own joint, then its parents'."""
    joint, value = _value(motion, leaf, mode, fraction)
    if joint.kind == "slide":
        moved = [p + a * value for p, a in zip(point, joint.axis, strict=True)]
    else:
        k, r = joint.axis, _sub(point, joint.pivot)
        c, s = math.cos(math.radians(value)), math.sin(math.radians(value))
        cross = (k[1] * r[2] - k[2] * r[1], k[2] * r[0] - k[0] * r[2], k[0] * r[1] - k[1] * r[0])
        moved = [joint.pivot[i] + r[i] * c + cross[i] * s + k[i] * _dot(k, r) * (1 - c)
                 for i in range(3)]
    if leaf.parent is None:
        return moved
    parent = next(other for other in motion.leaves if other.name == leaf.parent)
    return _pose(motion, parent, mode, fraction, moved)


def _corners(box):
    c, s = math.cos(math.radians(box.yaw_degrees)), math.sin(math.radians(box.yaw_degrees))
    hx, hy, hz = box.half
    return [(box.center[0] + c * i * hx - s * j * hy, box.center[1] + s * i * hx + c * j * hy,
             box.center[2] + k * hz) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]


def _moving(model, mode):
    for opening in model.openings:
        motion = opening_motion(model, opening)
        if any(m.name == mode for leaf in motion.leaves for m in leaf.modes):
            wall = model.wall(opening.host_wall)
            tangent = (*wall_frame(wall)[1], 0.0)
            yield opening, wall, motion, tangent


def test_hinged_and_folding_leaves_open_to_the_stated_side(catlin_model_ro):
    model, bolted = catlin_model_ro, 0
    for mode in ("swing", "fold"):
        for opening, wall, motion, tangent in _moving(model, mode):
            side = WORDS[opening.hand.swing]
            for leaf in motion.leaves:
                moved = _pose(motion, leaf, mode, 1.0, leaf.box.center)
                assert _dot(_sub(moved, leaf.box.center), side) > 0, opening.tag
                if leaf.parent:
                    continue
                hinge = leaf.modes[0].pivot
                run = _dot(_sub(leaf.box.center, hinge), tangent)
                inward = [t * math.copysign(1, run) for t in tangent]
                # Up to square, nothing swings back past the hinge end, into the jamb.
                square = min(1.0, 90.0 / leaf.modes[0].range[1])
                assert min(_dot(_sub(_pose(motion, leaf, mode, square, p), hinge), inward)
                           for p in _corners(leaf.box)) > -1e-6, opening.tag
                if mode == "swing":  # and it ends where the plan's sector does
                    ring = min(door_leaves(opening, wall, model.plan.library.door_types),
                               key=lambda r: math.dist(r[0], hinge[:2]))
                    line = [hinge[i] + tangent[i] * run for i in range(3)]
                    swung = _sub(_pose(motion, leaf, mode, 1.0, line), hinge)
                    drawn = _sub(ring[-1], ring[0])
                    assert _dot(drawn, swung) > 0.999 * math.hypot(*drawn) * math.hypot(*swung)
            word, flags = opening.hand.passive_leaf, [leaf.passive for leaf in motion.leaves]
            assert sum(flags) == (1 if word else 0), opening.tag
            if word:
                bolted += 1
                held, free = sorted(motion.leaves, key=lambda leaf: not leaf.passive)
                assert _dot(_sub(held.modes[0].pivot, free.modes[0].pivot), WORDS[word]) > 0
    assert bolted


def test_a_bifold_folds_a_quarter_wide_with_its_free_end_on_the_track(catlin_model_ro):
    opening, _wall, motion, tangent = next(_moving(catlin_model_ro, "fold"))
    for inner in (leaf for leaf in motion.leaves if leaf.parent):
        outer = next(leaf for leaf in motion.leaves if leaf.name == inner.parent)
        jamb, fold = outer.modes[0], inner.modes[0]
        reach = 2 * _dot(_sub(fold.pivot, jamb.pivot), tangent)
        end = [jamb.pivot[i] + tangent[i] * reach for i in range(3)]
        for fraction in (0.3, 0.6, 1.0):
            moved = _sub(_pose(motion, inner, "fold", fraction, end), jamb.pivot)
            assert moved[0] * tangent[1] - moved[1] * tangent[0] == pytest.approx(0)
            assert abs(_dot(moved, tangent)) < abs(reach)
        # Folded face to face: side by side along the wall, not through each other.
        spans = [sorted(_dot(_pose(motion, leaf, "fold", 1.0, p), tangent)
                        for p in _corners(leaf.box)) for leaf in (outer, inner)]
        assert min(s[-1] for s in spans) <= max(s[0] for s in spans) + 1e-6
        hinge_end = _dot(jamb.pivot, tangent)  # and neither leaf is inside the jamb
        assert all((v - hinge_end) * reach > -1e-6 for s in spans for v in s), opening.tag
        assert abs(reach) == pytest.approx(opening.width_m / 2, rel=0.1)
        assert abs(_dot(moved, tangent)) < 0.1 * abs(reach)


def test_sliding_leaves_travel_and_stay_where_they_belong(catlin_model_ro):
    seen = set()
    for opening, wall, motion, tangent in _moving(catlin_model_ro, "slide"):
        def along(points, axis=tangent):
            values = [_dot(p, axis) for p in points]
            return min(values), max(values)

        closed = along([p for leaf in motion.leaves for p in _corners(leaf.box)])
        for leaf in motion.leaves:
            moved = [_pose(motion, leaf, "slide", 1.0, p) for p in _corners(leaf.box)]
            low, high = along(moved)
            if motion.pocket_cavity:  # clears the jamb face, into the slot and no further
                seen.add("pocket")
                slot = along(_corners(motion.pocket_cavity))
                face = opening.width_m / 2 - opening.cased_product.jamb_allowance_m
                middle = _dot(opening_center(wall, opening), tangent[:2])
                sign = math.copysign(1, along(_corners(motion.pocket_cavity))[0] - middle)
                near, far = sorted(sign * (v - middle) for v in slot)
                leaf_low, leaf_high = sorted(sign * (v - middle) for v in (low, high))
                assert face - 1e-6 <= leaf_low and near <= face + 1e-6, opening.tag
                assert leaf_high <= far + 1e-6, opening.tag
            else:  # one panel runs behind the other, inside the pair's closed width
                seen.add("bypass")
                other = next(o for o in motion.leaves if o is not leaf)
                assert (low + high) / 2 == pytest.approx(sum(along(_corners(other.box))) / 2)
                assert closed[0] - 1e-6 <= low and high <= closed[1] + 1e-6, opening.tag
    assert seen == {"pocket", "bypass"}


def test_a_tilt_turn_sash_turns_and_tilts_into_the_room(catlin_model_ro):
    from shapely.geometry import Point, Polygon

    model = catlin_model_ro
    for opening, wall, motion, tangent in _moving(model, "tilt"):
        (sash,) = motion.leaves
        turn = sash.modes[0]
        centre = sash.box.center
        swung = _sub(_pose(motion, sash, "turn", 1.0, centre), centre)
        normal = (*wall_frame(wall)[2], 0.0)
        inward = [n * math.copysign(1, _dot(swung, normal)) for n in normal]
        room = [centre[i] + inward[i] * 0.6 for i in (0, 1)]
        assert any(Polygon(r.clear_face).contains(Point(room))
                   for r in model.rooms if r.storey == wall.storey), opening.tag
        assert _dot(_sub(turn.pivot, centre), WORDS[opening.hand.hinge]) > 0, opening.tag
        run = _dot(_sub(turn.pivot, centre), tangent)
        assert min(_dot(_sub(_pose(motion, sash, "turn", 1.0, p), turn.pivot), tangent) * -run
                   for p in _corners(sash.box)) > -1e-6, opening.tag
        top = (centre[0], centre[1], centre[2] + sash.box.half[2])
        tipped = _sub(_pose(motion, sash, "tilt", 1.0, top), top)
        assert _dot(tipped, inward) > 0.9 * 2 * sash.box.half[2] * math.sin(math.radians(
            max(sash.modes[1].range))), opening.tag
        bottom = min(p[2] for p in _corners(sash.box))
        assert all(_pose(motion, sash, "tilt", 1.0, p)[2] >= bottom - 1e-6
                   for p in _corners(sash.box)), opening.tag
