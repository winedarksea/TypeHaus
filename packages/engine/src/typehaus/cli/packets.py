"""``haus print --packet``: which crews, and the line each packet leaves in the manifest."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import replace
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import typer

from typehaus.cli._shared import console, house_files
from typehaus.cli.print_summary import print_issues
from typehaus.server.documents_api import SHEET, with_edition

ALL = "all"
FOLDER = "packets"
MANIFEST = "manifest.json"
FIELD = "field"


def check_packet_name(name: str, directory: Path) -> None:
    """Exit 2 on a name that is no crew here and no trade left to itself, before any work."""
    from typehaus.takeoff.task_state import load_tasks
    from typehaus.vocabulary.trades import TRADES

    with house_files():
        authored = load_tasks(directory).crews
    holder = {trade: crew.key for crew in authored.values() for trade in crew.trades}
    if name == ALL or name in authored or (name in TRADES and name not in holder):
        return
    if name in holder:
        console.print(f"[red]{name!r} is part of the crew {holder[name]!r}; "
                      f"use --packet {holder[name]}[/red]", soft_wrap=True)
    else:
        said = f"crews: {', '.join(sorted(authored))}; " if authored else ""
        console.print(f"[red]no crew {name!r} in this house. {said}trades on their own: "
                      f"{', '.join(sorted(TRADES - set(holder)))}; or {ALL}[/red]",
                      soft_wrap=True)
    raise typer.Exit(2)


def write_packet_set(name: str, directory: Path, model: Any, preferences: Any, profile: Any,
                     report: Any, checklist: Any, *, size: tuple[float, float], paper: str,
                     issue: str, sealed: bool, content_hash: str, field: bool = False) -> None:
    """Draw ``name``'s packet, or every crew's, and enter each in ``out/packets``' manifest.
    ``field`` draws the sheets, laid out on ``size``, as 11x17 site pages."""
    from typehaus._meta import engine_version
    from typehaus.cli.issue_gate import held_name, passes, stop
    from typehaus.emit.draw.house_layout import index_of
    from typehaus.emit.draw.issue_status import engineering_line
    from typehaus.emit.draw.packet_writer import write_packets
    from typehaus.emit.draw.paper import PAPER_SUFFIX
    from typehaus.emit.draw.print_report import collect_issues, worst_first
    from typehaus.emit.draw.sheet_manifest import issue_id, sheet_manifest
    from typehaus.emit.draw.sheets import build_sheet_index
    from typehaus.emit.draw.title_block import set_issue_id, set_issue_status
    from typehaus.takeoff.bid_package import build_bid_packages
    from typehaus.takeoff.bom import bill_of_materials
    from typehaus.takeoff.crews import crews_for
    from typehaus.takeoff.task_state import load_tasks

    # The status first: the index lays the cover out, and the cover states it.
    with (set_issue_status(issue, engineering_line(checklist, sealed_print=sealed)),
          collect_issues() as found):
        index = build_sheet_index(model, preferences, profile, paper=size,
                                  house_dir=directory, report=report)
        packages = build_bid_packages(model, bill_of_materials(model),
                                      views=index_of(index, index))
        with house_files():
            authored = load_tasks(directory).crews
        crews = crews_for(packages, authored)
        if name != ALL and name not in crews:
            console.print(f"[red]nothing in this house is {name!r} work; one of "
                          f"{', '.join(crews)}[/red]", soft_wrap=True)
            raise typer.Exit(2)
        chosen = list(crews.values()) if name == ALL else [crews[name]]
        if name == ALL and not authored:
            console.print("[yellow]this house names no crews[/yellow] (\\[crews] in tasks.toml), "
                          f"so each of its {len(crews)} trades gets a packet of its own: "
                          f"{', '.join(crews)}", soft_wrap=True)
        folder = directory / "out" / FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        set_id = issue_id(content_hash, index)
        with set_issue_id(set_id), TemporaryDirectory(dir=folder, prefix=".") as scratch:
            drawn = write_packets(model, index, chosen, packages, Path(scratch),
                                  suffix=PAPER_SUFFIX[paper], preferences=preferences,
                                  profile=profile, checklist=checklist, paper=size,
                                  house_dir=directory, field=field)
            issues, edition = worst_first(found), FIELD if field else SHEET
            graded = []
            for packet in drawn:
                final = folder / packet.path.name
                graded.append((replace(packet, path=final),
                               passes(packet.path, final, _of(packet, issues))))
    written = [packet for packet, issued in graded if issued]
    rows = [{**sheet_manifest(packet.index, pdf_name=packet.path.name, paper=paper, issue=issue,
                              printed_at=date.today().isoformat(),
                              engine_version=engine_version(), content_hash=content_hash,
                              issue_id=set_id,
                              issues=_of(packet, issues)),
             "crew": packet.crew.key, "title": packet.crew.title, "edition": edition}
            for packet in written]
    path = enter(folder / MANIFEST, rows, replacing=(paper, edition) if name == ALL else None)
    for packet in written:
        console.print(f"wrote {packet.path} ({len(packet.index)} pages)", soft_wrap=True)
    console.print(f"wrote {path}", soft_wrap=True)
    sheets = set().union(*(_numbers(packet) for packet, _issued in graded))
    issues = [found for found in issues if found.sheet in sheets]
    held = [held_name(packet.path) for packet, issued in graded if not issued]
    if held:
        stop(held, issues)
    print_issues(issues, (entry for packet in written for entry in packet.index), set_id)


def _of(packet: Any, issues: Iterable[Any]) -> list[Any]:
    return [found for found in issues if found.sheet in _numbers(packet)]


def _numbers(packet: Any) -> set[str]:
    return {number for number, _title in packet.index}


def enter(path: Path, rows: list[dict[str, Any]], *,
          replacing: tuple[str, str] | None) -> Path:
    """Put ``rows`` in the manifest by file name; ``replacing`` drops the other packets of that
    ``(paper, edition)``."""
    from typehaus.emit.draw.sheet_manifest import write_sheet_manifest

    kept: dict[str, Mapping[str, Any]] = {}
    if path.is_file():
        try:
            old = [with_edition(row) for row in json.loads(path.read_text("utf-8"))["packets"]]
            kept = {row["pdf"]: row for row in old
                    if (row["paper"], row["edition"]) != replacing}
        except (ValueError, KeyError, TypeError):
            kept = {}
    kept.update({row["pdf"]: row for row in rows})
    return write_sheet_manifest(path, {"packets": [kept[pdf] for pdf in sorted(kept)]})
