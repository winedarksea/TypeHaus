"""True-solid oracles on manifold3d: watertight solids, honest billed volumes, a clash ratchet.

Independent of the 2.5D checks, which stay the product: nothing in ``haus check`` imports
manifold3d (no Pyodide build). Three readings of the same derived geometry:

1. **Watertight.** Every IR solid and every drawn placeable primitive is a valid, non-empty
   manifold of positive volume, so an inverted or open mesh fails here, not in a slicer.
2. **Billed volume.** ``takeoff/framing.billed_volume_m3`` per element, against the exact
   solid. Per element, never in total: a total hides cancellation.
3. **Overlap ratchet.** Exact clash volume per kind pair, against
   ``fixtures/solids3d_overlaps.json``. Re-bless deliberately::

       .venv/bin/python -m pytest packages/engine/tests/test_solids3d.py --bless
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

m3d = pytest.importorskip("manifold3d")

from typehaus.solids3d.audit import overlaps  # noqa: E402
from typehaus.solids3d.convert import element_solids, mesh_manifold, to_manifold  # noqa: E402
from typehaus.solids3d.recorder import drawn_placeables  # noqa: E402

# Connected return runs and their boot meet EQ-S-ERV-MIX's equipment envelope;
# those two kind-pair baselines include the intentional port connections (DU-A-HP1-EAST-RET
# is all boot, so its 1" lap into the box is duct_fitting|equipment). The duct_*|floor/fireblock
# pairs are NOT intended: drawn elbows (2026-11-16) dip into FS-ATTIC's deck, whose holes are cut
# for the straight runs. Shrink them when the holes are cut round the elbows.
# connector_embedded|passage_return: D-B-GYM's jamb returns lap the 1/16" flange of the two
# MASAZ at the sill end (the board humps a flange). opening|slab: D-G-OVERHEAD's jambs stand
# on SL-G-FLOOR's low edge, which rises 0.4 mm under their 1 9/16" depth. GARAGE_ICF_6's
# gwb-stem foot rides the falling slab's plane (resolve/layer_seat.py), so slab|wall holds.
# pipe_refrigerant|* are the linesets' cavity rises and plate/rim/deck bores, as for drains;
# one is PR-B-RFG-HP2-GYM through W-M-S2's lowest outer girt (not intended, open). The 4"
# vent grew vent|wall and grazes an attic joist (framing|vent). baseboard|insulation is
# W-A-S3's base end 0.22" past the corner into the roof bay fill over W-A-E1's 3" plates.
# *|wall_skin (#184): laps the roof's own framing element used to hide. framing| is the garage gable
# trusses' webs in the gable sheathing's plane (OPEN) and the eave girt blocks in the heel foam.
# connector_embedded|fireblock: the NW corner STHD's leaf, on W-M-N3B's stud face, passes the
# 3/4" FO-M-ERV-OA lid sheet, which runs 1/4" past that face (3" x 0.1"; the lid is notched).
# pipe_sleeve|sub_slab: SP-B-SAUNA-FD's flat-bottomed sleeve sits at the dish's low point, so
# its rim dips ~1/32" into the XPS rising under the dish (#148); the drain passes it anyway.
# ERV move (14d558949, blessed 2026-11-21): duct_*|insulation_wrap is each lagged leg in its
# own wrap; duct_fitting|pipe_drain is DU-ERV-EA's drain tee taking PR-B-ERV-EA-DRAIN.
# duct_supply|duct_support is OPEN, not intended: DU-ERV-RISER-EXH's two straps rise through
# DU-ERV-RISER-SUP stacked over its whole leg (owner decision pending: a shared trapeze or a
# slid station). A clashing end strap whose fitting the next leg holds is dropped (2026-11-21).
# ceiling|duct_exhaust is DU-B-ERV-R-BATH in RM-B-BATH's hung ceiling: the "ceiling" solid is the
# whole 12 3/4" service cavity (84 3/16"-97 9/16"), the duct's 56" east leg stands 4 5/16" over the
# board and only its drop to REG-B-EXH1 passes it (2026-12-21). cleanout_extension|sub_slab is
# CO-B-SAUNA-HEAD's 3" line rising 44 3/4" to its floor cap (was 25 1/4") through foam and stone.
# equipment|pipe_water_hot is PR-B-HW-TRUNK's elbow at EQ-B-WH's hot tap, on the riser cover's
# face. pipe_water_cold|wall grew by PR-B-CW-WH's 7'-7" drop inside W-B-BA-E's stud bay.
# The study void (2026-12-21): beam|framing is the attic joists drawn to FO-A-STAIR's and the
# nook's edge, 3 1/2" over the flush beams they hang from, as at every flush beam. beam|wall is
# five drawn contacts: BM-S-VOID-E on W-S-E1's plate in its rim band (0.0684 m3); the south ends of
# it, BM-S-GALLERY and BM-S-NOOK-E 3/4" into W-S-S2's rim band (0.0005 each), a band not cut round
# them; and BM-M-FIRE-LINTEL under its own brick (0.0091, there before). ceiling|column, ceiling|connector and connector|soffit are P-S-NOOK and the HHUS410 lips
# (1/16") at the ceiling board, connector|railing one HHUS410 at RL-A-HOIST's end block (relieved
# 1/8" on site), railing|spiral_stair_rail the kit's two bars let into the gallery post,
# duct_support|electrical_box a strap 1/32" into AL-S-HALL's box.
# electrical_box_support|framing is one ceiling-box bar grazing the garage roof framing.
# 2026-12-26: backwater_valve|pipe_drain is the valve in its own line; column|sub_slab is PT-BW-E/-GE
# through the rock bed under the entry's bottom tier; conduit_power|wall grew by the hot tub's cast-in PVC.
# 2026-12-27: drain_column|drain_tile grew with the wider washed stone beside the footings; cleanout_*|pipe_vent is
# CO-M-WASH in its own stack; duct_exhaust|duct_support is OPEN: DU-ERV-OA's strap grazes DU-B-ERV-R-BATH.
GOLDEN = Path(__file__).parent / "fixtures" / "solids3d_overlaps.json"
#: The billed volume may differ from the exact solid by this much (relative, absolute m^3).
VOLUME_TOLERANCE = (0.01, 1e-7)
#: Overlap growth past max(this share, this many m^3) on a kind pair is a new clash.
GROWTH_TOLERANCE = (0.10, 0.001)


@pytest.fixture(scope="module",
                params=["catlin", pytest.param("starter", marks=pytest.mark.starter)])
def house_model(request, catlin_model_ro):
    return catlin_model_ro if request.param == "catlin" else request.getfixturevalue(
        "starter_model")


def _defect(solid) -> str | None:
    manifold = solid if isinstance(solid, m3d.Manifold) else to_manifold(solid)
    if manifold.status() != m3d.Error.NoError:
        return str(manifold.status())
    if manifold.is_empty():
        return "empty"
    volume = manifold.volume()
    return None if volume > 0 else f"inverted ({volume:.3g} m^3)"


def test_every_ir_solid_is_a_closed_outward_manifold(house_model):
    defects = [f"{element.uid} {type(solid).__name__}: {problem}"
               for element in house_model.geometry.elements
               for solid in element_solids(element) if (problem := _defect(solid))]
    assert not defects, "\n".join(defects[:40])


@pytest.mark.slow
def test_every_drawn_placeable_is_a_closed_outward_manifold(house_model):
    defects = [f"{item.tag} ({item.type_ref}) {type(primitive.solid).__name__}: {problem}"
               for item, primitives in drawn_placeables(house_model)
               for primitive in primitives if (problem := _defect(primitive.solid))]
    assert not defects, "\n".join(defects[:40])


def test_billed_solid_volume_is_the_exact_solid(house_model):
    """Catches a raked top, a void lapping its outline, a mesh or a sloped run billed as the
    flat prism of its silhouette. Compared with the SUM of each element's solids, not their
    union: a run's butt-jointed legs lap at a turn, and the run is bought by its centreline."""
    from typehaus.takeoff.framing import billed_volume_m3, volume_billed_solids

    soffits = {soffit.uid: soffit for soffit in house_model.soffits}
    relative, absolute = VOLUME_TOLERANCE
    wrong = []
    for solid in volume_billed_solids(house_model):
        element = house_model.geometry.by_uid(solid.uid)
        assert element is not None, f"{solid.tag} is billed but has no geometry"
        exact = sum(to_manifold(item).volume() for part in element.parts for item in part.solids)
        billed = billed_volume_m3(solid, soffits)
        if abs(billed - exact) > max(relative * exact, absolute):
            wrong.append(f"{solid.tag} ({solid.category}): billed {billed:.6f} m^3, "
                         f"solid {exact:.6f} m^3")
    assert not wrong, "\n".join(wrong)


@pytest.mark.slow
def test_overlap_ratchet(catlin_model_ro, request):
    live = {f"{a}|{b}": [count, round(volume, 6)]
            for (a, b), (count, volume) in sorted(overlaps(catlin_model_ro.geometry).items())}
    if request.config.getoption("--bless"):
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text("{\n" + ",\n".join(f"  {json.dumps(pair)}: {json.dumps(value)}"
                                              for pair, value in live.items()) + "\n}\n")
        pytest.skip(f"blessed {len(live)} overlap kind pairs")
    assert GOLDEN.is_file(), f"no overlap golden; run with --bless ({GOLDEN})"
    golden = json.loads(GOLDEN.read_text())
    share, floor = GROWTH_TOLERANCE
    grown = [f"{pair}: new, {count} pair(s), {volume:.4f} m^3"
             for pair, (count, volume) in live.items() if pair not in golden]
    grown += [f"{pair}: {golden[pair][1]:.4f} -> {volume:.4f} m^3 ({count} pairs)"
              for pair, (count, volume) in live.items()
              if pair in golden and volume - golden[pair][1] > max(share * golden[pair][1], floor)]
    assert not grown, ("solids overlap more than the reviewed golden; bless only a reviewed "
                       "change:\n  " + "\n  ".join(grown))


def test_every_void_is_cut_whatever_its_winding():
    """Two overlapping voids wound opposite ways, and a raked prism's second void."""
    from typehaus.resolve.geometry_ir import GPrism

    def square(x0, y0, x1, y1):
        return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))

    crossed = (square(1, 1, 3, 3), tuple(reversed(square(2, 2, 4, 4))))
    assert to_manifold(GPrism(square(0, 0, 5, 5), 0.0, 1.0, voids=crossed)).volume() == (
        pytest.approx(25 - 7))
    raked = GPrism(square(0, 0, 5, 5), 0.0, 1.0, top=(2.0, 2.0, 2.0, 2.0),
                   voids=(square(1, 1, 2, 2), square(3, 3, 4, 4)))
    assert to_manifold(raked).volume() == pytest.approx(2 * (25 - 2))


_TIES = ("H2.5A", "H10ASS", "LSTA24", "MSTA12Z", "A35Z", "LS30", "HGAM10", "LTP4", "STHD14",
         "STHD14RJ", "HETA20Z", "MASA", "DTT2Z", "SP4", "SP6", "APVKB45-6", "KBS1Z")
_HANGERS = ("LUS28", "IUS2.56/11.88", "HU28-2Z", "HUC212-3", "HHUS410", "LSSR2.37Z", "LSCZ",
            "THA422")


@pytest.mark.parametrize(("family", "part"), [("tie", part) for part in _TIES]
                         + [("hanger", part) for part in _HANGERS])
def test_catalog_connector_meshes_are_closed_outward_solids(family, part):
    """The whole catalog, not only the parts a house happens to use."""
    from typehaus.resolve.connector_geometry.hangers import hanger_mesh
    from typehaus.resolve.connector_geometry.ties import tie_mesh

    mesh = (tie_mesh if family == "tie" else hanger_mesh)(part)
    manifold = mesh_manifold(mesh.positions, mesh.triangles)
    assert manifold.status() == m3d.Error.NoError
    assert manifold.volume() > 0
