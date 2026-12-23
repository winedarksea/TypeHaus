"""One mark, one meaning: across a whole set a mark names one schedule row."""

from collections import defaultdict

import pytest
from _helpers import BUNGALOW

from typehaus.emit.draw.datum import model_at_level
from typehaus.emit.draw.foundation_schedule import build_foundation_schedules
from typehaus.emit.draw.framing_levels import framed_levels
from typehaus.emit.draw.framing_schedule import (
    beam_post_schedule,
    build_storey_framing_schedules,
    header_schedule,
)
from typehaus.emit.draw.mark_key import GROUPS, prefix_of
from typehaus.emit.draw.roof_framing_level import roof_frame, roof_groups
from typehaus.emit.draw.roof_framing_schedule import build_roof_framing_schedule, truss_schedule


def _tables(model):
    for primary, _here in model.plan.levels():
        scoped = model_at_level(model, primary.tag)
        yield from build_storey_framing_schedules(model, framed_levels(scoped, primary.tag))
    for tags in roof_groups(model):
        frame = roof_frame(model, tags)
        yield truss_schedule(model, frame)
        yield build_roof_framing_schedule(model, frame)
        yield beam_post_schedule(model, frame.marks, {b.tag: (b, s) for b, s in frame.beams},
                                 {post.tag: post for post in frame.posts})
        yield header_schedule(model, [(frame.marks, *row) for row in frame.headers], "")


@pytest.fixture(params=["catlin", "starter", "bungalow"])
def house(request):
    if request.param == "catlin":
        return request.getfixturevalue("catlin_model_ro")
    from typehaus.resolve import resolve
    from typehaus.source import load_plan

    path = BUNGALOW if request.param == "bungalow" else request.getfixturevalue("starter_dir")
    return resolve(load_plan(path).plan)[0]


def test_a_mark_names_one_schedule_row(house):
    rows = defaultdict(set)
    height = {}
    for table in build_foundation_schedules(house):   # a pour's size, then its bars
        for row in table.rows:
            if not isinstance(row, str):
                rows[row[0]].add("foundation")
                if table.title == "CAST COLUMN SCHEDULE":
                    height[row[0]] = row[table.columns.index("HEIGHT")]
    for table in _tables(house):
        for row in table.rows:
            if isinstance(row, str) or row[0] == "No mark":   # what the plan leaves unmarked
                continue
            if (mark := row[0]) in height:   # its length is the foundation plan's, and one
                assert row[table.columns.index("LENGTH")] == height[mark], mark
            elif prefix_of(mark) != "GB":
                rows[mark].add((table.title.partition(":")[0], *row[1:3]))
    assert len(rows) >= 10
    assert {mark: found for mark, found in rows.items() if len(found) > 1} == {}


def test_a_prefix_has_one_meaning(house):
    families = [family for _group, group in GROUPS for family in group]
    prefixes = [family.prefix for family in families]
    assert len(set(prefixes)) == len(prefixes)
    for family in families:   # a mark nobody registered would be missing from G-003
        assert {prefix_of(mark) for mark in family.marks(house)} <= set(prefixes)


def test_a_wall_mark_is_built_one_way(house):
    from typehaus.emit.draw.floor_sheet.wall_layers import layer_words, stud_word
    from typehaus.emit.draw.floor_sheet.wall_types import typed_walls

    built = defaultdict(set)
    for tag, (mark, _kind) in typed_walls(house).items():
        wall = house.wall(tag)
        built[mark].add((stud_word(house.plan.library, wall), layer_words(house, wall)))
    assert {mark: ways for mark, ways in built.items() if len(ways) > 1} == {}
