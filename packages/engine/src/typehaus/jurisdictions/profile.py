"""What a jurisdiction *is*, as data.

The profile is the coverage authority: it names its own permit items, and every CODE-tier
check must either appear in one or be listed in ``permit_exclusions`` with a reason.
``tests/test_permit_coverage.py`` enforces exactly that, which is what makes the coverage
statement a claim rather than a hope.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import overload

from typehaus.jurisdictions.books import MODEL_BOOKS
from typehaus.jurisdictions.local_rules import LocalRules, LocateRule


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
    # It is a staging lane, not a parking lot: `tests/test_permit_coverage.py` pins how many
    # items may sit in it, so the count can only shrink. One house's missing datum is not a
    # reason to stage a line here: see ``JurisdictionProfile.stageable``.
    blocking: bool = True
    # The line is for a thing few houses have (a spa): where its checks ran and found none of it,
    # it is not listed. Any other line nothing answered reads UNKNOWN.
    when_found: bool = False
    # The line in the words a homeowner or inspector uses, where the label is not in them.
    plain: str = ""
    # Who settles the line, and when, where it is not the designer before the permit.
    closed_by: str = ""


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
    #: Trades (``vocabulary.trades.TRADES``) that may not start until this passes.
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
class PrescriptiveEnvelope:
    """The prescriptive envelope of one climate zone, off the adopted energy code's own table."""

    ceiling_r: float
    floor_r: float
    basement_wall_r: float
    slab_r: float
    window_u_max: float
    # Often the window's number and not a second one: IRC Table N1102.1.2 carries ONE
    # fenestration U-factor for climate zone 6 and R202 makes a glazed door fenestration, so a
    # French or sliding leaf is graded on the window limit. What remains is R402.3.4's
    # exemption for ONE side-hinged opaque door of 24 sf or less, which is why an opaque
    # exterior leaf that states nothing is not reported as a gap.
    door_u_max: float
    # The climate zone, and the harsher one the place also holds. A rule scoped to a zone reads
    # UNKNOWN where neither this nor the table names one.
    zone: str = ""
    neighbour_zone: str = ""
    # The wood-frame wall row: (cavity R, continuous R) pairs, any one passing, or the wall's U.
    wall_options: tuple[tuple[float, float], ...] = ()
    wall_u_max: float | None = None
    # The most a blower door may read, in air changes an hour at 50 Pa.
    ach50_max: float | None = None
    # The energy code by name, and its table as a sheet names it.
    code: str = ""
    table: str = "the energy code's prescriptive table (IRC N1102.1.2)"


@dataclass(frozen=True)
class JurisdictionProfile:
    """A versioned code profile: what one place adopts, states and asks for.

    A fact about one LOT is ``Site``'s, never this one's. A city is its state's profile with a
    few fields replaced (``dataclasses.replace``)."""

    name: str
    edition: str
    effective_date: str
    irc_base: str
    coverage_statement: str
    # The shipped place a house's own ``jurisdiction.toml`` extends; "" for a shipped place.
    extends: str = ""
    # The code the place itself enforces, by name, where ``edition`` is not it. Words only: no
    # rule is read from it.
    enforced_code: str = ""
    # The code books the place adopts (``jurisdictions.books``). A rule read from any other book
    # does not run, and the report says so.
    books: tuple[str, ...] = MODEL_BOOKS
    # (a model code citation, the state's words for it). The longest entry a citation starts
    # with is swapped, so ("UPC 2018", ...) renames the book and a fuller entry one section.
    citations: tuple[tuple[str, str], ...] = ()
    # The editions adopted, as the rules read them (``registry.APPLIED_EDITIONS``). ``irc_base``,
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
    # Why that depth and not the one the house's file states, for the frost finding.
    frost_depth_note: str = ""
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
    # Why that category holds over the whole place, as the calculation package prints it.
    seismic_basis: str = ""
    # The one ultimate wind speed adopted for the whole place, and the rule that adopts it. The
    # calculations read ``Site.design_wind_speed_mph``; these say where that figure comes from.
    statewide_wind_mph: float | None = None
    wind_speed_rule: str = ""
    # The rule amending IRC Table R507.6, whose footnotes state the deck's design loads.
    deck_load_rule: str = ""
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
    # Checks on a line whose answer is somebody else's figure (the utility's, a maker's label).
    # A house may take one of these, and no other, off its own gate, saying why
    # (``preferences.toml`` ``[checks.staged]``).
    stageable: tuple[str, ...] = ()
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
    # What the place's own book adds, by subject, and its one-call law. ``None`` dates no ticket.
    rules: LocalRules = LocalRules()
    locate: LocateRule | None = None
    # The view ids of the forms the place itself asks for. Any other place's set leaves them out.
    forms: tuple[str, ...] = ()

    @property
    def code_name(self) -> str:
        """The code this is built to: the place's own where it names one, else ``edition``."""
        return self.enforced_code or self.edition

    @property
    def code_caveat(self) -> str:
        """What a report says where the place enforces a code the rules are not read from."""
        return self.enforced_code and (
            f"Checked against the {self.edition}; {self.name} enforces the {self.enforced_code}; "
            "the differences have not been examined.")

    def adopts(self, book: str) -> bool:
        return book in self.books

    @overload
    def cite(self, ref: str) -> str: ...
    @overload
    def cite(self, ref: None) -> None: ...
    def cite(self, ref: str | None) -> str | None:
        """A model code citation in this place's words; one it has no words for, as it is."""
        found = max((row for row in self.citations if ref and ref.startswith(row[0])),
                    key=lambda row: len(row[0]), default=None)
        return ref if ref is None or found is None else found[1] + ref[len(found[0]):]

    def permit_check_ids(self) -> frozenset[str]:
        return frozenset(cid for item in self.permit_items for cid in item.check_ids)

    def inspection(self, inspection_id: str) -> InspectionSpec | None:
        for spec in self.inspections:
            if spec.id == inspection_id:
                return spec
        return None
