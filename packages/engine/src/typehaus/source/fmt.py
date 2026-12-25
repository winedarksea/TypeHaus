"""``haus fmt`` — merge-friendly canonical style + missing-uid auto-fix.

M2 scope (WP2.2): assign a fresh ``uid=`` to every element constructor call that lacks one
or leaves it ``""``, preserving all other formatting and comments by construction. The fuller
canonical normalizer (one declaration per statement, stable ordering) builds on this same CST
pass.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import libcst as cst

from typehaus.findings import HouseInputError
from typehaus.model.ids import new_uid
from typehaus.model.registry import is_registered_element
from typehaus.source.load_errors import source_syntax_finding
from typehaus.source.loader import editable_files


@dataclass
class FmtResult:
    source: str
    uids_added: int


def _is_blank(value: cst.BaseExpression) -> bool:
    return isinstance(value, cst.SimpleString) and value.evaluated_value == ""


class _UidInserter(cst.CSTTransformer):
    def __init__(self) -> None:
        self.added = 0

    def leave_Call(self, original: cst.Call, updated: cst.Call) -> cst.BaseExpression:
        if not (isinstance(original.func, cst.Name)
                and is_registered_element(original.func.value)):
            return updated
        uid_at = next((i for i, a in enumerate(updated.args)
                       if a.keyword is not None and a.keyword.value == "uid"), None)
        if uid_at is not None and not _is_blank(updated.args[uid_at].value):
            return updated
        self.added += 1
        if uid_at is not None:
            args = list(updated.args)
            args[uid_at] = args[uid_at].with_changes(
                value=cst.SimpleString(f'"{new_uid()}"'))
            return updated.with_changes(args=args)
        uid_arg = cst.Arg(
            keyword=cst.Name("uid"),
            value=cst.SimpleString(f'"{new_uid()}"'),
            equal=cst.AssignEqual(
                whitespace_before=cst.SimpleWhitespace(""),
                whitespace_after=cst.SimpleWhitespace(""),
            ),
            comma=cst.Comma(whitespace_after=cst.SimpleWhitespace(" ")),
        )
        return updated.with_changes(args=[uid_arg, *updated.args])


def fmt_source(source: str) -> FmtResult:
    """Return ``source`` with a fresh uid on every element call that lacks one."""
    module = cst.parse_module(source)
    inserter = _UidInserter()
    module = module.visit(inserter)
    return FmtResult(source=module.code, uids_added=inserter.added)


def fmt_house(house_dir: Path) -> dict[str, int]:
    """Format every editable file in place; return {relpath: uids_added}. A file that does not
    parse is a :class:`HouseInputError` in the loader's words, and no file is written."""
    results: dict[str, FmtResult] = {}
    for path in editable_files(house_dir):
        rel, source = path.relative_to(house_dir).as_posix(), path.read_text()
        try:
            results[rel] = fmt_source(source)
        except cst.ParserSyntaxError as exc:
            finding = source_syntax_finding(rel, source, exc.raw_line, exc.message)
            raise HouseInputError(finding.render()) from exc
    for rel, result in results.items():
        if result.uids_added:
            (house_dir / rel).write_text(result.source)
    return {rel: result.uids_added for rel, result in results.items()}
