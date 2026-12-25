"""The suite's registry and its lazily-memoising result map.

Deliberately *not* a ``Tier.ENGINEERING`` inside ``checks/registry.py``, for two reasons
that pull the same way. ``run_checks`` is a flat loop with no ordering, so a prescriptive
check that needed an engineering result first would force two registry passes and an
implicit dependency between tiers. And the output is not a :class:`Finding` at all: it is a
calculation record with numbers in it, which ``Finding`` cannot hold.

The map is lazy. ``haus check --tier code`` must not pay to design a retaining wall, and
nothing here runs until a check asks for an item by id.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from dataclasses import replace as _replace

from typehaus.engineering import memo
from typehaus.engineering.balcony_loads import planter_allowance
from typehaus.engineering.deck_snow import with_deck_snow
from typehaus.engineering.house_bases import refuse_unknown_kinds, with_house_bases
from typehaus.engineering.item import EngineeringRecord, Oracle, Status, item_id, no_calc
from typehaus.engineering.seismic import with_seismic_case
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


#: ``kind`` -> the function that enumerates and computes every item of that kind.
_CALCS: dict[str, Callable[[EngineeringContext], list[EngineeringRecord]]] = {}
#: ``kind`` -> the function that enumerates the *keys* of that kind without computing them.
#: A kind may register only this, which is how ``rafter/RF-GARAGE`` exists as an item with
#: no calculation behind it: the item has to be nameable before anyone can seal it.
_KEYS: dict[str, Callable[[EngineeringContext], list[str]]] = {}


def calc(kind: str) -> Callable[
        [Callable[[EngineeringContext], list[EngineeringRecord]]],
        Callable[[EngineeringContext], list[EngineeringRecord]]]:
    """Register the calculation for one limit-state family."""

    def deco(fn):  # type: ignore[no-untyped-def]
        _CALCS[kind] = fn
        return fn

    return deco


def keys(kind: str) -> Callable[
        [Callable[[EngineeringContext], list[str]]],
        Callable[[EngineeringContext], list[str]]]:
    """Register the *enumeration* for one kind, separately from its arithmetic.

    Split from :func:`calc` on purpose. An item that this engine will never compute — a
    trussed roof, where the fabricator's sealed design governs — still has to appear in the
    register, in ``haus engineering``, and on the permit line, or the outstanding work is
    invisible again. Registering keys without a calc is how it does.
    """

    def deco(fn):  # type: ignore[no-untyped-def]
        _KEYS[kind] = fn
        return fn

    return deco


#: ``kind`` -> the hand-worked note(s) that independently reproduce that family's
#: arithmetic. Declared per *kind* rather than per record because an oracle is a property of
#: the calculation, not of the wall it was run on — and because a record built on some
#: branch nobody remembered would otherwise ship with no independent check named. Stamped on
#: in :meth:`EngineeringResults._run`, so a calc module cannot forget to thread it through
#: five constructors.
_ORACLES: dict[str, tuple[Oracle, ...]] = {}


def oracled_by(kind: str, *oracle: Oracle) -> None:
    """Declare which notes independently verify one kind of calculation.

    The root ``CLAUDE.md`` rule — "a calc that only agrees with itself is not verified" —
    lives today in module docstrings, where the reviewer holding the CLI output cannot
    reach it. This is that reference as data. ``tests/test_calc_package.py`` lints that
    every registered kind names one and that every named note exists on disk.
    """
    _ORACLES[kind] = tuple(oracle)


def oracles_for(kind: str) -> tuple[Oracle, ...]:
    return _ORACLES.get(kind, ())


def _no_calc(kind: str, key: str, ctx: EngineeringContext | None = None) -> EngineeringRecord:
    """A NO_CALC record for one item, carrying its kind's declared deferral when it has one.

    Without this, every uncomputed item reads "no calculation is registered for this kind",
    which names nobody. ``engineering/deferred.py`` is where a kind says who *does* own the
    design; the import is local because that module registers keys onto this one.
    """
    from typehaus.engineering.deferred import DEFERRALS

    deferral = DEFERRALS.get(kind)
    if deferral is not None:
        return deferral.record(key, ctx)
    return no_calc(kind, key, oracle=_ORACLES.get(kind, ()))


def has_calc(kind: str) -> bool:
    """Whether ``kind`` has a calculation, not merely an enumeration of keys."""
    return kind in _CALCS


def registered_kinds() -> tuple[str, ...]:
    return tuple(sorted(set(_CALCS) | set(_KEYS)))


def keys_of(kind: str, ctx: EngineeringContext) -> list[str]:
    """The element keys one kind enumerates — the register's own list, never re-walked.

    A check that names a kind's items walks this, so the checklist line and the register
    cannot disagree about which elements exist. A computed kind with no key function is
    enumerated off its records.
    """
    if kind in _KEYS:
        return list(_KEYS[kind](ctx))
    if kind in _CALCS:
        return sorted({record.key for record in _CALCS[kind](ctx)})
    return []


def has_items(plan: PlanModel, model: ResolvedModel, preferences: object = None) -> bool:
    """Whether this house has anything to engineer, off the key lists alone."""
    ctx = EngineeringContext(plan=plan, model=model, preferences=preferences)
    return any(keys_of(kind, ctx) for kind in registered_kinds())


@dataclass
class EngineeringResults(Mapping[str, EngineeringRecord]):
    """Every engineering item this house has, computed on first ask and then remembered.

    A ``Mapping`` so a check can write ``ctx.engineering[item]`` and ``item in
    ctx.engineering`` without learning a second vocabulary. Asking for an item of a kind
    nobody registered a calculation for yields a ``NO_CALC`` record rather than a
    ``KeyError`` — the whole point is that "an engineer owns this" is a state, not an error.
    """

    context: EngineeringContext
    _records: dict[str, EngineeringRecord] = field(default_factory=dict)
    _done: set[str] = field(default_factory=set)

    def _run(self, kind: str) -> None:
        if kind in self._done:
            return
        if not self._done:
            refuse_unknown_kinds(self.context, registered_kinds())
            planter_allowance(self.context)   # refuses a misspelled key before anything grades
        self._done.add(kind)
        for key in _KEYS.get(kind, lambda _ctx: [])(self.context):
            self._records.setdefault(item_id(kind, key), _no_calc(kind, key, self.context))
        stamp = _ORACLES.get(kind, ())
        with memo.scope():
            for record in _CALCS.get(kind, lambda _ctx: [])(self.context):
                if stamp and not record.oracle:
                    record = _replace(record, oracle=stamp)
                record = with_deck_snow(
                    with_seismic_case(record, self.context.seismic_design_category),
                    self.context)
                self._records[record.item_id] = with_house_bases(record, self.context)

    def _resolve_all(self) -> None:
        for kind in registered_kinds():
            self._run(kind)

    def __getitem__(self, key: str) -> EngineeringRecord:
        kind = key.split("/", 1)[0]
        self._run(kind)
        record = self._records.get(key)
        if record is not None:
            return record
        element = key.split("/", 1)[1] if "/" in key else key
        # A GROUP item is keyed by one member's tag and covers the rest — the twenty
        # board-and-batten walls are one design and one seal, and `retaining_system` is the
        # same shape. Asking by any member has to reach the record, or a person reading a
        # FAIL on `W-M-S1` is told nothing is registered for a wall that is in fact graded.
        # ``__contains__`` stays strict: the item list is the group keys, not their members.
        for record in self._records.values():
            if record.kind == kind and element in record.element_tags:
                return record
        return _no_calc(kind, element, self.context)

    def __contains__(self, key: object) -> bool:
        """Whether a *computed or enumerated* item exists under this id.

        ``__getitem__`` never raises, so this is the question a caller actually has:
        "did the suite produce anything for this?", not "will the lookup work?".
        """
        if not isinstance(key, str):
            return False
        self._run(key.split("/", 1)[0])
        return key in self._records

    def __iter__(self) -> Iterator[str]:
        self._resolve_all()
        return iter(sorted(self._records))

    def __len__(self) -> int:
        self._resolve_all()
        return len(self._records)

    @property
    def unresolved(self) -> tuple[EngineeringRecord, ...]:
        """Items with no local calculation, or one that could not finish."""
        self._resolve_all()
        return tuple(record for _id, record in sorted(self._records.items())
                     if record.status in (Status.NO_CALC, Status.INCOMPLETE))


class _NoEngineering(Mapping[str, EngineeringRecord]):
    """An empty result map that answers every lookup with NO_CALC instead of raising.

    The default for :class:`CheckContext.engineering`, and the fallback ``engineered()``
    uses for a hand-built context. A plain ``{}`` would be the obvious default and is the
    wrong one: a check delegating an item would then raise ``KeyError`` in every unit test
    that constructs its own context, which is a test-harness failure masquerading as a
    check bug. "Nobody registered a calculation for this" is a real state with a real
    record, and it is the honest answer for a context that carries no suite at all.
    """

    def __getitem__(self, key: str) -> EngineeringRecord:
        kind, _, element = key.partition("/")
        return _no_calc(kind, element or key)

    def __contains__(self, key: object) -> bool:
        return False

    def __iter__(self) -> Iterator[str]:
        return iter(())

    def __len__(self) -> int:
        return 0


#: One shared instance — it is stateless.
NO_ENGINEERING = _NoEngineering()


def records_of(ctx: object) -> Mapping[str, EngineeringRecord]:
    """The engineering results on a context, tolerating one that carries none.

    Test fixtures build ``CheckContext``-shaped objects by hand (a ``SimpleNamespace`` with
    four attributes), and demanding they all learn about the engineering suite to exercise
    an unrelated rule would be the framework taxing every caller for a feature they do not
    use. A context with no results, or with a plain dict, reads as NO_CALC.
    """
    results = getattr(ctx, "engineering", None)
    if isinstance(results, EngineeringResults):
        return results
    if results is None or not isinstance(results, Mapping) or not results:
        return NO_ENGINEERING
    return results
