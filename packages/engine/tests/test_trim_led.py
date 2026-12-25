"""The garage's exterior linear is hosted on the Sill to Soffit's flange (decision #143)."""

from __future__ import annotations

import pytest

from typehaus.quantities import M_PER_IN
from typehaus.resolve.cladding_trim.wall_tops import exposed_wall_top_edges, wall_top_tag
from typehaus.resolve.led_sections import section_extent


def test_garage_runs_sit_on_the_flange_tight_to_the_cladding(catlin_model_ro):
    edges = {wall_top_tag(e): e for e in exposed_wall_top_edges(catlin_model_ro)
             if e.product == "CORRUGATED_SILL_TO_SOFFIT"}
    runs = [r for r in catlin_model_ro.light_runs if r.tag.startswith(("LR-G-EAVE", "LR-G-GABLE"))]
    assert len(runs) == 6
    for run in runs:
        edge = edges[run.host_ref]
        face, width = edge.face, section_extent(run.section)[0]
        zs = run.z_path_m or (run.z_m,) * len(run.path)
        for (x, y), z in zip(run.path, zs, strict=True):
            station = x * face.d[0] + y * face.d[1]
            flange = edge.z_start + (edge.z_end - edge.z_start) * (
                (station - edge.start) / (edge.end - edge.start))
            assert z == pytest.approx(flange, abs=M_PER_IN / 32), run.tag
            inside = x * face.n[0] + y * face.n[1] - width / 2
            assert inside == pytest.approx(face.back + face.layer.thickness_m, abs=1e-6)


def test_another_makers_soffit_receiver_hosts_a_run_too(catlin_model_ro, monkeypatch):
    """The flag on the profile picks the receiver, not the one catalog key; its flange may sit
    off the section's zero."""
    from copy import copy
    from dataclasses import replace

    from typehaus.model.cladding_trim import TrimCondition
    from typehaus.resolve import trim_led
    from typehaus.resolve.cladding_trim import wall_tops

    # Loading a house re-imports the library, so each resolver may hold its own copy.
    for reader in (wall_tops, trim_led):
        profiles = reader.soffit_receiver.__globals__["PROFILES"]
        stock = profiles["CORRUGATED_SILL_TO_SOFFIT"]
        monkeypatch.setitem(profiles, "OTHER_J", replace(
            stock, maker="Other", soffit_flange_y_in=-0.5,
            section_in=tuple((x, y - 0.5) for x, y in stock.section_in)))
    library = catlin_model_ro.plan.library
    materials = tuple(
        m.model_copy(update={"trim_kit": {**m.trim_kit, TrimCondition.EAVE_TOP: "OTHER_J"}})
        if m.trim_kit.get(TrimCondition.EAVE_TOP) == "CORRUGATED_SILL_TO_SOFFIT" else m
        for m in library.materials)
    model = copy(catlin_model_ro)
    model.plan = model.plan.model_copy(
        update={"library": library.model_copy(update={"materials": materials})})
    hosted = [r for r in model.light_runs if (r.host_ref or "").startswith("TRIM-")]
    model.light_runs = [replace(r, host_ref=None) for r in hosted]
    assert hosted and not trim_led.host_trim_runs(model)
    for before, after in zip(hosted, model.light_runs, strict=True):
        assert after.host_ref == before.host_ref and len(after.path) == len(before.path)
        for moved, point in zip(after.path, before.path, strict=True):
            assert moved == pytest.approx(point)
        assert after.z_m == pytest.approx(before.z_m - 0.5 * M_PER_IN)
