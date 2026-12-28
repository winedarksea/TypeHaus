"""``--variant`` on ``haus check`` / ``haus render``."""

from __future__ import annotations

from typer.testing import CliRunner

from typehaus.cli.app import app
from typehaus.cli.variant_option import load_selected, out_dir


def test_variant_loads_its_overrides_and_writes_aside(starter_dir):
    plan = load_selected(starter_dir, "zip-plain").plan
    walls = {getattr(e, "assembly", None) for e in plan.all_elements()}
    assert "HOUSE_WALL_2X6_ZIP_VINYL" in walls and "HOUSE_WALL_2X6_ISS_VINYL" not in walls
    assert out_dir(starter_dir, "zip-plain") == starter_dir / "out" / "variants" / "zip-plain"
    assert out_dir(starter_dir, None) == starter_dir / "out"


def test_unknown_variant_is_one_line_and_exit_2(starter_dir):
    for command in ("check", "render"):
        result = CliRunner().invoke(app, [command, str(starter_dir), "--variant", "nope"])
        assert result.exit_code == 2
        assert "no variant named 'nope'" in result.output
