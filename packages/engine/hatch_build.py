"""Stage the `haus new` starter template into the build, from either source layout.

`haus new` scaffolds from a template. In a checkout `cli/scaffold._find_template` walks up to
`houses/<template>`; a pip-installed engine has no checkout to walk, so the template has to
ship inside the wheel or `haus new` cannot scaffold anything — which is exactly what 0.1.0a0
did, and why it was unusable.

A plain `force-include` of `../../houses/starter` cannot do this job, because it is resolved
against the project directory and PyPI gets an sdist as well as a wheel. In the monorepo the
template is two levels up; in an extracted sdist it sits beside `pyproject.toml`. A static
path is right in one layout and a hard build failure in the other, so a wheel built from the
published sdist would not match the wheel built from the repo. This hook looks in both.

The same staging serves the sdist, so the two cannot list different parts. A maker's PDF is
left out of both: a template cites it, and it is not ours to publish.

`starter` and `empty`: the catlin reference house is a checkout-only template.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

# Everything a scaffolded house needs: what `cli/scaffold._copy_template` copies, less the
# `params/` neither template has. The plan cites `notes/` throughout.
_TEMPLATE_PARTS = ("plan", "notes", "brief.md", "preferences.toml", "jurisdiction.toml",
                   "variants.toml", "CLAUDE.md", ".claude/skills")
_TEMPLATES = ("starter", "empty")


def _template_root(project_root: Path, template: str = "starter") -> Path:
    """A template house, in the monorepo layout or in an extracted sdist."""
    for candidate in (project_root / ".." / ".." / "houses" / template,
                      project_root / "houses" / template):
        if (candidate / "plan" / "manifest.py").is_file():
            return candidate.resolve()
    raise FileNotFoundError(
        f"no houses/{template} template found beside packages/engine or at the project root; "
        "`haus new` would ship unable to scaffold a house"
    )


class StarterTemplateHook(BuildHookInterface):  # type: ignore[type-arg]
    PLUGIN_NAME = "starter-template"

    def initialize(self, version: str, build_data: dict[str, Any]) -> None:
        forced = build_data.setdefault("force_include", {})
        prefix = "houses" if self.target_name == "sdist" else "typehaus/templates"
        for template in _TEMPLATES:
            root = _template_root(Path(self.root), template)
            for part in _TEMPLATE_PARTS:
                for source in _staged_files(root / part):
                    relative = source.relative_to(root).as_posix()
                    forced[str(source)] = f"{prefix}/{template}/{relative}"


def _staged_files(part: Path) -> list[Path]:
    """The files of one template part that ship; a part the template lacks has none."""
    found = sorted(part.rglob("*")) if part.is_dir() else [part]
    return [p for p in found
            if p.is_file() and p.suffix != ".pdf" and p.name != ".DS_Store"
            and not p.match("cape_*.md")  # a retired design's notes, for the tests alone
            and "__pycache__" not in p.parts]
