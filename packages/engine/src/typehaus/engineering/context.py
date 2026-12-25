"""What every calculation is allowed to read: the one argument all of them take.

A leaf of its own, so a reader or a calculation can name it without importing the registry that
runs them."""

from __future__ import annotations

from dataclasses import dataclass

from typehaus.model.plan import PlanModel
from typehaus.resolve.model import ResolvedModel


@dataclass(frozen=True)
class EngineeringContext:
    """What every calculation is allowed to read.

    The plan, the resolved model, and the house's preferences — the same three a check
    gets, minus the jurisdiction profile. A calculation is against a *standard*, not against
    a local amendment: ACI 318 does not change when the city does, and a calc that read the
    profile would be a prescriptive check wearing engineering clothes.
    """

    plan: PlanModel
    model: ResolvedModel
    preferences: object = None
    #: The site's declared soil group (IRC Table R405.1 symbol). A *site fact*, passed in as
    #: a bare string rather than by handing the calc the jurisdiction profile it happens to
    #: be stored on. The distinction is load-bearing: a calculation is against a standard,
    #: and one that could read the profile would be a prescriptive check wearing engineering
    #: clothes — ACI 318 and IBC 1806.2 do not change when the city does. ``None`` is never
    #: defaulted around; a calc that needs it reports INCOMPLETE naming it.
    soil_class: str | None = None
    #: Where that class came from (``model/site.SoilBasis``), or ``None``. Provenance, never
    #: arithmetic: no calculation branches on it, and every one that reads a code table row
    #: off the class flags ``soil_presumed`` and prints the sentence. A site that has said
    #: nothing is presumed.
    soil_basis: object = None
    #: ``wall tag -> BracingSurplus | None`` — what IRC R602.10 asks of the braced wall line
    #: a wall stands on, and what its panels provide. Read by ``diaphragm_delivery`` to grade
    #: a DELIVERED shear on the surplus alone. The arithmetic is ``checks``' (``bracing_eval``)
    #: and this package may not import it, so ``checks/run.build_engineering`` hands a reader
    #: in, as it hands the soil class in. ``None`` here makes those rows INCOMPLETE, by name.
    bracing: object = None
    #: The seismic design category the site is built to (IRC R301.2.2), or ``None``. A site
    #: fact like the soil class; what a calc may do with it is EARN a NOT-APPLICABLE on a
    #: provision that is seismic-only (SDPWS 4.2.5.2's drift limit), never branch arithmetic.
    #: ``seismic.with_seismic_case`` reads it to hold a wind-only lateral record open.
    seismic_design_category: str | None = None
    #: The adopted IRC edition (the profile's ``irc_year``), or ``None``. A site fact like the
    #: soil class: what it may do is KEY a deferral off the prescriptive table it adopts
    #: (``veneer_anchor``), never branch a calculation's arithmetic.
    irc_year: int | None = None
