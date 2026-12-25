"""Every ``plans/*`` or ``docs/*`` document a tracked file names is in git.

Studies are not tracked, so a citation to one would be dead in any clone: say what it found
instead of naming its file.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
_CITED = re.compile(r"(?<![\w/-])(?:\.\./)*((?:plans|docs)/[\w./-]+?\.(?:md|pdf))\b")
#: A backlog that describes work not yet done, so it may name files that do not exist.
_UNSCANNED = {"plans/library-cleanup.md"}
#: An example value, not a document; and the private notes, gitignored on purpose.
_PLACEHOLDERS = ("docs/truss-package.pdf", "docs/local-code-notes/")


def test_cited_documents_are_tracked() -> None:
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True)
    if listed.returncode != 0:
        pytest.skip("not a git checkout")
    tracked = set(listed.stdout.split("\0")) - {""}
    missing = []
    for name in sorted(tracked - _UNSCANNED):
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for match in _CITED.finditer(text):
            cited = match[1]
            if cited not in tracked and not cited.startswith(_PLACEHOLDERS):
                missing.append(f"{name}: {cited}")
    assert not missing, "\n".join(missing)
