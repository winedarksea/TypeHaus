"""Pure helpers behind the two deliverable folders — ``haus calcs`` and ``haus handoff``.

Both write a *regenerated* tree, not a maintained one, so both need the same two things: a
manifest a reviewer can check a file against, and a prune that makes the folder say what
the model says. A sheet for an item that no longer exists is worse than a missing one — it
reads as a calculation somebody did.

No I/O policy lives here beyond writing the files the caller names: the CLI owns the paths.
"""

from __future__ import annotations

import hashlib
import json
import textwrap
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

#: The manifest's own name, so callers do not spell it three times.
MANIFEST = "MANIFEST.json"

#: Every file a deterministic zip claims to have been written at. A real mtime would make
#: two identical bundles differ, which is the one thing the manifest exists to rule out.
ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_manifest(root: Path, files: Iterable[str], *, prune: bool = True) -> dict[str, str]:
    """Write ``root/MANIFEST.json`` (sorted relative path -> sha256) and prune orphans.

    ``files`` is what this run produced, relative to ``root``. Anything the *previous*
    manifest listed and this run did not produce is deleted: that is the whole point, and
    it is why the manifest is written even when nothing else changed.

    ``prune=False`` is for a partial run (``haus calcs --item``), where "absent now" means
    "not asked for", not "no longer exists".
    """
    produced = sorted(set(files))
    manifest_path = root / MANIFEST
    if prune:
        _prune(root, manifest_path, produced)
    digests = {name: sha256_file(root / name) for name in produced
               if (root / name).is_file()}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps({"files": digests}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8", newline="")
    return digests


def _prune(root: Path, manifest_path: Path, produced: list[str]) -> None:
    previous: list[str] = []
    if manifest_path.is_file():
        try:
            previous = sorted(json.loads(manifest_path.read_text(encoding="utf-8"))["files"])
        except (ValueError, KeyError, TypeError):
            previous = []
    for name in previous:
        if name in produced:
            continue
        stale = root / name
        if stale.is_file():
            stale.unlink()
        _prune_empty(root, stale.parent)


def _prune_empty(root: Path, folder: Path) -> None:
    while folder != root and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def prune_unlisted(root: Path, produced: Iterable[str], *, subdir: str) -> list[str]:
    """The first-run prune, for a tree written before manifests existed.

    Without a previous manifest there is nothing to diff against, so the sweep is narrowed
    to one subdirectory whose contents this run fully determines.
    """
    keep = {name for name in produced}
    removed: list[str] = []
    folder = root / subdir
    if not folder.is_dir():
        return removed
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if name not in keep:
            path.unlink()
            removed.append(name)
    _prune_empty(root, folder)
    return removed


def write_deterministic_zip(archive: Path, root: Path, files: Iterable[str]) -> Path:
    """Zip ``files`` (relative to ``root``) so two runs produce identical bytes."""
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for name in sorted(set(files)):
            info = zipfile.ZipInfo(filename=name, date_time=ZIP_EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            bundle.writestr(info, (root / name).read_bytes())
    return archive


def cited_notes(records: Iterable[object]) -> list[str]:
    """The note filenames the records' oracles name, deduplicated and sorted.

    A handoff copies these and no others: the bundle is what verifies *these* calcs, and a
    notes folder holding the whole house's design log buries that.
    """
    names: set[str] = set()
    for record in records:
        for oracle in getattr(record, "oracle", ()) or ():
            note = getattr(oracle, "note", None)
            if note:
                names.add(note)
    return sorted(names)


def _gate_block(checklist) -> list[str]:  # type: ignore[no-untyped-def]
    """Where the permit gate stands, which is why anyone is reading this bundle.

    ``pe_readme`` took ``checklist`` as a parameter from the day it was written and never
    read it, so the page a reviewer opens first was silent on the one fact that says whether
    this review unblocks anything. Blocking items only: the staging lane is a property of
    the engine's own coverage and not of this house.
    """
    if checklist is None:
        return ["The permit checklist was not evaluated for this bundle."]
    from typehaus.findings import Result

    resolved = {Result.PASS, Result.NOT_APPLICABLE}
    blocking = [item for item in checklist.items if item.blocking]
    open_items = [item for item in blocking if item.result not in resolved]
    aside = [f"- **{item.label}** — {item.detail}" for item in checklist.items if item.set_aside]
    if aside:
        aside = ["", "Open because the house set a finding aside:", "", *aside]
    if left := [f"- **{item.label}** — {item.detail}" for item in checklist.items
                if item.left_out]:
        aside += ["", "Open because no book this place adopts holds the rule:", "", *left]
    if not open_items:
        return [
            f"**The draft gate is OPEN.** All {len(blocking)} blocking checklist items",
            "resolve on this engine's own calculations, against the "
            f"`{checklist.profile_name}` profile. What is left is the seal itself — see",
            "*How to hand the work back*.",
            *aside,
        ]
    out = [
        f"**The draft gate is SHUT**, on {len(open_items)} of {len(blocking)} blocking",
        f"items, against the `{checklist.profile_name}` profile. A permit set will not",
        "print until they resolve, and a stamp on this bundle does not open them: the gate",
        "is about this engine's own arithmetic, not about whether anybody signed it.",
        "",
    ]
    out += [f"- **{item.label}** — {item.detail}" for item in open_items]
    return out + aside


def manifest_table(digests: Mapping[str, str]) -> str:
    """The manifest as a Markdown table, for the README a reviewer actually opens."""
    lines = ["| File | sha256 |", "|---|---|"]
    lines += [f"| `{name}` | `{digest}` |" for name, digest in sorted(digests.items())]
    return "\n".join(lines)


def pe_readme(*, house: str, generated: str, engine_version: str, content_hash: str,
              records, notes: Sequence[str], checklist, has_pdf: bool,
              full_pdf: bool = True, sheets: Sequence[str] = (),
              key_plan: Sequence[str] = (), evidence: int = 0,
              has_external: bool = False) -> str:
    """The page a reviewing engineer opens first — five minutes, in order.

    Written as a route through the bundle rather than a description of it. A PE handed forty
    calculation sheets and three models needs to know where to start, what a stamp would and
    would not cover, and how to hand the work back; everything else in the folder answers a
    question they have not asked yet.

    ** THREE THINGS ON THIS PAGE WERE FALSE OR ABSENT UNTIL 2026-09-18, AND THE PAGE IS THE
    FIRST THING A REVIEWER READS. **

    * "Every limit state is graded and under 1, **with nothing missing**" — the last three
      words are contradicted by every sheet's own section 9, on every page: "only the limit
      states listed in section 4 are graded; a failure mode this engine does not enumerate
      is not evaluated here and is not implied to pass." ``Status.OK`` means every state the
      module ENUMERATED is under 1, which is a much smaller claim. ``Scope`` carries the
      difference now and this page states it.
    * "DEFERRED and **are not yours**" — on catlin, 12 of 14 deferred items name the
      structural engineer of record, i.e. the person reading this. ``03-open-items.md``
      already prints the right designer per item; this page was overruling it with a
      generality.
    * ``checklist`` was accepted as a parameter at this function's own signature and read
      nowhere, so the bundle README said nothing at all about where the permit gate stands —
      the single fact that decides whether this review unblocks anything.
    """
    from typehaus.engineering.item import Scope, Status

    ok = [r for r in records if r.status is Status.OK]
    incomplete = [r for r in records if r.status is Status.INCOMPLETE]
    over = [r for r in records if r.status is Status.OVER]
    deferred = [r for r in records if r.status is Status.NO_CALC]
    screening = [r for r in ok if r.scope is Scope.SCREENING]

    out = [
        f"# {house} — engineering handoff",
        "",
        "**NOT FOR CONSTRUCTION.** Nothing in this bundle is sealed. It is one house's",
        "engineered requirements, the calculations behind them, and the hand-worked notes",
        "each calculation is checked against, assembled so that a licensed professional can",
        "confirm them and stamp what they agree with.",
        "",
        "| | |",
        "|---|---|",
        f"| Generated | {generated} |",
        f"| Engine | {engine_version} |",
        f"| Model content hash | `{content_hash}` |",
        f"| Items | {len(records)} |",
        "",
        "## Five minutes, in order",
        "",
        "1. **`calcs/00-summary.md`** — the reviewer's summary: criteria, the highest",
        "   ratios, what changed since the last issue (`haus handoff --since <earlier",
        "   package>`; default `out/issued`), open items. Then **`calcs/00-cover.md`**",
        "   (status) and **`calcs/01-design-criteria.md`** (the criteria every calculation",
        "   shares): wind, snow, soil, materials and load combinations. If a criterion is",
        "   wrong, stop here.",
        "2. **`calcs/02-item-register.md`** — every item, its governing limit state and its",
        "   demand/capacity ratio, on one page.",
        "3. **`calcs/03-open-items.md`** — what is *not* finished, and who owns each one.",
        "4. **`calcs/calcs/<kind>.md`** — the calculations, one per design family: scope,",
        "   references, a member schedule, the arithmetic worked at the governing member,",
        "   result, open inputs, independent check, and what it does not cover.",
        "   `calcs/06-conventions.md` says once what holds for all of them.",
        "   `calcs/appendix/<kind>.md` is the per-member data behind each schedule, and",
        "   `calcs/appendix/<kind>__<tag>.md` each member's own nine-section sheet.",
        f"5. **`notes/`** — {len(notes)} hand-worked note(s). Each calculation in this engine",
        "   is checked against an independent hand pass, and section 8 of every sheet names",
        "   the note that checks it. A calculation that only agrees with itself is not",
        "   verified, and these are how that rule is kept.",
    ]
    if sheets or key_plan:
        out += ["6. **`drawings/`** — to find a tag on paper."]
        if key_plan:
            out += [f"   `key_plan.pdf` ({', '.join(key_plan)}) is one plan per level with every",
                    "   engineered item's element coloured by kind and labelled by tag."]
        if sheets:
            out += ["   `structural_sheets.pdf` is the permit set's structural sheets, the",
                    "   sheet ids the open items and the register cite:",
                    *textwrap.wrap(", ".join(sheets), 84, initial_indent="   ",
                                   subsequent_indent="   ")]
    if evidence:
        out += [f"{7 if (sheets or key_plan) else 6}. **`evidence/`** — {evidence} file(s): the",
                "   owner's engineering review (reports and the scripts behind their numbers)",
                "   and any supplier run reports or independent verifier calculations. It is",
                "   evidence for you to weigh, not part of the stamped document."]
    out.append("")
    if has_pdf:
        out += ["`calcs.pdf` is the same content flattened and page-anchored — the file to",
                "mark up and stamp, because no jurisdiction accepts Markdown. "
                + ("It carries every member's data (the appendix tables)."
                   if full_pdf else
                   "It carries the calculations; the per-member appendix tables are in the "
                   "markdown above, and `haus handoff --full` prints them into the PDF too."),
                ""]

    out += [
        "## Where the permit gate stands",
        "",
        *_gate_block(checklist),
        "",
        "## What a stamp here covers",
        "",
        f"- **{len(ok)} item(s) are computed, and every limit state this engine enumerated",
        "  for them is under 1.** That is a narrower claim than \"they check out\", and the",
        f"  difference is the review: {len(screening)} of them are **screening** rather than",
        "  complete. The failure modes not graded for each family are listed in",
        "  `calcs/04-assumptions.md` (rows beginning NOT GRADED or SCREENING). They are",
        "  not evaluated and not implied to pass.",
    ]
    if incomplete:
        out.append(f"- **{len(incomplete)} item(s) are INCOMPLETE** — computed, but an input")
        out.append("  is missing. `03-open-items.md` names each one. You may well be the")
        out.append("  person who supplies it.")
    if over:
        out.append(f"- **{len(over)} item(s) are OVER capacity.** These are not review")
        out.append("  items, they are design changes. A stamp cannot cover one: the engine")
        out.append("  makes an authored spec unreachable under OVER, and the draft register")
        out.append("  writes that whole scope out commented.")
    if deferred:
        out.append(f"- **{len(deferred)} item(s) are DEFERRED** — this engine computes")
        out.append("  nothing for them, by decision. **Some of them are yours.**")
        out.append("  `03-open-items.md` names the designer of record for each: a truss")
        out.append("  fabricator's or a supplier's sealed design governs some, and the")
        out.append("  structural engineer of record owns the rest. They carry no model")
        out.append("  fingerprint — there is nothing to hash — so a seal over one is pinned")
        out.append("  to the designer's own document instead: its revision, its sha256 and")
        out.append("  the envelope it was issued for. `engineering-external.toml.draft` has the")
        out.append("  form; it is separate so you never have to delete it from the main one.")
    out += [
        "",
        "**Not in this bundle, and not covered by any stamp on it:** anything answered by a",
        "prescriptive table (the IRC's, or a manufacturer's published span table read on the",
        "element) and anything `calcs/04-assumptions.md` lists as not graded.",
        "",
        "## Pinning, and why the fingerprints matter",
        "",
        "Each item carries a **fingerprint** — a hash of the inputs its calculation actually",
        "consumed, each rounded to its own declared tolerance, plus the calculation's basis",
        "version. It is not a hash of the model: a doorknob moving must not stale a footing",
        "seal. When the model changes in a way that changes an input, the fingerprint stops",
        "matching and the item reads STALE rather than sealed. That is the mechanism that",
        "keeps a stamp meaning something six months later.",
        "",
        "## How to hand the work back",
        "",
        "1. Stamp `calcs.pdf` (or the sheets you reviewed).",
        "2. Fill in `engineering.toml.draft` — it is a form, with every blank marked",
        "   `<<LIKE THIS>>`, and the fingerprints already filled in. Do not edit those.",
        "   Type the engineer, the license and the date once, in its `[defaults]` table",
        "   (`document` is already `calcs.pdf`); every block inherits them. Delete the",
        "   blocks you did not seal.",
        "3. Return both. The owner copies the draft to `houses/<name>/engineering.toml` and",
        "   runs `haus engineering --require-seal` and `haus print --sealed`.",
        "",
        *(["Items an outside designer owns are in `engineering-external.toml.draft`: append",
           "its blocks to the file above once that designer's document exists.", ""]
          if has_external else []),
        "The engine refuses to load that file while any `<<placeholder>>` remains, so an",
        "unedited form cannot become a seal by being copied.",
        "",
        "## The models",
        "",
        "`model.ifc` is IFC4, framing level of detail. It opens in Bonsai (the Blender IFC",
        "add-on) and in any IFC4 viewer. Structural members carry their section profiles and",
        "material grades, and every engineered item's record rides on its elements as a",
        "`Pset_TH_Engineering_<kind>` property set: item id, status, governing limit state,",
        "demand, capacity, ratio, citation and fingerprint. `model.glb` is the same building",
        "for a viewer that does not read IFC.",
        "",
        "## Load it into your own software",
        "",
        "`model.ifc` also carries the **IFC4 structural analysis view** — the engineered items",
        "and their load path as analytical members, supports with boundary conditions, and load",
        "cases — which SAP2000 and ETABS import directly (choose the structural view, not the",
        "coordination view). `analysis/` holds the same model three more ways: `centreline.dxf`",
        "for RISA-3D, `members.csv` for ForteWEB / WoodWorks Sizer / Enercalc, and",
        "`model.pynite.py`, a script that solves it in the open-source PyNite solver.",
        "`analysis/README.md` says which to open, and states every fixity, release and load",
        "the model claims, each with its basis. Those claims are this engine's; you are",
        "entitled to reject any of them, and the README tells you where each came from.",
        "",
        "## Integrity",
        "",
        "`MANIFEST.json` lists every file in this bundle with its sha256. The bundle is",
        "byte-deterministic: regenerating it from an unchanged model reproduces every hash,",
        "so a changed hash is a changed model and not a re-run.",
        "",
    ]
    return "\n".join(out) + "\n"
