"""``haus print --packet``: which crews, and the line each packet leaves in the manifest."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import date
from pathlib import Path
from typing import Any

import typer

from typehaus.cli._shared import console
from typehaus.cli.print_summary import print_issues

ALL = "all"
FOLDER = "packets"
MANIFEST = "manifest.json"


def check_packet_name(name: str, directory: Path) -> None:
    """Exit 2 on a name that is no crew here and no trade left to itself, before any work."""
    from typehaus.emit.trades import TRADES
    from typehaus.takeoff.task_state import load_tasks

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
                     issue: str, sealed: bool, content_hash: str) -> None:
    """Draw ``name``'s packet, or every crew's, and enter each in ``out/packets``' manifest."""
    from typehaus._meta import engine_version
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
        crews = crews_for(packages, load_tasks(directory).crews)
        if name != ALL and name not in crews:
            console.print(f"[red]nothing in this house is {name!r} work; one of "
                          f"{', '.join(crews)}[/red]", soft_wrap=True)
            raise typer.Exit(2)
        chosen = list(crews.values()) if name == ALL else [crews[name]]
        folder = directory / "out" / FOLDER
        set_id = issue_id(content_hash, index)
        with set_issue_id(set_id):
            written = write_packets(model, index, chosen, packages, folder,
                                    suffix=PAPER_SUFFIX[paper], preferences=preferences,
                                    profile=profile, checklist=checklist, paper=size,
                                    house_dir=directory)
    issues = worst_first(found)
    rows = [{**sheet_manifest(packet.index, pdf_name=packet.path.name, paper=paper, issue=issue,
                              printed_at=date.today().isoformat(),
                              engine_version=engine_version(), content_hash=content_hash,
                              issue_id=set_id,
                              issues=[i for i in issues if i.sheet in _numbers(packet)]),
             "crew": packet.crew.key, "title": packet.crew.title} for packet in written]
    path = enter(folder / MANIFEST, rows, replacing=paper if name == ALL else None)
    for packet in written:
        console.print(f"wrote {packet.path} ({len(packet.index)} sheets)", soft_wrap=True)
    console.print(f"wrote {path}", soft_wrap=True)
    drawn = set().union(*map(_numbers, written))
    print_issues([found for found in issues if found.sheet in drawn],
                 (entry for packet in written for entry in packet.index), set_id)


def _numbers(packet: Any) -> set[str]:
    return {number for number, _title in packet.index}


def enter(path: Path, rows: list[dict[str, Any]], *, replacing: str | None) -> Path:
    """Put ``rows`` in the manifest by file name; ``replacing`` drops that paper's others."""
    from typehaus.emit.draw.sheet_manifest import write_sheet_manifest

    kept: dict[str, Mapping[str, Any]] = {}
    if path.is_file():
        try:
            kept = {row["pdf"]: row for row in json.loads(path.read_text("utf-8"))["packets"]
                    if row["paper"] != replacing}
        except (ValueError, KeyError, TypeError):
            kept = {}
    kept.update({row["pdf"]: row for row in rows})
    return write_sheet_manifest(path, {"packets": [kept[pdf] for pdf in sorted(kept)]})
