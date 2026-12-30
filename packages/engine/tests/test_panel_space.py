"""NEC 110.26(A) working space and 110.26(E)(1) dedicated space in front of / over a panel."""

from __future__ import annotations

import copy

from typehaus.checks import run_from_model
from typehaus.resolve.model import ResolvedDuct

_WORK, _DEDICATED = "electrical.panel_working_space", "electrical.panel_dedicated_space"


def _results(model, cid) -> dict[str, str]:
    return {f.element_tags[0]: f.result.value
            for f in run_from_model(model, [], only=[cid]).findings
            if f.check_id == cid and "every leaf open" not in f.message}


def _duct(tag, path, z):
    return ResolvedDuct(uid=tag, tag=tag, storey="basement", system="supply", path=path,
                        width_m=0.2, depth_m=0.2, diameter_m=0.2, routing="exposed",
                        floor_ref=None, crossings=(), conflicts=(), depth_ok=True,
                        z_m=(z, z))


def test_catlin_panels_clear_and_a_duct_blocks_both_spaces(catlin_model_ro):
    for cid in (_WORK, _DEDICATED):
        assert set(_results(catlin_model_ro, cid).values()) == {"pass"}
    model = copy.copy(catlin_model_ro)
    # ED-B-PANEL faces +x off W-B-W1 at x=0.30 m, y 8.59-9.09 m, floor at -2.78 m.
    model.ducts = [*catlin_model_ro.ducts,
                   _duct("DU-FRONT", [(0.6, 7.0), (0.6, 11.0)], -2.0),
                   _duct("DU-OVER", [(0.25, 8.0), (0.25, 9.5)], -0.4)]
    assert _results(model, _WORK)["ED-B-PANEL"] == "fail"
    assert _results(model, _DEDICATED)["ED-B-PANEL"] == "fail"


def test_conduit_under_a_panel_may_stand_6_inches_proud():
    """(A)(3): conduit below the panel is the installation; anything else still blocks."""
    from types import SimpleNamespace

    from shapely.geometry import box

    from typehaus.checks.mep import electrical_panel_space as space
    from typehaus.resolve.mep_envelopes import Prism

    inch = 0.0254
    body = SimpleNamespace(rotation_degrees=0.0,
                           footprint=[(0, 0), (14 * inch, 0), (14 * inch, 4 * inch), (0, 4 * inch)])
    along, out = space.body_frame(body)
    front = max(x * out[0] + y * out[1] for x, y in body.footprint)
    mid = sum(x * along[0] + y * along[1] for x, y in body.footprint) / 4

    def stub(kind, proud, beside=0.0):
        u, v = mid + beside, front + proud - inch
        x, y = u * along[0] + v * out[0], u * along[1] + v * out[1]
        return Prism("R", kind, box(x - inch, y - inch, x + inch, y + inch), 0.0, 1.0)

    assert space._associated(body, stub("conduit", 3 * inch))
    assert not space._associated(body, stub("conduit", 8 * inch))
    assert not space._associated(body, stub("conduit", 3 * inch, beside=12 * inch))
    assert not space._associated(body, stub("pipe", 3 * inch))


def test_open_doors_90_degree_and_24_inch_access():
    """110.26 intro / (A)(2) on one 14" enclosure, with all its windows or only one clear."""
    from types import SimpleNamespace

    from typehaus.checks.mep import electrical_panel_space as space
    from typehaus.checks.mep.electrical_panel_doors import access_findings, door_findings

    inch = 0.0254
    body = SimpleNamespace(tag="ED-P", rotation_degrees=0.0, storey="main",
                           footprint=[(0, 0), (14 * inch, 0), (14 * inch, 0.1), (0, 0.1)],
                           body_z0_m=1.2, body_z1_m=2.0)
    windows = list(space._windows(body))
    panel = SimpleNamespace(tag="ED-P", type_ref="ED-T-P")

    def verdict(hinge, clear):
        types = {"ED-T-P": SimpleNamespace(door_hinge=hinge)}
        [f] = access_findings([panel], {"ED-P": body}, types, {"ED-P": clear}, {"ED-P": 0.0})
        return f.result.value

    [door] = door_findings([panel], {"ED-P": body}, {"ED-P": windows})
    assert door.result.value == "pass"  # a 14" leaf inside the 36" depth
    assert verdict(None, windows) == "pass"  # some window puts the leaf on its edge
    first = [windows[0]]  # ends at the panel's right edge, 16" of it left of the panel
    assert (verdict("left", first), verdict("right", first), verdict(None, first)) == (
        "fail", "pass", "unknown")


def test_catlin_open_doors_access_is_wired_and_reads_authored_hinges(catlin_solar_model_ro):
    """Every W-B-W1 enclosure passes the access read on its stated hinge."""
    access = {f.element_tags: f.result.value
              for f in run_from_model(catlin_solar_model_ro, [], only=[_WORK]).findings
              if f.check_id == _WORK and "every leaf open" in f.message}

    def verdict(tag):
        [result] = {v for tags, v in access.items() if tag in tags}
        return result

    # one group: each door leaves the 24" stretch beside it on the right hinges
    assert {verdict(t) for t in ("ED-B-BACKUP-PANEL", "ED-B-PANEL-2", "ED-B-PANEL")} == {"pass"}
    assert verdict("ED-B-BACKUP-ENCL") == "pass"  # specified right-hinged
