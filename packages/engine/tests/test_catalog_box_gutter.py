"""The catalog box gutter and rectangular leader (Metal Sales), on a hand-built fixture.

No shipped house uses them, so this is what holds the by-part takeoff, the formed piece and
its end caps, and the flanged branches of the eave detail.
"""

from __future__ import annotations

from types import SimpleNamespace as NS

from typehaus.emit.draw.detail_components.eave_framing import hanger_screw
from typehaus.emit.draw.detail_components.eave_water import eave_piece_labels
from typehaus.model.trim import Downspout, Gutter
from typehaus.quantities import M_PER_IN, ft, inch, pt
from typehaus.resolve.gutter_formed import resolve_formed_gutter
from typehaus.takeoff.cladding_trim import catalog_leader_strap_tags, cladding_trim_takeoff
from typehaus.takeoff.drainage import drainage_takeoff

_GUTTER = Gutter(
    uid="TSTBG00001", tag="TR-BOX", path=(pt(ft(0), ft(0)), pt(ft(0), ft(30))),
    top_elevation=ft(9), depth=inch(5), thickness=inch(5), material="steel", host_ref="RF",
    back_side="right", product="PBR_BOX_GUTTER_5X4")
_LEADER = Downspout(
    uid="TSTBL00001", tag="TR-BOX-LEADER", position=pt(inch(-2.5), ft(29)),
    top_elevation=ft(8, 7), bottom_elevation=ft(1), section=(inch(3.5), inch(4)),
    material="steel", gutter_ref="TR-BOX", product="DOWNSPOUT_4X3_5",
    clamp_refs=("CN-1", "CN-2"))
_ROOF = NS(tag="RF", members=[], footprint=[(0, 0), (6, 0), (6, 9), (0, 9)],
           ridge_direction="y", form="gable", eave_z_m=2.7, ridge_z_m=4.2)


def _model():
    elements = [_GUTTER, _LEADER]
    plan = NS(storeys=[NS(tag="attic")], storey_elements=lambda _: elements,
              all_elements=lambda: elements, standard=lambda _: None,
              library=NS(materials=[], trim_profiles=None))
    return NS(plan=plan, solids=[], roofs=[], walls=[])


def test_it_bills_by_part_and_not_by_the_foot() -> None:
    model = _model()
    trim = {row["part"]: row["count"] for row in cladding_trim_takeoff(model)}
    assert trim["58079XX"] == 1 and trim["58077XX"] == 1  # 30': a 20'-3" and a 10'-2" stick
    assert trim["58081XX"] == trim["58082XX"] == 1
    assert trim["58092XX"] == 11  # straps at 3' o.c., both ends
    assert trim["58094XX"] == 1 and trim["58110XX"] == 2
    assert drainage_takeoff(model) == []
    assert catalog_leader_strap_tags(model.plan) == {"CN-1", "CN-2"}


def test_it_sweeps_the_formed_piece_and_both_caps() -> None:
    model = NS(roofs=[_ROOF], solids=[])
    assert resolve_formed_gutter(model, _GUTTER, "attic")
    assert sorted(s.tag for s in model.solids) == ["TR-BOX-1", "TR-BOX-CAP-L", "TR-BOX-CAP-R"]


def test_the_eave_detail_reads_it_as_flanged() -> None:
    point = lambda *_: (0.0, 0.0)  # noqa: E731
    pieces = NS(gutter_product=_GUTTER.product, pan_end=(), eave=(), strip_in=point,
                gutter_flange=point, gutter_back=point, pan_hem=point, eave_hook=point,
                strip_top_at=point, eave_face=point, wall_head=point)
    text = " | ".join(words for _anchor, words in eave_piece_labels(_model(), pieces))
    assert "flange UNDER the eave leg" in text and "58079XX" in text
    assert "gutter back BEHIND the eave face" in text and "apron" not in text

    # Its hanger screws through the back below the crest, mid-way through what it shares with
    # the girt (not at the K-style's fixed drop).
    crest = _GUTTER.top_elevation.meters / M_PER_IN
    girt = NS(z0_m=(crest - 8) * M_PER_IN, z1_m=(crest - 2) * M_PER_IN)
    model = _model()
    model.roofs = [_ROOF]
    _back, z, _crest, reaches = hanger_screw(model, 0.0, -1.0, "x", 3.0, girt)
    assert reaches and abs(z - (crest - 3.5)) < 1e-6
