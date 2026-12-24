"""A finish relief may reach a wall end without weakening the framed-opening rule."""
from types import SimpleNamespace

import pytest

from typehaus.checks.integrity.checks import opening_fits_host


@pytest.mark.parametrize("right_edge,depth,framed,passes", [
    (3.0, 0.02, False, True),
    (3.01, 0.02, False, False),
    (3.0, 0.02, True, False),
    (3.0, None, True, False),
    (2.9, None, True, True),
])
def test_only_unframed_blind_recesses_can_terminate_at_the_host_end(
    right_edge, depth, framed, passes,
):
    opening = SimpleNamespace(
        tag="RELIEF", host_wall="W", center_along_m=right_edge - 0.1, width_m=0.2,
        frame_start_support_wall=None, frame_end_support_wall=None,
        depth_m=depth, framing_required=framed, pocket_run_m=0, sill_m=1.0, height_m=0.5,
    )
    wall = SimpleNamespace(axis=((0, 0), (3, 0)), base_ref_z_m=0.0, z1_m=2.7, top_z0_m=None,
                           top_z1_m=None, plate_top_z_m=None)
    model = SimpleNamespace(openings=[opening], wall=lambda tag: wall)
    findings = opening_fits_host(SimpleNamespace(model=model, plan=None))
    assert (not findings) is passes


def _fits(*openings, **wall):
    wall = SimpleNamespace(**{"axis": ((0, 0), (6, 0)), "base_ref_z_m": 0.0, "z1_m": 2.7,
                              "top_z0_m": None, "top_z1_m": None, "plate_top_z_m": 2.4,
                              "rake_plate_drop_m": 0.0, **wall})
    ops = [SimpleNamespace(**{
        "tag": tag, "host_wall": "W", "center_along_m": centre, "width_m": 1.0, "sill_m": sill,
        "height_m": 1.2, "frame_start_support_wall": None, "frame_end_support_wall": None,
        "depth_m": None, "depth_from": "interior", "framing_required": True, "pocket_run_m": 0,
        **extra}) for tag, centre, sill, extra in openings]
    model = SimpleNamespace(openings=ops, wall=lambda tag: wall)
    return [f.element_tags for f in opening_fits_host(SimpleNamespace(model=model, plan=None))]


def test_openings_overlapping_or_over_the_plate_are_named():
    recess = {"depth_m": 0.02, "framing_required": False}
    assert _fits(("A", 1.0, 0.9, {}), ("B", 1.5, 0.9, {})) == [("A", "B", "W")]
    assert not _fits(("A", 1.0, 0.9, {}), ("B", 2.0, 0.9, {}))      # side by side
    assert not _fits(("A", 1.0, 0.0, {}), ("B", 1.0, 1.2, {}))      # one over the other
    assert not _fits(("A", 1.0, 0.9, {}), ("B", 1.0, 0.9, recess))  # a finish recess
    assert _fits(("A", 1.0, 1.3, {})) == [("A", "W")]               # 2.5 m head, 2.4 m plate
    # A gable falling from 4 m to 1 m: the head clears it at one jamb only.
    gable = {"top_z0_m": 4.0, "top_z1_m": 1.0}
    assert not _fits(("A", 2.0, 1.3, {}), **gable)
    assert _fits(("A", 3.0, 1.3, {}), **gable) == [("A", "W")]
