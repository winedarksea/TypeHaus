"""Article 722 numbering and its Catlin reading (2026 NEC, read in print 2026-11-14)."""

from __future__ import annotations

import pytest
from typehaus.checks import run_from_model
from typehaus.checks.registry import Tier
from typehaus.findings import Result
from typehaus.model.nec import NEC

_CID = "electrical.limited_energy_wiring"


def test_article_722_numbering():
    for name, section in {
        "LIMITED_ENERGY_SEPARATION": "722.15(A)", "LIMITED_ENERGY_IN_RACEWAY": "722.15(G)",
        "LIMITED_ENERGY_WET": "722.2(B)", "LIMITED_ENERGY_MIXING": "722.13",
        "CLASS_2_INSTALL": "722.140(A)(2)", "CLASS_2_RATING": "722.140(A)(3)",
        "POE_AMPACITY": "Table 722.140(B)(2)", "COMMS_SUPPORT": "722.133(C)",
        "BROADBAND_SUPPORT": "722.135(B)", "BROADBAND_COVER": "Table 722.135(A)",
        "COMMS_DWELLING": "722.131(L)", "LIMITED_ENERGY_TEMPERATURE": "722.27",
    }.items():
        assert getattr(NEC, name) == section, name


@pytest.mark.catlin
def test_catlins_limited_energy_runs_share_no_raceway_and_name_their_wet_gaps(
        catlin_solar_model_ro):
    report = run_from_model(catlin_solar_model_ro, [], tier=Tier.ADVISORY, only=_CID)
    found = [f for f in report.findings if f.check_id == _CID]
    assert not [f for f in found if f.result is Result.FAIL]
    passed = {t for f in found if f.result is Result.PASS for t in f.element_tags}
    # Every data and Class 2 raceway, the RSD initiator pair and the laundry track included.
    assert {"CD-M-RSD-INIT", "CD-B-DATA-SHOP", "CD-M-DATA-PORCH"} <= passed
    unknown = {t for f in found if f.result is Result.UNKNOWN for t in f.element_tags}
    # Outdoor stretches carry wet-listed cable (722.2(B)); the schematic entry run is a gap.
    wet = next(f for f in found if f.result is Result.PASS and "wet locations" in f.message)
    assert {"CD-M-RSD-INIT", "CD-M-DATA-PORCH", "CD-M-DATA-CAM-PORCH",
            "CD-M-DATA-CAM-CANOPY"} <= set(wet.element_tags)
    assert unknown == {"CD-M-DATA-ENTRY"}
    assert "CD-B-DATA-SHOP" not in unknown  # wholly indoors


def test_a_supply_states_its_class_or_is_one_unevaluable_row(catlin_plan, catlin_model_ro):
    from _helpers import check_context

    from typehaus.checks.mep.limited_energy import limited_energy_source

    def rows(cls):
        types = [t.model_copy(update={"limited_energy_class": cls}) if t.output_voltage else t
                 for t in catlin_plan.library.electrical_device_types]
        library = catlin_plan.library.model_copy(update={"electrical_device_types": types})
        plan = catlin_plan.model_copy(update={"library": library})
        return limited_energy_source(check_context(plan, catlin_model_ro))

    stated = rows("2")
    passed = [f for f in stated if f.result is Result.PASS]
    assert any("label: Class 2, 24 V, 4.00 A per conductor" in f.message for f in passed)
    (tradfri,) = [f for f in stated if f.result is not Result.PASS]  # states no output
    assert "ED-T-LT-PSU-TRADFRI-30" in tradfri.message
    (gap,) = rows(None)
    assert gap.result is Result.UNKNOWN and "not evaluable" in gap.message
