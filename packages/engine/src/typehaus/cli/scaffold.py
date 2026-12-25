"""``haus new`` scaffolder.

Copies a shipped house as the starting point rather than writing one out of inline string
constants: ``houses/starter`` by default (a small, immediately-buildable two-storey house),
``houses/empty`` (one storey, no walls) with ``--template empty``, or ``houses/catlin``
with ``--template catlin``.
"""

from __future__ import annotations

import json
import re
import shutil
import uuid
from pathlib import Path


class ScaffoldError(ValueError):
    """The template is unknown or out of reach, or the directory already holds something."""


TEMPLATES = ("starter", "empty", "catlin")
DEFAULT_NAME = "My House"
SKILLS = Path(".claude", "skills")


def scaffold_house(directory: Path, name: str, template: str = "starter") -> list[Path]:
    """Scaffold a new house by copying ``houses/<template>`` (#22)."""
    directory = directory.resolve()
    if template not in TEMPLATES:
        raise ScaffoldError(f"unknown template {template!r} ({' | '.join(TEMPLATES)})")
    if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
        raise ScaffoldError(f"{directory} exists and is not an empty directory")
    source = _find_template(directory, template)
    if source is None:
        raise ScaffoldError(
            f"no houses/{template} found near {directory} or {Path.cwd()} — "
            "run `haus new` inside a checkout that ships the template houses"
        )
    # The starter's agent skills are the general ones, so every template takes them.
    skills = (_find_template(directory, "starter") or source) / SKILLS
    return _copy_template(source, directory, name) + _copy_tree(skills, directory / SKILLS)


def _find_template(start: Path, template: str) -> Path | None:
    """Walk up from the new house dir (then cwd) to find ``houses/<template>``.

    Walk-up discovery that must not assume the engine
    is running out of the monorepo.
    """
    for base in (start, Path.cwd()):
        for parent in (base, *base.parents):
            candidate = parent / "houses" / template
            if (candidate / "plan" / "manifest.py").is_file():
                return candidate
    # Installed from a wheel there is no checkout to walk up: the default template ships
    # inside the package (see ``hatch_build.py``).
    packaged = Path(__file__).resolve().parent.parent / "templates" / template
    if (packaged / "plan" / "manifest.py").is_file():
        return packaged
    return None


def _copy_tree(source: Path, dest: Path) -> list[Path]:
    """Copy a directory if the template has it, and list the files written."""
    if not source.is_dir():
        return []
    shutil.copytree(source, dest, dirs_exist_ok=True,
                    # A retired design's engine oracle notes stay with the tests.
                    ignore=shutil.ignore_patterns("__pycache__", "cape_*.md"))
    return sorted(p for p in dest.rglob("*") if p.is_file())


def _without_staged_checks(text: str) -> str:
    """Drop ``[checks.staged]`` and the comment over it.

    Its reasons are the template's own equipment and paperwork; a new house gives its own.
    """
    return re.sub(r"(?:^#.*\n)*^\[checks\.staged\]\n(?:.+\n)*\n?", "", text, flags=re.M)


def _copy_template(source: Path, directory: Path, name: str) -> list[Path]:
    """Copy the template's plan source verbatim, minting a fresh project uuid + name.

    Element uids are kept: GlobalIds derive from (project_uuid, uid), so a fresh
    project uuid is what makes the copy a distinct project.
    """
    directory.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for rel in ("plan", "params", "notes", "guide"):
        written += _copy_tree(source / rel, directory / rel)
    for rel in ("brief.md", "preferences.toml", "jurisdiction.toml", "variants.toml",
                "CLAUDE.md"):
        src = source / rel
        if src.is_file():
            dest = directory / rel
            shutil.copyfile(src, dest)
            written.append(dest)
    preferences = directory / "preferences.toml"
    if preferences.is_file():
        preferences.write_text(_without_staged_checks(preferences.read_text()))
    manifest = directory / "plan" / "manifest.py"
    text = manifest.read_text()
    text = re.sub(r'PROJECT_UUID = uuid\.UUID\("[0-9a-fA-F-]+"\)',
                  f'PROJECT_UUID = uuid.UUID("{uuid.uuid4()}")', text)
    # The Project's name and its Building's, never another ``Building``'s in a compound house.
    #
    # Both halves of this are load-bearing now that ``POST /project/new`` reaches it from
    # the editor rather than only an argv. ``json.dumps`` writes the name as an escaped
    # literal, so a quote or a newline in it cannot close the string and append statements
    # to a manifest that is *executed* the next time the house is served — and the
    # replacement is a function, so a name holding ``\1`` or ``\g`` is written verbatim
    # instead of being read as a backreference into the pattern.
    literal = json.dumps(name or DEFAULT_NAME)
    text = re.sub(r'((?:_project = Project|building=Building)\(\s*name=)"[^"]*"',
                  lambda match: match[1] + literal, text)
    manifest.write_text(text)
    return written
