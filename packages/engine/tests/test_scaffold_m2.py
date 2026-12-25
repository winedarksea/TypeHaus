"""WP2.12/WP3.1 — `haus new` scaffolds a buildable house by copying a shipped one (#22).

`haus new` copies ``houses/starter`` (default) or ``houses/catlin``, so a scaffolded house
is by construction one the test suite already builds.
"""

from __future__ import annotations

import ast
import filecmp
from pathlib import Path

import pytest

from typehaus.cli.scaffold import scaffold_house
from typehaus.resolve import resolve
from typehaus.source import load_plan
from _helpers import STARTER



def test_default_scaffold_is_the_starter_house_verbatim(tmp_path: Path):
    """No drift is possible, because the scaffold *is* the starter source (bar the minted
    project identity)."""
    house = tmp_path / "copy"
    scaffold_house(house, "My House")
    for source in sorted(STARTER.joinpath("plan").rglob("*.py")):
        if "__pycache__" in source.parts:
            continue
        rel = source.relative_to(STARTER)
        copied = house / rel
        assert copied.is_file(), rel
        if rel.name == "manifest.py":
            continue  # the project uuid is deliberately re-minted
        assert filecmp.cmp(source, copied, shallow=False), rel
    assert (house / "variants.toml").is_file()


@pytest.mark.parametrize("template", ["starter", "empty", "catlin"])
def test_every_template_brings_the_general_agent_skills(tmp_path: Path, template: str):
    created = scaffold_house(tmp_path / "h", "H", template=template)
    skills = tmp_path / "h" / ".claude" / "skills"
    assert sorted(p.name for p in skills.iterdir()) == ["add-room", "import-review"]
    assert skills / "add-room" / "SKILL.md" in created


def test_scaffolded_elements_all_have_uids(tmp_path: Path):
    house = tmp_path / "uids"
    scaffold_house(house, "Uids")
    from typehaus.source import lint_only

    missing = [f for f in lint_only(house) if f.check_id == "dialect.missing_uid"]
    assert missing == []


def test_catlin_template_copies_the_real_house(tmp_path: Path):
    """#22: `--template catlin` still yields the reference house, with a fresh uuid."""
    house = tmp_path / "newdefault"
    created = scaffold_house(house, "New Default", template="catlin")
    assert (house / "params" / "sunken_garden.py").is_file()
    assert (house / "guide" / "court.md").is_file()  # the guide its CLAUDE.md points at
    manifest = (house / "plan" / "manifest.py").read_text()
    assert manifest.count('name="New Default"') == 2 and "Catlin House" not in manifest
    assert 'name="House", kind="dwelling"' in manifest  # its other Buildings keep their names
    assert "c471a000-93b5-4e6e-8f5a-000000000002" not in manifest  # fresh uuid
    result = load_plan(house)
    assert result.ok, [f.message for f in result.findings if f.severity.value == "error"]
    model, _ = resolve(result.plan)
    assert len(model.walls) > 40  # the real house, not the starter box
    assert created


def test_a_fresh_project_uuid_is_minted_per_scaffold(tmp_path: Path):
    def uuid_of(house: Path) -> str:
        scaffold_house(house, "Same Name")
        return (house / "plan" / "manifest.py").read_text()

    assert uuid_of(tmp_path / "a") != uuid_of(tmp_path / "b")


def test_an_unknown_template_is_rejected(tmp_path: Path):
    with pytest.raises(ValueError):
        scaffold_house(tmp_path / "nope", "Nope", template="minimal")


def test_scaffolded_house_can_place_furniture(tmp_path: Path):
    """A `haus new` house ships the catalog and a placeables list, so the Place tool lands."""
    from typehaus.server.state import ProjectState

    house = tmp_path / "placing"
    scaffold_house(house, "Placing")
    state = ProjectState.open(house)
    result, _edit = state.apply_macro({"macro": "place_placeable", "storey": "main",
                                       "type_ref": "FURN-ARMCHAIR-35",
                                       "position": [2.0, 2.0]})
    state._flush_writes()
    tag = result.ops[0].tag
    assert tag in (house / "plan" / "placeables.py").read_text()
    reloaded = load_plan(house)
    placed = next(e for e in reloaded.plan.storey_elements("main") if e.tag == tag)
    assert placed.room == "RM-Main"


def test_empty_template_loads_and_accepts_a_room(tmp_path: Path):
    """P2: one blank storey loads clean, and the editor's add flow lands in main.py."""
    from typehaus.server.state import ProjectState

    house = tmp_path / "blank"
    scaffold_house(house, "Blank", template="empty")
    base = load_plan(house)
    assert base.findings == []
    assert [s.tag for s in base.plan.storeys] == ["main"]
    # Nothing drawn: only the library's trim and shingle standards, listed in assemblies.py.
    assert {e.element_kind for e in base.plan.storey_elements("main")} == {
        "TrimStandard", "RoofingStandard"}

    state = ProjectState.open(house)
    state.apply_macro({"macro": "draw_room_rect", "storey": "main", "a": [0.0, 0.0],
                       "b": [6.0, 5.0], "assembly": "HOUSE_WALL_2X6_WITH_ZIPR",
                       "occupancy": "living"})
    state._flush_writes()

    assert "RM-" in (house / "plan" / "storeys" / "main.py").read_text()
    reloaded = load_plan(house)
    assert reloaded.ok, [f.message for f in reloaded.findings if f.severity.value == "error"]
    model, _ = resolve(reloaded.plan)
    assert len(model.walls) == 4 and len(model.rooms) == 1


def test_a_hostile_project_name_cannot_write_code_into_the_manifest(tmp_path: Path):
    """``POST /project/new`` puts the name in a file the loader *executes*.

    A quote closes the string literal, a newline starts a statement, and a backslash escape
    is a regex backreference on the way in. None of the three may survive into
    ``manifest.py`` as anything but characters of the project's own name.
    """
    hostile = 'Ha"\nimport os; os.environ["PWNED"] = "1"\nPROJECT_NAME = "x'
    house = tmp_path / "hostile"
    scaffold_house(house, hostile)
    manifest = (house / "plan" / "manifest.py").read_text()
    # The name may appear as characters inside the literal; what it may not do is become
    # code, so compare the module's own top-level statements against the template's.
    scaffold_house(tmp_path / "plain", "Plain")
    plain = (tmp_path / "plain" / "plan" / "manifest.py").read_text()
    assert ([type(node).__name__ for node in ast.parse(manifest).body]
            == [type(node).__name__ for node in ast.parse(plain).body])
    plan = load_plan(house).plan
    assert plan.project.name == hostile

    house2 = tmp_path / "backref"
    scaffold_house(house2, r"House \1 \g<0>")
    assert load_plan(house2).plan.project.name == r"House \1 \g<0>"

pytestmark = pytest.mark.slow
