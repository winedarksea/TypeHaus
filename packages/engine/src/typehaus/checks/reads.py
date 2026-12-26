"""Which checks read a pipe, duct, raceway or fixture: derived from each check's own source.

``haus check --about`` runs that subset. Nothing lists the checks by hand, so a new one that
reads a run is in it. ``INDIRECT`` holds those that see a run only through framing resolve
built round it; ``test_check_about`` finds a missing one by taking the runs out.
"""

from __future__ import annotations

import ast
from functools import cache
from importlib.util import find_spec
from pathlib import Path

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

#: Followed into: rules and the resolve helpers they call. Not the model's or the registry's
#: own definitions, which name every collection there is.
_FOLLOW = ("typehaus.checks", "typehaus.resolve", "typehaus.engineering")
_SKIP = ("typehaus.resolve.model", "typehaus.resolve.pipeline", "typehaus.checks.registry",
         "typehaus.checks._authoring", "typehaus.checks.reads")


@cache
def _module(name: str) -> tuple[dict[str, ast.AST], dict[str, tuple[str, str]]]:
    """``(top-level definitions, typehaus imports)`` of a module; empty where unreadable."""
    spec = find_spec(name)
    if spec is None or not spec.origin or not spec.origin.endswith(".py"):
        return {}, {}
    tree = ast.parse(Path(spec.origin).read_text(encoding="utf-8"))
    defs: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            defs[node.name] = node
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            defs.update({t.id: node for t in targets if isinstance(t, ast.Name)})
    imports = {alias.asname or alias.name: (node.module, alias.name)
               for node in ast.walk(tree)
               if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("typehaus")
               for alias in node.names}
    return defs, imports


@cache
def _direct(module: str, name: str) -> tuple[frozenset[str], tuple[tuple[str, str], ...]]:
    """One definition's own kinds, and the definitions it names."""
    defs, imports = _module(module)
    if name not in defs:
        return frozenset(), ((imports[name],) if name in imports else ())
    kinds: set[str] = set()
    refs: list[tuple[str, str]] = []
    stack = [defs[name]]
    while stack:
        node = stack.pop()
        word = node.attr if isinstance(node, ast.Attribute) else (
            node.id if isinstance(node, ast.Name) else None)
        if word in _KINDS:
            kinds.add(_KINDS[word])
        if isinstance(node, ast.Name):
            if node.id in defs:
                refs.append((module, node.id))
            elif node.id in imports and imports[node.id][0].startswith(_FOLLOW):
                refs.append(imports[node.id])
        for field, value in ast.iter_fields(node):
            if field not in ("annotation", "returns", "decorator_list"):
                stack.extend(v for v in (value if isinstance(value, list) else [value])
                             if isinstance(v, ast.AST))
    return frozenset(kinds), tuple(refs)


@cache
def kinds_read(module: str, name: str) -> frozenset[str]:
    """Every kind ``module.name`` or anything it calls reads."""
    kinds: set[str] = set()
    seen: set[tuple[str, str]] = set()
    stack = [(module, name)]
    while stack:
        at = stack.pop()
        if at in seen or at[0] in _SKIP:
            continue
        seen.add(at)
        own, refs = _direct(*at)
        kinds |= own
        stack.extend(refs)
    return frozenset(kinds)


def checks_about(checks: list, kinds: frozenset[str]) -> tuple[str, ...]:
    """The ids, of ``registered()`` pairs, that can speak about any of ``kinds``."""
    return tuple(
        check_id for check_id, fn in checks
        if kinds & (kinds_read(fn.__module__, fn.__name__) | INDIRECT.get(check_id, frozenset())))
