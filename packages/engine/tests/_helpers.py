"""Shared test helpers (→ AGENTS.md §3: factor setup used in 3+ files).

Import these instead of re-deriving them: the catlin path constant alone was duplicated
byte-for-byte in 61 test files, each spelling out its own ``parents[3]`` walk.
"""

from __future__ import annotations

import contextlib
import functools
import hashlib
import shutil
import tempfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
HOUSES = REPO_ROOT / "houses"
STARTER = HOUSES / "starter"
CATLIN = HOUSES / "catlin"
#: One storey on a slab, no ``[print]`` table: a third house, and what a bare print does.
BUNGALOW = Path(__file__).parent / "fixtures" / "houses" / "bungalow"

# A house sandbox needs the authored plan, never the build output. ``houses/catlin`` is 65 MB of
# which ``out/`` is 64 MB (renders, glb, ifc, model.json), so an unfiltered copy costs seconds and
# the suite builds 25 sandboxes. ``out/`` is gitignored, so CI never had it and never paid this —
# it was a purely local tax, and the handful of sites that already passed an ignore list ran an
# order of magnitude faster than the ones that did not.
HOUSE_IGNORE = shutil.ignore_patterns("out", "__pycache__", ".claude", ".DS_Store", ".git")


#: Every ``FramedMember`` category ``framing/solver.py::frame_wall`` emits from a wall's
#: STRUCTURE layer. It is the member-side witness for "this wall framed rather than poured",
#: and the partition the two wall-structure BOM sections make (→ takeoff/wall_structure.py).
#:
#: Not just ``"stud"``: a wall short enough to be almost entirely rough-opening frames a
#: jamb pack and no module stud at all, and its spf still reaches the cut list as kings,
#: jacks, cripples, a header and plates.
FRAMED_STRUCTURE_CATEGORIES = frozenset({
    "stud", "plate", "raked_plate", "corner", "king", "jack", "cripple", "header", "sill",
})


def frames_structure(wall) -> bool:
    """Did this wall's STRUCTURE layer resolve to sticks of lumber?"""
    return any(member.category in FRAMED_STRUCTURE_CATEGORIES for member in wall.members)


#: The one file under ``out/`` a sandbox *does* want: the loader's libcst scan cache
#: (``source/loader.py::_CACHE_RELPATH``). Excluding it made every sandbox pay a cold scan —
#: 4.7 s against 0.04 s warm on catlin, and the suite builds 25 sandboxes.
#:
#: Seeding it is safe by construction rather than by convention. Each entry is keyed by its
#: file's own content SHA and the whole file is discarded unless its header matches the
#: current engine identity (version + a hash of ``dialect.py``/``provenance.py``), so a
#: sandbox that edits a plan file simply misses on that file and rescans it. A stale entry
#: cannot be served. Absent at the source (a fresh checkout that has never built), the
#: sandbox just starts cold as before.
_SCAN_CACHE_RELPATH = Path("out") / ".scan-cache.json"


@contextlib.contextmanager
def one_worker_at_a_time(name: str):
    """Serialise a step across xdist workers of this checkout. No lock on Windows."""
    try:
        import fcntl
    except ImportError:
        yield
        return
    checkout = hashlib.sha256(str(REPO_ROOT).encode()).hexdigest()[:12]
    with (Path(tempfile.gettempdir()) / f"typehaus-{checkout}-{name}.lock").open("w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        yield


@functools.cache
def _warm_scan_cache(house: Path) -> None:
    """Load ``house`` so its scan cache matches this engine: ~80 CPU-s once after an engine
    edit, 1 s otherwise, against 80 in every sandbox copied from a stale one."""
    from typehaus.source import load_plan

    with one_worker_at_a_time(f"{house.name}-source-scan"):
        load_plan(house)


def copy_house(src: Path, dst: Path) -> Path:
    """Copy an authored house into a sandbox, leaving build output behind.

    Carries the loader's scan cache across — see :data:`_SCAN_CACHE_RELPATH` for why that is
    safe — because a cold libcst scan is the dominant cost of every sandboxed test.
    """
    if src.parent == HOUSES:
        _warm_scan_cache(src)
    shutil.copytree(src, dst, ignore=HOUSE_IGNORE)
    cache = src / _SCAN_CACHE_RELPATH
    if cache.is_file():
        (dst / _SCAN_CACHE_RELPATH).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cache, dst / _SCAN_CACHE_RELPATH)
    return dst


def check_context(plan=None, model=None, *, preferences=None, profile="mn-2020",
                  resolve_findings=None):
    """A ``CheckContext`` from a plan, a model, or both.

    Ten test modules hand-rolled this, and the bodies differed only in which profile they
    named and whether they resolved for you — which meant the "did resolve emit errors?"
    assertion was present in some and absent in others, so a test could quietly be
    checking a broken model.

    Pass a ``plan`` and it resolves (asserting no ERROR findings) and threads the findings
    through as ``resolve_findings`` — several checks read them. Pass a ``model`` and it
    takes ``model.plan``. ``profile`` accepts a jurisdiction name, ``None`` for the
    profile-independent checks, or an already-resolved profile object.
    """
    from typehaus.checks.registry import CheckContext, Preferences
    from typehaus.jurisdictions import get_profile
    from typehaus.resolve import resolve

    if plan is None:
        assert model is not None, "check_context needs a plan or a model"
        plan = model.plan
    if model is None:
        model, findings = resolve(plan)
        errors = [f for f in findings if f.severity.value == "error"]
        assert not errors, [f.message for f in errors]
        if resolve_findings is None:
            resolve_findings = list(findings)
    return CheckContext(
        plan=plan, model=model,
        preferences=preferences if preferences is not None else Preferences(),
        profile=get_profile(profile) if isinstance(profile, str) else profile,
        resolve_findings=list(resolve_findings or ()),
    )



def catlin_params(*names: str):
    """Import ``houses/catlin/params/<name>`` modules for a test to read.

    A bare ``from params import x`` reads whichever house the worker loaded LAST: the loader
    purges ``plan``/``params`` on every load, so after a starter load the cached ``plan``
    is starter's and catlin's ``params`` cannot import. This purges and re-imports the way
    ``source/loader.py`` does, under its lock. One name returns the module, several a tuple.
    """
    import importlib
    import sys

    from typehaus.source import loader

    with loader._IMPORT_LOCK:
        for mod in [m for m in sys.modules if m in ("plan", "params")
                    or m.startswith(("plan.", "params."))]:
            del sys.modules[mod]
        loader._alias_library()
        sys.path.insert(0, str(CATLIN))
        try:
            mods = tuple(importlib.import_module(f"params.{n}") for n in names)
        finally:
            sys.path.remove(str(CATLIN))
    return mods[0] if len(mods) == 1 else mods


#: The one line `tests/test_catlin_east_post_variants.py` rewrites (`params/north_entry_frame.py`).
EAST_POST_SWITCH = Path("params") / "north_entry_frame.py"


def east_variant_house(dst: Path, variant: str) -> Path:
    """A sandbox copy of catlin with ``EAST_POST_SYSTEM`` set to ``variant``.

    Refuses a copy whose switch line is not exactly where the house says it is, so a renamed
    constant cannot silently leave every variant test grading the default.
    """
    house = copy_house(CATLIN, dst)
    path = house / EAST_POST_SWITCH
    text = path.read_text(encoding="utf-8")
    line = next((ln for ln in text.splitlines() if ln.startswith("EAST_POST_SYSTEM = ")), None)
    assert line is not None, "params/north_entry_frame.py lost its EAST_POST_SYSTEM line"
    path.write_text(text.replace(line, f'EAST_POST_SYSTEM = "{variant}"', 1), encoding="utf-8")
    return house


def court_face_brick_plan(house: Path = CATLIN):
    """The plan of ``house`` (catlin or a sandbox copy) as variant ``court-face-brick``."""
    from typehaus.diff.compare import variant_plan
    from typehaus.diff.variants import find_variant, load_variants

    return variant_plan(find_variant(load_variants(house), "court-face-brick").selection(house))


def solar_battery_plan(house: Path = CATLIN):
    """The plan of ``house`` (catlin or a sandbox copy) as variant ``solar-battery``."""
    from typehaus.diff.compare import variant_plan
    from typehaus.diff.variants import find_variant, load_variants

    return variant_plan(find_variant(load_variants(house), "solar-battery").selection(house))


def assert_wire_mesh(wire, positions, triangles) -> None:
    """A model.json mesh (→ server/model_json_mesh.py) is the engine mesh, to its quantum."""
    from typehaus.server.model_json_mesh import decode_mesh

    decoded = decode_mesh(wire)
    assert decoded["triangles"] == [tuple(t) for t in triangles]
    assert len(decoded["positions"]) == len(positions)
    half = wire["quantum"] / 2 + 1e-12
    for got, want in zip(decoded["positions"], positions, strict=True):
        assert all(abs(g - w) <= half for g, w in zip(got, want, strict=True)), (got, want)



@functools.cache
def catlin_engineering_load():
    """``load_engineering(catlin)``, once per worker. Read-only: replace, never edit."""
    from typehaus.cli.engineering_load import load_engineering

    return load_engineering(CATLIN)


def findings_of(model, check_id: str) -> list:
    """One registered check's own findings on a resolved model."""
    from typehaus.checks import run_from_model

    report = run_from_model(model, [], only=check_id)
    return [f for f in report.findings if f.check_id == check_id]


def ifc_members(f, system) -> list:
    """The elements grouped into one ``IfcDistributionSystem``."""
    return [member for rel in f.by_type("IfcRelAssignsToGroup")
            if rel.RelatingGroup == system
            for member in rel.RelatedObjects]


def assert_closed_parts(parts) -> None:
    """Every meshed part is a closed solid with outward normals."""
    import trimesh

    for part in parts:
        if "mesh" not in part:
            continue
        mesh = trimesh.Trimesh(vertices=part["mesh"]["positions"],
                               faces=part["mesh"]["triangles"])
        assert mesh.is_watertight
        assert mesh.is_winding_consistent
        assert mesh.volume > 0


def fail_identities(report) -> set[tuple[str, tuple[str, ...]]]:
    """``(check_id, sorted subjects)`` of every FAIL, the key for "no new FAILs"."""
    from typehaus.findings import Result

    return {(f.check_id, tuple(sorted(f.element_tags or ())))
            for f in report.findings if f.result is Result.FAIL}


@contextlib.contextmanager
def serve(house: Path):
    """A ``TestClient`` on the app serving ``house``."""
    testclient = pytest.importorskip("fastapi.testclient")
    from typehaus.server.app import create_app

    with testclient.TestClient(create_app(house)) as client:
        yield client


def failed_findings(findings) -> list:
    from typehaus.findings import Result

    return [f for f in findings if f.result is Result.FAIL]


def recommendations(findings) -> list:
    from typehaus.findings import Result

    return [f for f in findings if f.result is Result.ADVISORY]


def one_finding(plan, check_id: str):
    """Resolve ``plan`` and return the single finding ``check_id`` makes on it."""
    from typehaus.checks import run_from_model
    from typehaus.resolve import resolve

    model, resolve_findings = resolve(plan)
    matched = [f for f in run_from_model(model, resolve_findings, only=check_id).findings
               if f.check_id == check_id]
    assert len(matched) == 1, [f.message for f in matched]
    return matched[0]


def work_item(trade, storey="building", rows=(("concrete", "footing"),),
              tags=("FT-B-E2",), depends_on=()):
    """A takeoff ``WorkItem`` with no estimate, for schedule tests."""
    from typehaus.pricing.cost_model import ZERO
    from typehaus.takeoff.tasks import WorkItem

    return WorkItem(id=f"id/{trade}/{storey}", slug=f"task/{trade}/{storey}", trade=trade,
                    storey=storey, cost_code="", rows=tuple(rows),
                    element_tags=tuple(tags), estimate=ZERO, depends_on=tuple(depends_on))
