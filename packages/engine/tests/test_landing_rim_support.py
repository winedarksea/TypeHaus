"""ST-B2M's landing framing on the well posts, against notes/stair_landing_post_hangers.md."""

from __future__ import annotations

import re

from _helpers import check_context
from _stair_house import stair_plan
from shapely.geometry import Polygon

from typehaus.checks.structural.hanger_seat_fit import hanger_seat_fit
from typehaus.checks.structural.landing_rim_support import landing_rim_support
from typehaus.findings import Result
from typehaus.hardware.connector_fastening import connector_fastening
from typehaus.model.framing_standards import StairFramingStandard
from typehaus.resolve.framing.footprint import member_footprint


def test_hung_ends_match_the_hand_note(catlin_ctx):
    """§4: 288 lb on the LVL, 290 lb on the 2x8 edge joist, 181 lb (lever-ruled joists) and 26 lb on
    the rims."""
    findings = landing_rim_support(catlin_ctx)
    assert all(f.result is Result.PASS for f in findings), [
        f.message for f in findings if f.result is not Result.PASS]
    demands = {}
    for f in findings:
        hit = re.search(r"ST-B2M:(\S+) on P-\S+ \([^)]+\): (\d+) lb", f.message)
        if hit:
            demands.setdefault(re.sub(r"-(lower|upper)", "", hit[1]), set()).add(int(hit[2]))
    assert demands == {"landing-joist-000": {288, 290}, "landing-rim-0-seg0": {26},
                       "landing-rim-1-seg0": {26}, "landing-rim-0-seg1": {181},
                       "landing-rim-1-seg1": {181}}


def test_a_landing_no_hanger_fits_fails_once_a_member():
    stock = StairFramingStandard(uid="SFSTD00001", tag="SF", landing_member="2x4")
    ctx = check_context(stair_plan(stock))
    findings = landing_rim_support(ctx)
    bare = [f for f in findings if "no hanger in the catalog fits a 2x4" in f.message]
    assert bare and all(f.result is Result.FAIL and "2x6" in f.fix_hint
                        and "hardware_roles" in f.fix_hint for f in bare)
    members = [f.message.split(" hangs on ")[0] for f in bare]
    assert len(set(members)) == len(members)
    assert not [f for f in findings if f.result is Result.UNKNOWN]
    assert any(f.result is Result.UNKNOWN and "no hanger fits" in f.message
               for f in hanger_seat_fit(ctx))


def test_post_hangers_are_screwed_not_nailed():
    """§3: opposite faces of a 4x4 at one seat; 3 1/2" nails would meet, SD screws do not."""
    for part in ("LUC26Z", "LUC210Z"):
        models = {model for _n, model, _into in connector_fastening(part).fasteners}
        assert models == {"SD10112", "SD9112"}, part


def test_nothing_of_the_stair_stands_in_the_posts(catlin_model_ro):
    """§2 and §7: rims, joists, the landing riser and both decks stop at the post faces."""
    posts = [s for s in catlin_model_ro.solids if s.tag.startswith("P-M-STRWELL-")]
    [stair] = [s for s in catlin_model_ro.stairs if s.tag == "ST-B2M"]
    assert len(posts) == 2
    for member in stair.members:
        if member.category not in ("landing", "landing_framing", "riser"):
            continue
        ring, z0, z1 = member_footprint(member)
        for post in posts:
            if z1 <= post.z0_m or z0 >= post.z1_m:
                continue
            lap = Polygon(ring).intersection(Polygon(post.outline)).area
            assert lap < 1e-6, (member.child_key, post.tag, lap)
