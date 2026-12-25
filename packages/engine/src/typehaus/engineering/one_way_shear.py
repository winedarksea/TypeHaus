"""One-way shear strength of a concrete section with no stirrups, ACI 318-19 §22.5.5.1.

Table 22.5.5.1 keeps ``2 lambda sqrt(f'c)`` for members with at least ``A_v,min``. Without it
row (c) applies: ``Vc = 8 lambda_s lambda (rho_w)^(1/3) sqrt(f'c) b_w d``, axial force left out.
Formula and terms read in StructurePoint's worked retaining wall (DE-Cantilever-Retaining-
Wall-ACI-19, §5) and Bentley's RAM Structural System help, the 100 psi limit on ``sqrt(f'c)``
(§22.5.3.1) in StructurePoint's wall-shear flow chart; oracle
``sunken_garden_court_free_body.md`` §7g.
"""

from __future__ import annotations

import math

from typehaus.engineering.item import Step, num

#: ACI 318-19 Table 21.2.1, shear.
PHI_SHEAR = 0.75
#: ACI 318-19 §22.5.3.1: the most ``sqrt(f'c)`` may count for in shear.
MAX_ROOT_FC_PSI = 100.0
CITATION = ("ACI 318-19 Table 22.5.5.1(c), no stirrups: "
            "Vc = 8 lambda_s lambda (rho_w)^(1/3) sqrt(f'c) b d, phi 0.75")


def size_effect(d_in: float) -> float:
    """``lambda_s``, §22.5.5.1.3. §13.2.6.2 lets a shallow footing leave it out; kept here."""
    return min(1.0, math.sqrt(2.0 / (1.0 + d_in / 10.0)))


def root_fc_psi(fc_psi: float) -> float:
    return min(math.sqrt(fc_psi), MAX_ROOT_FC_PSI)


def phi_vc_lb(fc_psi: float, width_in: float, d_in: float, steel_in2: float) -> float:
    """``phi Vc`` of a normalweight section, ``steel_in2`` its tension steel in ``width_in``."""
    rho = steel_in2 / (width_in * d_in)
    return (PHI_SHEAR * 8.0 * size_effect(d_in) * rho ** (1.0 / 3.0) * root_fc_psi(fc_psi)
            * width_in * d_in)


def shear_steps(fc_psi: float, width_in: float, d_in: float, steel_in2: float, unit: str,
                what: str, symbol: str = "phi Vc") -> tuple[Step, ...]:
    """The working of :func:`phi_vc_lb`; ``what`` describes the last line."""
    rho, lam = steel_in2 / (width_in * d_in), size_effect(d_in)
    root, source = f"sqrt({num(fc_psi)})", "ACI 318-19 Table 22.5.5.1(c), no stirrups"
    if root_fc_psi(fc_psi) < math.sqrt(fc_psi):
        root, source = num(MAX_ROOT_FC_PSI), f"{source}; sqrt(f'c) at most 100 psi, §22.5.3.1"
    return (
        Step("rho_w", "tension steel ratio for shear", rho, "", "A_s / (b d)",
             f"{num(steel_in2)} / ({num(width_in)} x {num(d_in)})"),
        Step("lambda_s", "size effect factor, 1 at most", lam, "", "sqrt(2 / (1 + d / 10))",
             f"min(1, sqrt(2 / (1 + {num(d_in)} / 10)))", "ACI 318-19 §22.5.5.1.3"),
        Step(symbol, what, phi_vc_lb(fc_psi, width_in, d_in, steel_in2), unit,
             "0.75 x 8 lambda_s rho_w^(1/3) sqrt(f'c) b d",
             f"0.75 x 8 x {num(lam)} x {num(rho)}^(1/3) x {root} x "
             f"{num(width_in)} x {num(d_in)}",
             f"{source}; phi from Table 21.2.1"))
