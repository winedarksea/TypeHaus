"""The schedules of several plans that share a sheet, as one list.

Marks restart on each plan, so every row says whose it is: tables with one title and one set
of columns become a table led by a ``PLAN`` column, and numbered notes keep a block a plan.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from typehaus.emit.draw.schedule_block import NoteBlock, ScheduleBlock, ScheduleTable


def short_names(titles: Sequence[str]) -> list[str]:
    """``Basement`` and ``Attic`` of "Basement braced wall plan", "Attic braced wall plan"."""
    words = [title.split() for title in titles]
    same = 0
    while all(len(w) > same + 1 for w in words) and len({w[-1 - same] for w in words}) == 1:
        same += 1
    short = [" ".join(w[:len(w) - same]) for w in words]
    return short if len(set(short)) == len(short) else list(titles)


def together(plans: Sequence[tuple[str, Sequence[ScheduleBlock]]]) -> list[ScheduleBlock]:
    """``(view title, its blocks)`` of each plan, joined."""
    if len(plans) < 2:
        return [block for _title, blocks in plans for block in blocks]
    names = short_names([title for title, _blocks in plans])
    groups: dict[tuple, list[tuple[str, ScheduleBlock]]] = {}
    for name, (_title, blocks) in zip(names, plans, strict=True):
        for block in blocks:
            groups.setdefault(_kind(block), []).append((name, block))
    return [joined for found in _in_order(plans, groups) for joined in _joined(found)]


def _kind(block: ScheduleBlock) -> tuple:
    if isinstance(block, ScheduleTable):
        return block.title, block.columns
    return block.title, getattr(block, "numbered", None)


def _in_order(plans, groups: dict[tuple, list]) -> list[list[tuple[str, ScheduleBlock]]]:
    """The groups in the order of the plan with most blocks, then what it has none of."""
    most = max((blocks for _title, blocks in plans), key=len)
    first = [kind for kind in dict.fromkeys(map(_kind, most))]
    return [groups[kind] for kind in dict.fromkeys((*first, *groups))]


def _joined(found: list[tuple[str, ScheduleBlock]]) -> list[ScheduleBlock]:
    blocks = [block for _name, block in found]
    if all(block == blocks[0] for block in blocks) and len(blocks) > 1 \
            and isinstance(blocks[0], NoteBlock):
        return [blocks[0]]
    if all(isinstance(block, NoteBlock) and not block.numbered for block in blocks):
        lines = dict.fromkeys(line for block in blocks for line in block.notes)
        return [replace(blocks[0], notes=tuple(lines))]
    if all(isinstance(block, ScheduleTable) for block in blocks):
        rows = tuple(row if isinstance(row, str) else (name, *row)
                     for name, block in found for row in block.rows)
        notes = tuple(dict.fromkeys(note for block in blocks for note in block.notes))
        return [ScheduleTable(blocks[0].title, ("PLAN", *blocks[0].columns), rows, notes)]
    return [replace(block, title=f"{block.title}, {name.upper()}") for name, block in found]
