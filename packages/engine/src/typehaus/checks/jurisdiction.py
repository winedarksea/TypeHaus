"""What a jurisdiction *is*, as data.

The profile is the coverage authority: it names its own permit items, and every CODE-tier
check must either appear in one or be listed in ``permit_exclusions`` with a reason.
``tests/test_permit_coverage.py`` enforces exactly that, which is what makes the coverage
statement a claim rather than a hope.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from typehaus.findings import HouseInputError
from typehaus.model.nec import NEC

if TYPE_CHECKING:  # pragma: no cover - a type-only edge, and the runtime import would cycle
    from typehaus.checks.code.mn_energy import PrescriptiveEnvelope


#: The one edition of each code the rules, tables and calculations here are read from. A
#: profile states its own in the fields of these names, and one that differs is refused.
APPLIED_EDITIONS: dict[str, object] = {
    "irc_year": 2018, "nec_edition": NEC.EDITION, "asce7_edition": "7-16"}


class UnsupportedEdition(HouseInputError):
    """A profile adopts an edition of a code that no rule here is read from."""


@dataclass(frozen=True)
class PermitItemSpec:
    """One line of a jurisdiction's permit checklist, and the checks that answer it."""

    label: str
    check_ids: tuple[str, ...]
    # The citation(s) this line rests on, for the printed cover sheet.
    code_refs: tuple[str, ...] = ()
    # Does this line gate the permit set? A non-blocking item is printed and evaluated like
    # any other, but does not hold up `haus permit-check` or `haus print`.
    #
    # This exists because UNKNOWN blocks exactly as hard as FAIL — correctly, since "we could
    # not evaluate this" is not a permit-ready answer — and a newly encoded rule normally
    # starts UNKNOWN against a house authored before it existed. Without a way to say "this
    # rule is real, is running, and is not yet gating", the only options when adding a rule
    # are to brick the reference house's print pipeline or to leave the rule off the
    # checklist entirely, and the second is the drift this profile mechanism exists to stop.
    #
    # An item flips to blocking in the commit that makes the house pass it. It is a staging
    # lane, not a parking lot: `tests/test_permit_coverage.py` pins how many items may sit
    # in it, so the count can only shrink.
    blocking: bool = True


@dataclass(frozen=True)
class InspectionSpec:
    """One inspection a jurisdiction requires, as data — beside :class:`PermitItemSpec`.

    A permit item asks "does the *drawing set* answer this rule"; an inspection asks "may
    the next trade start". They share the check registry and nothing else, which is why
    this is a second spec rather than a field on the first.

    Nothing here is a date or a duration. ``after`` is a partial order over inspections,
    ``gates`` names the trades that may not start until this one passes, and when either
    of those is satisfied is a fact about the site that only the owner can enter.
    """

    id: str
    label: str
    #: Who inspects. ``"report"`` is a third-party test result filed with the AHJ (a blower
    #: door), ``"owner"`` a hold the owner placed on themselves — neither is an AHJ visit,
    #: and calling both "building" would put a phone number on something nobody calls.
    authority: str
    #: Inspections that must be resolved before this one is requested.
    after: tuple[str, ...] = ()
    #: Trades (``emit.trades.TRADES``) that may not start until this passes.
    gates: tuple[str, ...] = ()
    #: Registry check ids whose findings must fold to PASS/N/A — same precedence as
    #: ``permit.py``: FAIL beats UNKNOWN beats all-N/A beats PASS.
    check_ids: tuple[str, ...] = ()
    #: Documents and physical items that must be on site, ticked by hand. The model cannot
    #: know whether the permit card is stapled to a stud.
    on_site: tuple[str, ...] = ()
    code_refs: tuple[str, ...] = ()
    #: Which build milestone this inspection sits in
    #: (:data:`typehaus.schedule.milestones.MILESTONES`). Declared rather than derived:
    #: the slab inspection and the braced-wall inspection both gate a trade in the
    #: weathertight slice, and only one of them happens in that phase of the build. No rule
    #: over ``after`` and ``gates`` separates them, so a rule that tried would be a guess
    #: dressed as a derivation. Empty inherits from ``after``, then falls to the first.
    milestone: str = ""
    #: Key into :mod:`typehaus.schedule.applicability`. ``None`` means the inspection always
    #: applies. A key whose evidence is inconclusive leaves the inspection listed as
    #: "applicability unknown" — N/A is earned, never assumed.
    applies_when: str | None = None


@dataclass(frozen=True)
class JurisdictionProfile:
    """A versioned code profile."""

    name: str
    edition: str
    effective_date: str
    irc_base: str
    coverage_statement: str
    # The editions adopted, as the rules read them (:data:`APPLIED_EDITIONS`). ``irc_base``,
    # ``nec_base`` and ``asce_edition`` are the words the cover prints for the same facts.
    irc_year: int | None = None
    nec_edition: str = ""
    asce7_edition: str = ""
    # The NEC edition the electrical rules rest on, where it differs from the cycle
    # ``edition``/``irc_base`` name. Empty when the profile makes no electrical claim.
    nec_base: str = ""
    # The load standard the adopted code cycle references (printed on the calc package cover).
    asce_edition: str = ""
    frost_depth_in: float | None = None
    # Presumptive load-bearing value of the soil (IRC Table R401.4.1). Footing *sizing* is
    # meaningless without it — required area is tributary load divided by this — so the
    # footing check reports UNKNOWN rather than a silent pass when a profile omits it.
    soil_bearing_psf: float | None = None
    # Unified soil classification of the backfill (IRC Table R405.1 group names: "GW", "GP",
    # "GM", "SW", "SC", "ML", "CL", ...). It selects the equivalent-fluid lateral pressure
    # column — 30, 45 or 60 psf/ft — that IRC Table R404.1.2(1) is published against. Absent,
    # the unbalanced-fill check reports UNKNOWN: the three columns give wall thicknesses two
    # steps apart, so guessing one is choosing an answer, not defaulting.
    soil_class: str | None = None
    # IRC Table R301.2.2.1's Seismic Design Category, as the jurisdiction assigns it. It is a
    # property of the JURISDICTION and not of the house: the IRC assigns it from the mapped
    # short-period spectral response S_DS for the site, which no element of a plan carries.
    #
    # It existed nowhere in this engine until 2026-09-15, which the structural notes sheet
    # said out loud ("SEISMIC ... NOT STATED IN THIS MODEL"). Several IRC provisions are
    # scoped by it and could therefore not be graded at all — 2024 R403.5's crushed-stone
    # footings are limited to A, B and C, and R602.10's bracing tables change above it.
    #
    # ``None`` means the profile states none, and a rule scoped on it must report UNKNOWN
    # rather than assume the friendliest category. Minnesota is A across the state.
    seismic_design_category: str | None = None
    # Table R301.2(1) columns the jurisdiction fills in itself, as S-001 prints them.
    weathering: str = ""
    ice_barrier: str = ""
    # The permit checklist this jurisdiction gates on, in print order.
    permit_items: tuple[PermitItemSpec, ...] = ()
    # The inspections this jurisdiction requires, in the order its rule states them.
    # Empty on a profile that makes no inspection claim — `haus inspections` then says
    # so rather than printing a plausible list nobody adopted.
    inspections: tuple[InspectionSpec, ...] = ()
    # (check_id, reason) for registered checks this profile deliberately does not put on the
    # checklist. An unlisted, unreferenced check is a coverage hole, not a choice. The
    # coverage test gates CODE-tier ids; a check from another tier may be listed here too,
    # to say out loud that it runs and is not a permit line.
    permit_exclusions: tuple[tuple[str, str], ...] = ()
    # The prescriptive envelope table this jurisdiction's climate zone imposes. ``None``
    # means the profile states none, and the energy check reports UNKNOWN rather than
    # silently applying Minnesota's numbers.
    climate: PrescriptiveEnvelope | None = field(default=None)
    # The licensure certification a sealing professional must letter onto each sheet they
    # are responsible for (Minn. R. 1800.4200 subp. 3-4 in Minnesota). It is the
    # jurisdiction's own wording, verbatim, which is why it is data on the profile and not a
    # string in the sheet writer: a profile that states none prints none, rather than
    # printing Minnesota's sentence over another state's set.
    seal_certification: str | None = None
    # The rule under which the building official may approve a deferred submittal.
    deferral_rule: str = ""

    def refuse_other_editions(self) -> JurisdictionProfile:
        """This profile, or :class:`UnsupportedEdition`: a label may not claim a code whose
        rules did not run. A code the profile does not name is not a claim."""
        wrong = [f"{name} = {getattr(self, name)!r} (this engine applies {applied!r})"
                 for name, applied in APPLIED_EDITIONS.items()
                 if getattr(self, name) not in (None, "", applied)]
        if wrong:
            raise UnsupportedEdition(
                f"jurisdiction profile {self.name!r} adopts a code edition this engine does "
                f"not apply: {'; '.join(wrong)}")
        return self

    def permit_check_ids(self) -> frozenset[str]:
        return frozenset(cid for item in self.permit_items for cid in item.check_ids)

    def inspection(self, inspection_id: str) -> InspectionSpec | None:
        for spec in self.inspections:
            if spec.id == inspection_id:
                return spec
        return None
