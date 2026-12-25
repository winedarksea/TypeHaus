"""The starter's ridge posts, against ``houses/starter/notes/cape_basis.md`` §3."""

from __future__ import annotations

import pytest

from typehaus.engineering.nds import column_stability
from typehaus.engineering.ridge_post import CD_SNOW, TIMBER_DRY


def test_column_stability_matches_the_note() -> None:
    """6x6 DF-L No. 2 P&T over 158.9": F_cE 463 psi, C_P 0.484, P' 11.8 k."""
    fc, emin, _row = TIMBER_DRY["Douglas Fir-Larch No. 2"]
    fc_star = fc * CD_SNOW
    assert fc_star == pytest.approx(805.0)
    fce, cp = column_stability(158.9, 5.5, fc_star, emin)
    assert fce == pytest.approx(463.0, abs=1.0)
    assert cp == pytest.approx(0.484, abs=0.001)
    assert fc_star * cp * 5.5 ** 2 == pytest.approx(11_800.0, abs=60.0)
