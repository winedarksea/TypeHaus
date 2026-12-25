"""Independent arithmetic from catlin's canopy_garage_diaphragm.md §5a (the column) and
canopy_west_band.md §5 (its head and base, both directions)."""

import pytest


def test_wet_southern_pine_column_stability() -> None:
    from typehaus.engineering.nds import EMIN_WET_PSI, column_stability
    from typehaus.engineering.wood_roof_post import SIDE_IN

    fce, cp = column_stability(74.125, SIDE_IN, 525.0 * 1.15, EMIN_WET_PSI)
    assert fce == pytest.approx(1990, rel=0.001)
    assert cp == pytest.approx(0.927, abs=0.001)
    assert 525.0 * 1.15 * cp * 5.5 ** 2 == pytest.approx(16937, rel=0.002)


def test_east_wood_post_carries_roof_and_owns_its_connections(catlin_ctx) -> None:
    from typehaus.engineering.item import Status

    record = catlin_ctx.engineering["wood_roof_post/PT-BW-RE"]
    assert record.status is Status.OK
    inputs = {value.name: value.value for value in record.inputs}
    assert inputs["roof_tributary_ft2"] == pytest.approx(40.0)
    assert inputs["post_length_in"] == pytest.approx(74.125)
    assert inputs["axial_lb"] == pytest.approx(3397, rel=0.001)
    # 40 ft2 x (15.183 - 6.0), canopy_west_band.md §11.
    assert inputs["uplift_lb"] == pytest.approx(367.31, abs=0.1)
    states = {state.name: state for state in record.limit_states}
    assert states["NDS wet-service axial"].ratio == pytest.approx(0.201, abs=0.001)
    assert states["NDS combined axial and bending"].ratio == pytest.approx(0.228, abs=0.001)
    # canopy_west_band.md §11: 367.31 / 1,365 + 29.31 / 1,232 (the 7 1/2" jacket, 11-23).
    assert states["ACE6Z head uplift"].capacity == pytest.approx(1950 * 0.70)  # wet (M2)
    assert states["ACE6Z head, uplift + lateral along the beam"].ratio == pytest.approx(
        0.293, abs=0.001)
    # A cast-in base carries its own anchorage: no ACI Ch. 17 row stands in for it.
    assert not any("anchor tension" in name for name in states)


def test_the_open_front_now_computes_its_chord_force(catlin_ctx) -> None:
    """canopy_west_band.md §6: the pinned canopy's chord force is M / W', graded."""
    record = catlin_ctx.engineering["lateral_system/RF-BW-CANOPY"]
    values = {value.name: value.value for value in record.inputs}
    assert values["chord_force_open_front_lb"] == pytest.approx(82.302, abs=0.1)
    assert not any("computes no chord force" in note for note in record.notes)


def _porch(wind: bool = True, north: tuple = ("PT-NW", "PT-NE"), **posts):
    """A porch roof on two beams and four posts beside the box house; ``posts`` maps a corner to
    the fields of a wood post there, the rest stay cast; ``north`` is what BM-N bears on."""
    from dataclasses import replace

    from _box_plan import box_roof
    from _cast_deck_plan import cast_deck, context

    from typehaus.model import Assembly, Beam, Layer, LayerFunction, Material, Post, ft, inch

    frame = []
    for el in cast_deck(with_guard=False)[:-1]:
        if isinstance(el, Beam):
            el = el.model_copy(update={"top_elevation": ft(9), **(
                {"bearing_refs": north} if el.tag == "BM-N" else {})})
        elif isinstance(el, Post) and (fields := posts.get(el.tag[-2:])) is not None:
            el = el.model_copy(update={"size": "6x6", "assembly": None,
                                       "vertical_reinforcement": None, **fields})
        frame.append(el)
    ctx = context(*frame, box_roof(bearing_refs=("BM-S", "BM-N")))
    stock = {"PINE": "Southern Pine No. 2", "SPF": "Spruce-Pine-Fir No. 2", "BARE": None,
             "FIR": "Douglas Fir-Larch No. 2"}
    library = ctx.plan.library
    library = library.model_copy(update={
        "materials": (*library.materials, *(
            Material(tag=f"my-{t.lower()}", name=t, r_per_inch=1.0, density=600.0, stress_grade=g)
            for t, g in stock.items())),
        "assemblies": (*library.assemblies, *(
            Assembly(tag=t, layers=(Layer(name="post", material_ref=f"my-{t.lower()}",
                                          thickness=inch(5.5), function=LayerFunction.STRUCTURE),))
            for t in stock))})
    plan = ctx.plan.model_copy(update={"library": library})
    if not wind:
        site = plan.project.site.model_copy(update={"design_wind_speed_mph": None})
        plan = plan.model_copy(update={
            "project": plan.project.model_copy(update={"site": site})})
    return replace(ctx, plan=plan)


def test_a_roof_post_of_any_wood_gets_a_record_and_an_unread_grade_says_so(monkeypatch) -> None:
    from typehaus.engineering import post_readings, ridge_post
    from typehaus.engineering.wood_roof_post import compute

    ctx = _porch(SW={"assembly": "PINE"}, SE={"assembly": "SPF"}, NW={})
    gaps = {r.key: " ".join(r.missing) for r in compute(ctx)}
    assert set(gaps) == {"PT-SW", "PT-SE", "PT-NW"}      # the cast PT-NE is deck_post's
    assert "species and grade" not in gaps["PT-SW"]      # read by its grade, whatever its tag
    assert "it is Spruce-Pine-Fir No. 2; known: Southern Pine No. 2" in gaps["PT-SE"]
    assert "it is no material, which states no stress_grade" in gaps["PT-NW"]
    bare = _porch(SW={"assembly": "BARE"}, SE={"assembly": "SPF", "within_wall": "W-2"})
    assert [r.key for r in compute(bare)] == ["PT-SW"]   # PT-SE is its wall's framing
    # A dry post under a ridge beam and another roof beam is ridge_post's, and the other beam's
    # load is a gap there, whichever of the two is read first.
    shared = _porch(north=("PT-SW", "PT-NE"), SW={"assembly": "FIR"})
    for ridge, other in (("BM-S", "BM-N"), ("BM-N", "BM-S")):
        for reader in (post_readings, ridge_post):
            monkeypatch.setattr(reader, "ridge_beams", lambda ctx, ridge=ridge: [
                (ctx.model.roofs[0], ctx.plan.by_tag(ridge))])
        assert not compute(shared)
        record = next(r for r in ridge_post.compute(shared) if r.key == "PT-SW")
        assert any(f"the load {other} brings" in gap for gap in record.missing), record.missing


def test_a_roof_post_on_a_site_with_no_wind_basis_is_still_listed() -> None:
    from typehaus.engineering.wood_roof_post import compute

    (record,) = compute(_porch(wind=False, SW={"assembly": "PINE"}))
    assert record.status.value == "incomplete"
    assert any("the wind on RF" in gap for gap in record.missing)
