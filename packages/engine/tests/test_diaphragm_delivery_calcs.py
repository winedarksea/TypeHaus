"""The canopy's delivery to the garage, against ``notes/canopy_garage_diaphragm.md`` §2-§4.

The note is hand-worked in a separate pass with plain arithmetic and no engine import; this
module reproduces its rows on the landed house (``kdat``, on the glulam headers) and pins the two
behaviours a delivery must have when a part is missing: an unresolved reference makes the
record INCOMPLETE by name, and a PINNED post mints no ``column_base`` of its own.
"""

from __future__ import annotations

import pytest

from typehaus.engineering.item import Status

_ITEM = "lateral_system/RF-BW-CANOPY"

#: §2 — the ASD pressure on any band, and the deck-level shears with pinned 6x6 posts.
#: Re-worked 2026-10-31 (the note's §2 amendment): ridge 11.644', q_h 18.149 psf; and
#: 2026-11-18 (§11, the garage's 7/16" ZIP): ridge 1/16" higher, q_h 18.151 psf; and
#: 2026-12-25 (§13): the height from the ground at the canopy, q_h 16.539 psf.
_PRESSURE_PSF = 15.1829
_DELIVERED = {"x": 626.89, "y": 958.34}  # posts on their 7 1/2" jackets (11-23)

#: §3-§4, the kdat column of every table: ``row name -> (demand, capacity)``. The panel and
#: everything under it moved to ``canopy_west_band.md`` (``test_canopy_west_band_calcs``).
_ROWS = {
    "open front, L'": (6.000, 25.0),
    "open front, L'/W'": (0.2250, 1.0),
    "joint boundary nailing, along": (26.951, 347.3),
    "LSTA24 joint straps, across": (159.723, 823.3333333333334),
    "LSTA24 joint straps, rotation couple": (53.042, 823.3333333333334),
    "CN-BW-JOINT-2 RF-BW-CANOPY nailer into deck": (242.763, 1079.3951163681184),
    "CN-BW-JOINT-2 RF-GARAGE nailer into deck": (242.763, 959.4623256605497),
    "LTP4 plate clips, frame into wall": (89.555, 450.0),
    "RF-GARAGE unit-shear increment": (21.160, 308.2),
    "W-G-S delivered shear on the surplus": (36.238, 182.5),
    "W-G-E delivered shear on the surplus": (24.174, 182.5),
    "W-G-W delivered shear on the surplus": (24.125, 182.5),
    "W-G-S overturning, delivered increment": (257.448, 2580.0),  # HTT4 (was STHD14 3,065)
    "diaphragm unit shear at W-BW-SCREEN": (159.723, 347.3),
    # §12 (2026-11-23): the screen at 100% closes by a couple at the end straps; the garage
    # walls take the same couple over their 24.0' spacing.
    "LSTA24 end straps, N-S couple + chord": (598.768, 823.3333333333334),
    # §12d: every delivery into a garage wall summed, worst wind direction (landing ties from
    # deck_tie's exported deliveries: 1,132.0 lb along W-G-W, 580.3 along and 512.5 across W-G-S).
    "W-G-W delivered shear, all deliveries summed": (134.74, 182.5),
    "W-G-E delivered shear, all deliveries summed": (51.78, 182.5),
    "W-G-S delivered shear, all deliveries summed": (69.78, 182.5),
    "W-G-W overturning, all deliveries summed": (967.7, 2580.0),
    "W-G-S overturning, all deliveries summed": (495.8, 2580.0),
    "W-G-W joint couple, N-S case": (26.804, 182.5),
    "W-G-E joint couple, N-S case": (23.827, 182.5),
}


@pytest.fixture(scope="module")
def record(catlin_ctx):
    return catlin_ctx.engineering[_ITEM]


def test_the_pinned_posts_split_their_drag_half_to_each_end(catlin_ctx) -> None:
    """§13: 15.183 psf x 7.5/12 x 6.1771' = 58.62 lb, 29.308 lb to each end."""
    from typehaus.engineering.roof_lateral import roof_winds

    wind = roof_winds(catlin_ctx.engineering.context)["RF-BW-CANOPY"]
    assert wind.pressure_psf == pytest.approx(_PRESSURE_PSF, abs=5e-4)
    posts = {p.tag: p for p in wind.pinned}
    assert set(posts) == {"PT-BW-RE", "PT-BW-RNE"}, "a within_wall post is the wall's face"
    for post in posts.values():
        assert post.drag_lb == pytest.approx(58.62, abs=0.02)
        assert post.head_lb == pytest.approx(post.base_lb) == pytest.approx(29.308, abs=0.01)
    for axis, lb in _DELIVERED.items():
        assert wind.delivered_lb(axis) == pytest.approx(lb, abs=0.1)
    # §3b: the E-W resultant 3.077' off the joint, headers at their own centroid.
    assert wind.resultant_ft("x") == pytest.approx(40.1376, abs=0.002)  # jacketed posts, 11-23


def test_the_record_reproduces_sections_3_and_4(record) -> None:
    assert record.status is Status.OK, record.summary
    assert not record.missing
    states = {s.name: s for s in record.limit_states}
    for name, (demand, capacity) in _ROWS.items():
        assert name in states, f"{name} is not on the record"
        assert states[name].demand == pytest.approx(demand, rel=2e-3, abs=0.01), name
        assert states[name].capacity == pytest.approx(capacity, rel=1e-6), name


def test_the_screen_boundary_governs(record) -> None:
    """§4d: the envelope row over the envelope share, 0.460 against the table's 347.3 plf (was
    0.907 against a 190 round-down, C-3). After G5 the screen chord rows and the pier pull-out
    rows are gone (north_entry_piers.md §10p), so the closest rows are W-G-W with every
    delivery summed (0.738, §13) and the end straps' N-S couple (0.727)."""
    ratios = {s.name: s.demand / s.capacity for s in record.limit_states}
    assert ratios["diaphragm unit shear at W-BW-SCREEN"] == pytest.approx(0.460, abs=0.001)
    assert not any("pull-out" in name for name in ratios)
    assert max(ratios.values()) == ratios["W-G-W delivered shear, all deliveries summed"]


def test_the_old_four_to_one_row_is_gone_with_the_second_line(record) -> None:
    """§3a: with pinned east posts the deck does not span between two N-S lines."""
    assert "diaphragm span-to-depth" not in {s.name for s in record.limit_states}


def test_the_receivers_are_on_the_record_and_graded_by_nobody_else(catlin_ctx) -> None:
    record = catlin_ctx.engineering[_ITEM]
    for tag in ("RF-GARAGE", "W-G-S", "W-G-E", "W-G-W", "CN-G-BWHD-S-DR"):
        assert tag in record.element_tags
    assert "lateral_system/RF-GARAGE" not in catlin_ctx.engineering, (
        "a roof that only RECEIVES is graded on the delivering roof's item")


def test_the_landing_tie_reads_the_envelope_share(catlin_ctx) -> None:
    """§4e: the tie's N-S panel load is the whole 958.34 lb (jacketed posts, §13); N-S at the screen's
    MSTA49Z governs, 0.801 with the band push base share (north_entry_piers.md §10q)."""
    record = catlin_ctx.engineering["deck_tie/FS-BW-FLOOR"]
    loads = {q.name: q.value for q in record.inputs}
    assert loads["y:W-BW-SCREEN panel share of RF-BW-CANOPY"] == pytest.approx(958.34, abs=0.1)
    assert record.status is Status.OK
    worst = max(record.limit_states, key=lambda s: s.demand / s.capacity)
    assert "N-S" in worst.name
    assert worst.demand / worst.capacity == pytest.approx(0.8005, abs=0.002)


class _Swapped:
    """A plan with one element replaced — the ``_PlanWithTheBells`` idiom, by tag."""

    def __init__(self, plan, replacement):
        self._plan = plan
        self._new = replacement

    def all_elements(self):
        return [self._new if getattr(e, "tag", None) == self._new.tag else e
                for e in self._plan.all_elements()]

    def by_tag(self, tag):
        return self._new if tag == self._new.tag else self._plan.by_tag(tag)

    def __getattr__(self, name):
        return getattr(self._plan, name)


def _canopy_with(catlin_ctx, **delivery):
    from dataclasses import replace

    from typehaus.engineering.lateral_system import compute

    roof = catlin_ctx.plan.by_tag("RF-BW-CANOPY")
    spec = roof.diaphragm
    changed = spec.model_copy(update={
        "delivers_to": spec.delivers_to.model_copy(update=delivery)})
    plan = _Swapped(catlin_ctx.plan, roof.model_copy(update={"diaphragm": changed}))
    ctx = replace(catlin_ctx.engineering.context, plan=plan)
    return next(r for r in compute(ctx) if r.item_id == _ITEM)


def test_an_unresolved_joint_part_is_incomplete_by_name(catlin_ctx) -> None:
    record = _canopy_with(catlin_ctx, joint_refs=("CN-BW-JOINT-1", "CN-NOWHERE-9"))
    assert record.status is Status.INCOMPLETE
    assert any("CN-NOWHERE-9" in text for text in record.missing)


def test_joint_attachment_gap_is_explicit_despite_passing_nominal_capacity(catlin_ctx):
    record = _canopy_with(catlin_ctx, joint_attachment_missing="end nailing not detailed")
    assert record.status is Status.INCOMPLETE
    assert any("end nailing not detailed" in missing for missing in record.missing)
    assert all(state.ok for state in record.limit_states)
    # The resolved framing now completes both independently checked attachments.
    detailed_record = _canopy_with(catlin_ctx, joint_attachment_missing=None)
    assert not any("joint attachment" in text for text in detailed_record.missing)
    assert detailed_record.status is Status.OK
    assert not detailed_record.missing


def test_an_axial_strap_rating_cannot_replace_continuous_deck_shear(catlin_ctx):
    delivery = catlin_ctx.plan.by_tag("RF-BW-CANOPY").diaphragm.delivers_to
    recipe = delivery.joint_nailing.model_copy(update={"continuous_deck": False})
    record = _canopy_with(catlin_ctx, joint_nailing=recipe)
    assert record.status is Status.INCOMPLETE
    assert any("no transverse shear capacity" in text for text in record.missing)
    assert "LSTA24 joint straps, along" not in {state.name for state in record.limit_states}


def test_an_unresolved_receiving_roof_is_incomplete_by_name(catlin_ctx) -> None:
    record = _canopy_with(catlin_ctx, roof="RF-NOWHERE")
    assert record.status is Status.INCOMPLETE
    assert any("RF-NOWHERE" in text for text in record.missing)


def test_a_receiving_wall_the_geometry_disagrees_with_is_refused(catlin_ctx) -> None:
    from typehaus import ReceivingLine

    stray = ReceivingLine(wall="W-M-N2", unit_shear_asd_plf=182.5,
                          apparent_stiffness_kips_per_in=11.0, source="a house wall")
    record = _canopy_with(catlin_ctx, lines=(stray,))
    assert record.status is Status.INCOMPLETE
    assert any("W-M-N2" in text and "geometry" in text for text in record.missing)


def test_a_pinned_post_mints_no_column_base(catlin_ctx) -> None:
    """The pier under it is graded as a short pole; the post itself is not a column base."""
    keys = set(catlin_ctx.engineering)
    assert "column_base/PT-BW-RE" not in keys and "column_base/PT-BW-RNE" not in keys
    # Decision 16: the pier is a short pole graded by IBC 1807.3.2.1 in structural.column_base
    # (test_column_base_calcs::test_pinned_piers_left_the_register_for_ibc_1807_3).
    assert not {"column_base/PT-BW-PE", "column_base/PT-BW-PNE"} & keys
    for tag in ("PT-BW-PE", "PT-BW-PNE"):
        assert f"column_head_joint/{tag}" not in keys, "the head is the post's base plate"
        assert f"base_rotation/{tag}" not in keys, "a short pole has no P-delta to magnify"




def test_the_n_s_chord_force_is_over_the_chords_own_spacing(catlin_ctx) -> None:
    """§12-13: T = V L / (8 d) = 958.34 x 23.2604 / (8 x 4.000) = 696.6 lb, not the deck's 6 ft
    depth (C-2); the end-strap couple is V (x_V - x_screen) / L_strap = 516.5 lb."""
    inputs = {q.name: q.value for q in catlin_ctx.engineering[_ITEM].inputs}
    assert inputs["chord_force_y"] == pytest.approx(696.61, abs=0.05)
    assert inputs["joint_couple_ns_lb_ft"] == pytest.approx(12013.2, abs=2.0)


@pytest.mark.parametrize(("axis", "way", "along_way"), [("x", "N-S", "E-W"), ("y", "E-W", "N-S")])
def test_the_summed_wall_rows_follow_the_joints_own_axis(axis, way, along_way, monkeypatch):
    """Two far walls 20' apart and a landing tie entering the boundary wall 5' from the first:
    the near wall takes 15/20 of it, whichever plan axis the joint runs along."""
    from types import SimpleNamespace as NS

    from typehaus.engineering import deck_tie, deck_tie_basis, diaphragm_walls
    from typehaus.engineering.item import Quantity

    def at(station_ft, other_ft=0.0):
        ft = (station_ft, other_ft) if axis == "x" else (other_ft, station_ft)
        return ft, NS(position=NS(xy_m=tuple(v * 0.3048 for v in ft)))

    (entry_x, entry_y), _ = at(5.0, 40.0)
    elements = {"N1": at(0.0)[1], "N2": at(20.0)[1], "A": NS(tag="A", start_node="N1",
                                                             end_node="N1"),
                "B": NS(tag="B", start_node="N2", end_node="N2"), "S": NS(tag="S")}
    monkeypatch.setattr(deck_tie, "_tied_decks", lambda ctx: ["deck"])
    monkeypatch.setattr(deck_tie_basis, "wall_ties",
                        lambda ctx, deck: [NS(wall="S", x_ft=entry_x, y_ft=entry_y)])
    monkeypatch.setattr(deck_tie, "compute", lambda ctx: [
        NS(inputs=(Quantity("delivered_across_S", 400.0, "lb", 1.0),))])
    ctx = NS(plan=NS(by_tag=elements.get), bracing=lambda tag: (tag, 12.0, 2.0),
             model=NS(wall=lambda tag: None))
    rows = NS(inputs=[], states=[], missing=[])
    lines = tuple(NS(wall=w, unit_shear_asd_plf=300.0, source="row") for w in ("A", "B"))
    diaphragm_walls.wall_sum_rows(ctx, rows, lines, [elements["A"], elements["B"]], axis)

    summed = {q.name: q.value for q in rows.inputs}
    assert summed["summed_A_lb"] == pytest.approx(300.0)
    assert summed["summed_B_lb"] == pytest.approx(100.0)
    assert f"{way} wind: landing ties across the {along_way} wall" in rows.states[0].citation
