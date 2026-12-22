"""One PDF per sheet, named ``A-101 Main floor plan.pdf``, beside the set they come from.

For a building department that takes sheets as separate files whose names must not change
between submissions. A record beside the folder remembers the names the last export used, and
:class:`SplitResult` says which moved and what else is in the folder.
"""

from __future__ import annotations

import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

SPLIT_DIR = "sheets-pdf"
_LONGEST_TITLE = 100
_PLAIN = str.maketrans({"—": "-", "–": "-", "’": "'", "·": "-", "×": "x", "…": "", "°": " deg",
                        "″": " in", '"': " in", "/": "-", "\\": "-", ":": " -", "&": "and"})


@dataclass(frozen=True)
class SplitResult:
    folder: Path
    names: dict[str, str]                       #: sheet number -> file name
    renamed: tuple[tuple[str, str], ...] = ()   #: (previous name, name now), same sheet
    gone: tuple[str, ...] = ()                  #: file names of sheets no longer in the set
    unlisted: tuple[str, ...] = ()              #: in the folder, and not written by this export


def sheet_file_name(number: str, title: str) -> str:
    """Letters, digits, spaces and ``- . , ' ( )`` only: safe on every file system."""
    plain = title.translate(_PLAIN).encode("ascii", "ignore").decode()
    plain = re.sub(r"[^A-Za-z0-9 .,'()+-]", " ", plain)
    plain = re.sub(r"\s+", " ", plain)[:_LONGEST_TITLE].strip(" .-")
    return f"{number} {plain}.pdf" if plain else f"{number}.pdf"


def split_set(path: Path, index: Sequence[tuple[str, str]], folder: Path) -> SplitResult:
    """Write each page of the set at ``path`` to ``folder``.

    Files of the previous export that this one does not write again are removed: only names
    in its own record. Anything else in the folder stays and is ``unlisted``.
    """
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject

    record = folder.with_name(folder.name + ".json")
    before = _read_record(record)
    numbers = [number for number, _ in index]
    if twice := sorted({n for n in numbers if numbers.count(n) > 1}):
        raise ValueError(f"sheet number used twice: {', '.join(twice)}")
    names = {number: sheet_file_name(number, title) for number, title in index}
    folder.mkdir(parents=True, exist_ok=True)
    # Before writing: on a case-blind disk an old name can be the new file.
    for stale in set(before.values()) - set(names.values()):
        (folder / stale).unlink(missing_ok=True)
    reader = PdfReader(path)
    for page, (number, title) in zip(reader.pages, index, strict=True):
        # A link to another sheet cannot leave the file, and would drag its page in.
        page.pop(NameObject("/Annots"), None)
        writer = PdfWriter()
        writer.add_page(page)
        writer.add_metadata({"/Title": f"{number} {title}"})
        with (folder / names[number]).open("wb") as handle:
            writer.write(handle)
    record.write_text(json.dumps(names, indent=2) + "\n", encoding="utf-8")
    return SplitResult(
        folder, names,
        renamed=tuple((before[n], names[n]) for n in names
                      if n in before and before[n] != names[n]),
        gone=tuple(name for n, name in before.items() if n not in names),
        unlisted=tuple(sorted(f.name for f in folder.iterdir()
                              if f.name not in names.values() and f.name[0] != ".")))


def _read_record(record: Path) -> dict[str, str]:
    try:
        names = json.loads(record.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    # A bare file name, or it is not ours to remove.
    return {str(n): f for n, f in names.items()
            if isinstance(f, str) and f == Path(f).name} if isinstance(names, dict) else {}
