"""Every leaf package in the engine, and the one file that says so.

Several packages are leaves, each for its own stated reason, and each rule used to live in its
own module: ``routing``/``engineering``/``analytical``, ``schedule``, ``joints``,
``hardware``. Four modules, four copies of the same AST walk, and — because the two
"nothing upstream reaches for me" sweeps each re-parse ``checks``/``resolve``/``takeoff``/
``emit``/``source``/``model`` — the whole source tree parsed twice over. Merged here so it
is parsed once: ``_typehaus_imports`` is cached, and one module is one worker under
``--dist loadfile``, which is what makes the cache reach.

The rules themselves are unchanged, and each keeps the prose that justifies it:

* **``routing`` proposes and never grades.** A search result is not a fact about the
  building, and a ``Finding`` whose verdict moves when a cost weight moves is not a
  finding. So nothing in ``checks/``, ``resolve/``, ``takeoff/`` or ``emit/`` may reach for
  a route, and ``routing`` may not reach back into them.
* **``engineering`` computes and never checks.** Its output is an ``EngineeringRecord`` —
  demand, capacity, ratio, governing limit state, citation — and ``Finding`` has nowhere to
  hold numbers. ``checks/_authoring.engineered()`` is the one bridge.
* **``analytical`` is the graph four readers share.** An import back into ``emit`` — or
  into ``checks``, whose Findings it is deliberately not made of — would be a cycle through
  the one file the IFC SAM, the DXF, the CSV and the PyNite script all read.
* **``schedule`` derives readiness, and readiness is not a fact about the building.** A
  visit is blocked because a ``Finding`` says a wall fails, not because this package decided
  anything about the wall. A verdict that moved when a sub rescheduled would not be a
  verdict.
* **``joints`` locates a fact.** A joint is a connection of some role at some point; a BOM
  row, a ``Finding`` and a marker solid are three readings of that one fact. A locator that
  could see any of them would be tempted to answer differently for each.
* **``vocabulary`` is the words the outputs share.** ``resolve`` stamps a trade and a finish
  key on every part, and the bill and the schedule sort by the same trades. While those
  tables sat in ``emit``, resolving a house loaded every drawing.
* **``hardware`` is products and rules, not buildings.** What a Simpson part *is* — its
  role, its allowable, the report the number was read out of — lived in ``takeoff/`` while
  ``checks/structural``, ``emit/draw``, ``joints/`` and ``schedule/handoff`` already
  imported it: a layering inversion that compiled.

The walk is over the AST rather than over ``sys.modules``: a lazy import inside a function
is still an import, and hiding a dependency behind ``def`` would be exactly the way these
rules get broken by somebody who means well. ``routing/obstacles.py`` imports
``resolve.mep_queries`` inside a function for start-up cost, and
``hardware/catalog.py`` imports ``library.hardware`` inside one to break the catalog/items
cycle — a rule that could not see either would be worth nothing.
"""

from __future__ import annotations

import ast
import pathlib
import subprocess
import sys
from functools import cache
from graphlib import CycleError, TopologicalSorter

import pytest

_SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "typehaus"

#: What each leaf may reach. Everything under ``typehaus`` outside its set is forbidden;
#: third-party and stdlib imports are not this test's business.
#:
#: ``schedule``'s set deliberately omits ``checks``: it reads ``jurisdictions`` (an inspection
#: is *data* on a profile). Reaching the check registry would make a readiness state depend on
#: running the checks, which is how "derived" quietly becomes "computed".
#: ``hardware`` joined ``schedule``'s set when the hardware tables were promoted out of
#: ``takeoff``: ``handoff.py`` was already reading them as ``takeoff.hardware_config``, so
#: this is the same dependency spelled honestly — and a strictly weaker one.
_ALLOWED: dict[str, set[str]] = {
    # Places as data. ``engineering`` only to ask whether a kind has a calculation, which is
    # what makes its permit line gate.
    "jurisdictions": {"findings", "model", "engineering", "jurisdictions"},
    # A house's settings, read by the checks and by every surface that shows a result.
    "preferences": {"findings", "jurisdictions", "preferences"},
    # ``loads`` is a top-level leaf of published design loads, the same class of thing as
    # ``wind``/``wind_tables``: pure data both ``checks`` and ``engineering`` must read, and
    # neither may import the other to get it. Added 2026-09-18, when the deck design load
    # stopped existing in three hand-synchronised copies.
    "analytical": {"model", "resolve", "quantities", "engineering", "wind", "wind_tables",
                   "loads", "findings", "analytical"},
    "routing": {"model", "resolve", "quantities", "vec", "planmath", "routing"},
    # ``veneer_ties`` (2026-11-04) is the same class: IRC Table R703.8.4(1) and the wythe's
    # measured reach, read by ``structural.veneer_cavity_width`` and the ``veneer_anchor`` keys.
    "engineering": {"model", "resolve", "quantities", "wind", "wind_tables", "veneer_ties",
                    "loads", "planmath", "engineering", "findings"},
    "schedule": {"model", "resolve", "quantities", "findings", "takeoff", "emit",
                 "schedule", "vocabulary", "hardware", "jurisdictions"},
    "vocabulary": {"model", "resolve", "vocabulary"},
    "joints": {"model", "resolve", "quantities", "hardware", "planmath", "joints"},
    #: ``library`` for the catalog items, the same split as ``Material`` /
    #: ``library/materials/``; nothing else under ``typehaus``.
    "hardware": {"library", "hardware"},
}

#: Named and excused, with the reason, rather than silently permitted by a loose rule.
#: Every entry is a leaf reaching another leaf — never a package that reaches back — and the
#: "nothing upstream" tests are what keep that true in the other direction.
_EXCUSED: dict[str, set[str]] = {
    # One shape for one idea. ``Oracle`` is a frozen dataclass of three strings, and a
    # second copy of it here would mean the calc package and the router describing "who
    # checked this independently" in two different vocabularies.
    "routing/oracle.py": {"engineering"},
    # ** A PUBLISHED ALLOWABLE HAS ONE HOME AND IT IS `hardware/catalog`. **
    # ``lateral_system`` grades a shear panel's overturning against the uplift its hold-down
    # actually publishes (on catlin the cast-in CBSTQ66Z-SDS2 under each 6x6 chord). Authoring
    # that number on ``ShearPanelSpec`` beside the product name would be two places for one
    # fact, the drift ``hardware/catalog`` exists to stop. ``hardware`` is itself a leaf (``library`` and nothing else), so this is a
    # leaf reaching a leaf — the same shape ``joints`` and ``schedule`` already have, and it
    # cannot become a cycle.
    "engineering/lateral_system.py": {"hardware"},
    # Its other half: the strap line collecting a support line with no member on it is graded
    # against that strap's own published tension (ESR-2105), for the same reason.
    "engineering/lateral_collectors.py": {"hardware"},
    # The same excuse for the same reason: a deck tie grades against the tie part's own
    # published F1/F2, which live in the catalog and nowhere else.
    "engineering/deck_tie.py": {"hardware"},
    # Its basis finds a tension strap by the part's catalog role, the same lookup.
    "engineering/deck_tie_basis.py": {"hardware"},
    # The soil prop's joist bearing reads Fc-perp from the published member grade table.
    "engineering/column_support_stem.py": {"library"},
    # These roof delivery and wood-post checks read the same published connector catalog;
    # a second local copy of a product's allowable would drift after a catalog revision.
    "engineering/diaphragm_delivery.py": {"hardware"},
    "engineering/receiving_wall.py": {"hardware"},
    "engineering/wood_roof_post.py": {"library", "hardware"},
    "engineering/wood_roof_post_joints.py": {"hardware"},
    "engineering/open_front.py": {"hardware"},
    # The canopy band: straps, clips and bases on their published rows; the coil-strap rows
    # (steel + nail capacity) live beside the caps and bases they are read with.
    "engineering/lateral_band.py": {"hardware", "library"},
    # Its slat band: the KBS1Z's F1, the A35Z ties and the SDWS22 wood rows, all published.
    "engineering/lateral_band_slats.py": {"hardware", "library"},
    # And again: the break's thrust reaches the house wall's sill anchors, graded on their
    # published F2 (free body §11d).
    "engineering/thermal_break_house.py": {"hardware"},
    # An edge rim under a stacked jamb pack or beside a band header reads TJ-8000's own rows.
    "engineering/band_header_seats.py": {"library"},
    # ``value_source`` is the dialect printer. A proposal has to be dialect-legal BY
    # CONSTRUCTION — 1-tuple commas, no operators, no frozenset — and a second printer in
    # this package would be a second definition of what the dialect accepts, drifting from
    # the one the loader actually enforces.
    "routing/proposal.py": {"source"},
    # The one plan-frame point-to-segment distance, pure maths kept in a leaf.
    "routing/drive/route_cleanouts.py": {"hardware"},
    "routing/drive/route_roots.py": {"hardware"},
    "schedule/model.py": set(),
    "schedule/inspection_state.py": set(),
    "schedule/milestones.py": set(),
    "schedule/readiness.py": set(),
}

#: Who may NOT reach for a given leaf, and the sentence that says why not.
_UPSTREAM = {
    "routing": (("checks", "resolve", "takeoff", "emit", "source", "model"),
                "only cli/ may import typehaus.routing — a search result is not a Finding"),
    "schedule": (("checks", "resolve", "takeoff", "emit", "source", "model",
                  "routing", "engineering"),
                 "only cli/ and server/ may import typehaus.schedule — a readiness state "
                 "is not a fact about the building"),
    "handover": (("checks", "resolve", "takeoff", "emit", "source", "model",
                  "engineering"),
                 "only cli/ and server/ may import typehaus.handover — it prints what the "
                 "packages below it computed"),
    # Not a leaf either: what a lower package shares with the drawings is ``vocabulary``.
    "emit": (("model", "source", "resolve", "engineering", "pricing"),
             "typehaus.emit prints the resolved model; nothing below it may import it"),
    "edit": (("checks", "resolve", "takeoff", "emit", "source", "model", "engineering",
              "handover", "pricing"),
             "only cli/ and server/ may import typehaus.edit — an edit reads resolved geometry"),
    # Not leaves but the top: whatever a lower package needs of them belongs lower.
    "cli": (("checks", "resolve", "takeoff", "emit", "source", "model", "engineering",
             "handover", "pricing"),
            "only server/ may import typehaus.cli — shared code sits below the commands"),
    "server": (("handover", "pricing"),
               "nothing the server prints with may import typehaus.server"),
    "engineering": (("model", "resolve", "source"),
                    "a calculation reads the resolved model, so nothing below it may read a "
                    "calculation back"),
}

#: Model files that still draw a symbol or read a bearing with ``resolve``'s geometry. Take a
#: row out when its helper moves down; add none.
_MODEL_READS_RESOLVE = {
    "model/bench_parts.py", "model/canvas.py", "model/site.py",
    "model/placeable_symbols/_sheet_metal_plenum.py",
}


@cache
def _typehaus_imports(path: pathlib.Path) -> frozenset[str]:
    """Every ``typehaus.<top>`` a module names, from anywhere in the file.

    Cached, and returning a frozenset so a caller cannot mutate the cached value: the two
    upstream sweeps below walk overlapping trees and were parsing the same files twice.
    """
    tree = ast.parse(path.read_text(), filename=str(path))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            parts = node.module.split(".")
            if parts[0] == "typehaus" and len(parts) > 1:
                found.add(parts[1])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[0] == "typehaus" and len(parts) > 1:
                    found.add(parts[1])
    return frozenset(found)


@pytest.mark.parametrize("package", sorted(_ALLOWED))
def test_the_package_is_a_leaf(package: str) -> None:
    root = _SRC / package
    assert root.is_dir(), f"typehaus.{package} is not a package"
    offences: list[str] = []
    for path in sorted(root.rglob("*.py")):
        allowed = _ALLOWED[package] | _EXCUSED.get(str(path.relative_to(_SRC)), set())
        for top in sorted(_typehaus_imports(path) - allowed):
            offences.append(f"{path.relative_to(_SRC)} imports typehaus.{top}")
    assert not offences, (
        f"typehaus.{package} is a leaf and may import only "
        f"{sorted(_ALLOWED[package])}:\n  " + "\n  ".join(offences))


def test_the_engineering_modules_import_no_ring() -> None:
    """Readers below, calculations above, the registry last (docs/subsystems/engineering.md).

    A ring hides which calculation consumes which: one calculation may read another's records,
    one way. A deferred import inside a function counts. ``engineering/__init__._discover`` loads
    every module through ``importlib`` and so is not an edge here.
    """
    package = "typehaus.engineering"
    root = _SRC / "engineering"
    paths = {".".join((package, *path.relative_to(root).with_suffix("").parts)): path
             for path in root.rglob("*.py")}
    modules = {name.removesuffix(".__init__"): path for name, path in paths.items()}
    graph: dict[str, set[str]] = {}
    for name, path in modules.items():
        reads = graph.setdefault(name, set())
        for node in ast.walk(ast.parse(path.read_text(), filename=str(path))):
            if isinstance(node, ast.ImportFrom) and node.module in modules:
                submodules = {f"{node.module}.{alias.name}" for alias in node.names}
                reads |= submodules & modules.keys()
                if submodules - modules.keys():
                    reads.add(node.module)
            elif isinstance(node, ast.Import):
                reads |= {alias.name for alias in node.names} & modules.keys()
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as ring:
        pytest.fail("engineering imports a ring: " + " <- ".join(ring.args[1]))


def test_the_rebar_layout_is_a_leaf_of_resolve() -> None:
    """``resolve/rebar`` reads the model and resolved records and nothing else (decision #75).

    It sits inside ``resolve`` so the pipeline can run it, but a layout that reached for
    ``takeoff``, ``checks`` or ``engineering`` would make a bar's position depend on a bill
    or a verdict. Only ``pipeline.py`` and ``model.py`` (for the record type) may name it
    from the rest of ``resolve``.
    """
    root = _SRC / "resolve" / "rebar"
    offences = [f"{path.relative_to(_SRC)} imports typehaus.{top}"
                for path in sorted(root.rglob("*.py"))
                for top in sorted(_typehaus_imports(path)
                                      - {"model", "quantities", "resolve", "vec"})]
    assert not offences, "\n  ".join(offences)
    reachers = []
    for path in sorted((_SRC / "resolve").rglob("*.py")):
        if root in path.parents or path.name in ("pipeline.py", "model.py"):
            continue
        if "typehaus.resolve.rebar" in path.read_text():
            reachers.append(str(path.relative_to(_SRC)))
    assert not reachers, reachers


@pytest.mark.parametrize("leaf", sorted(_UPSTREAM))
def test_nothing_upstream_reaches_for_the_leaf(leaf: str) -> None:
    """The other direction, and the more important one.

    A check that consulted a router would be reporting a search result as a fact about the
    building. ``cli/`` is the one place ``checks`` and ``routing`` meet, and it sits above
    both, which is what keeps the leaf rule true rather than merely stated.
    """
    packages, why = _UPSTREAM[leaf]
    offenders: list[str] = []
    for package in packages:
        for path in sorted((_SRC / package).rglob("*.py")):
            # The word is looked for first: parsing every upstream file costs seconds.
            if leaf in path.read_text() and leaf in _typehaus_imports(path):
                offenders.append(str(path.relative_to(_SRC)))
    assert not offenders, f"{why}:\n  " + "\n  ".join(offenders)


def test_loading_a_plan_needs_no_resolve() -> None:
    """``source`` and ``model`` sit below ``resolve``; an edit that needs both is ``edit``'s."""
    found = {str(path.relative_to(_SRC)) for package in ("source", "model")
             for path in (_SRC / package).rglob("*.py")
             if "resolve" in path.read_text() and "resolve" in _typehaus_imports(path)}
    assert found == _MODEL_READS_RESOLVE
