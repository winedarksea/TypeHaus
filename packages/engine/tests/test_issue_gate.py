"""A set that lost a dimension a crew sets out from is not issued, and replaces nothing."""

import pytest
import typer

from typehaus.cli.issue_gate import held_name, issue_or_stop, passes
from typehaus.emit.draw.print_report import PrintIssue

LOST = PrintIssue("A-102", "floor.main", "lost", "6'-5 3/8\"", dimension_kind="setout")
HARMLESS = (PrintIssue("A-102", "floor.main", "lost", "PANTRY"),
            PrintIssue("A-102", "floor.main", "moved", "4'-0\"", dimension_kind="opening"))


def test_a_blocked_set_leaves_the_last_issue_alone(tmp_path, capsys) -> None:
    final, held = tmp_path / "permit_set.pdf", held_name(tmp_path / "permit_set.pdf")
    final.write_text("last issue")
    held.write_text("new")
    with pytest.raises(typer.Exit) as stopped:
        issue_or_stop(held, final, [*HARMLESS, LOST])
    assert stopped.value.exit_code == 1
    assert (final.read_text(), held.read_text()) == ("last issue", "new")
    assert "A-102" in capsys.readouterr().out


def test_a_set_that_passes_takes_its_name_and_clears_the_blocked_one(tmp_path) -> None:
    final, drawn = tmp_path / "permit_set.pdf", tmp_path / "drawn.pdf"
    held_name(final).write_text("blocked before")
    drawn.write_text("new")
    assert passes(drawn, final, HARMLESS)
    assert final.read_text() == "new"
    assert not held_name(final).exists() and not drawn.exists()
