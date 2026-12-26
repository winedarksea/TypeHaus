"""Which checks read a pipe, duct, raceway or fixture: derived from each check's own code.

``haus check --about`` runs that subset. Nothing lists the checks by hand, so a new one that
reads a run is in it. ``INDIRECT`` holds those that see a run only through framing resolve
built round it; ``test_check_about`` finds a missing one by taking the runs out.
"""

from __future__ import annotations

from functools import cache
from importlib import import_module
from inspect import unwrap
from types import CodeType, FunctionType, ModuleType

#: A collection or class named in a check's code, and the kind of thing it reads.
_KINDS = {
    **dict.fromkeys(("pipe_runs", "PipeRun", "ResolvedPipeRun", "pipe_accessories",
                     "PipeAccessory", "drain_cleanouts", "DrainCleanout", "sleeves",
                     "SleevePenetration", "ResolvedSleeve", "VentRun", "pipe_ref",
                     "linesets", "ResolvedLineset"), "pipe"),
    **dict.fromkeys(("ducts", "DuctRun", "ResolvedDuct", "duct_parts", "duct_supports",
                     "Register", "duct_ref"), "duct"),
    **dict.fromkeys(("conduits", "ConduitRun", "ResolvedConduitRun"), "conduit"),
    **dict.fromkeys(("canvas_objects", "Fixture", "FixtureType", "fixture_class"), "fixture"),
}
KINDS = frozenset(_KINDS.values())

_ANY_RUN = frozenset({"pipe", "duct", "conduit"})
INDIRECT: dict[str, frozenset[str]] = {
    # floor_blocking boxes and frames round a run; penetrations and drawn bodies follow one
    **dict.fromkeys((
        "structural.bearing_block_seat", "structural.member_interference",
        "mep.run_through_blocking", "code.fireblock_chase", "integrity.member_profile_parses",
        "advisory.trim_device_clash", "integrity.cladding_trim_coverage"), _ANY_RUN),
    # boxes and labels derived from the raceways that reach a device
    **dict.fromkeys(("electrical.box_fill", "electrical.box_support",
                     "electrical.data_reachability", "electrical.label_inputs"),
                    frozenset({"conduit"})),
    # air terminals, read as placeables
    **dict.fromkeys(("integrity.register_duct_ref", "mep.door_transfer_air",
                     "mep.humid_room_pressure", "integrity.placeable_room_mismatch"),
                    frozenset({"duct", "fixture"})),
}

#: Followed into: rules and the helpers they call. Not the model's or the registry's own
#: definitions, which name every collection there is.
_FOLLOW = ("typehaus.checks", "typehaus.resolve", "typehaus.engineering")
_SKIP = ("typehaus.resolve.model", "typehaus.resolve.pipeline", "typehaus.checks.registry",
         "typehaus.checks._authoring", "typehaus.checks.reads")


def _followed(obj: object) -> bool:
    module = getattr(obj, "__module__", None)
    return isinstance(module, str) and module.startswith(_FOLLOW) and module not in _SKIP


def _names(code: CodeType) -> set[str]:
    """Every global, attribute and imported name in ``code`` and the code nested in it."""
    names = set(code.co_names)
    for const in code.co_consts:
        if isinstance(const, CodeType):
            names |= _names(const)
        elif isinstance(const, str) and const in _KINDS:
            names.add(const)  # getattr(model, "linesets", [])
    return names


@cache
def _direct(fn: FunctionType) -> tuple[frozenset[str], tuple[FunctionType, ...]]:
    """One function's own kinds, and the functions it names. Read off the compiled code: the
    modules are already imported, so this costs a few milliseconds where parsing cost seconds."""
    names = _names(fn.__code__)
    modules = [m for n, v in fn.__globals__.items() if n in names and isinstance(v, ModuleType)
               and (m := v).__name__.startswith(_FOLLOW)]
    modules += [import_module(n) for n in names if n.startswith(_FOLLOW)]  # local imports
    found = [fn.__globals__.get(n) for n in names]
    found += [getattr(m, n, None) for m in modules for n in names]
    refs: list[FunctionType] = []
    while found:
        obj = found.pop()
        if isinstance(obj, dict):
            found += obj.values()
        elif isinstance(obj, tuple | list | set | frozenset):
            found += obj
        elif isinstance(obj, type) and _followed(obj):
            found += [getattr(v, "__func__", getattr(v, "fget", v)) for v in vars(obj).values()
                      if not isinstance(v, type)]
        elif callable(obj) and isinstance(plain := unwrap(obj), FunctionType) and _followed(plain):
            refs.append(plain)
    return frozenset(_KINDS[n] for n in names if n in _KINDS), tuple(refs)


@cache
def kinds_read(fn: FunctionType) -> frozenset[str]:
    """Every kind ``fn`` or anything it calls reads."""
    kinds: set[str] = set()
    seen: set[FunctionType] = set()
    stack = [unwrap(fn)]
    while stack:
        at = stack.pop()
        if at in seen:
            continue
        seen.add(at)
        own, refs = _direct(at)
        kinds |= own
        stack.extend(refs)
    return frozenset(kinds)


def checks_about(checks: list, kinds: frozenset[str]) -> tuple[str, ...]:
    """The ids, of ``registered()`` pairs, that can speak about any of ``kinds``."""
    return tuple(
        check_id for check_id, fn in checks
        if kinds & (kinds_read(fn) | INDIRECT.get(check_id, frozenset())))
