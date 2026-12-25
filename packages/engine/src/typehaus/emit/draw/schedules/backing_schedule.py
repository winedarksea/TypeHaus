"""S-601's wall backing table: the authored ``WallBacking`` bands, grouped for the framer.

Grouped by stock, material and use (owner, 2026-11-05) with the band count and total LF; the
band-by-band list is the model's (``houses/<name>/plan``) and the takeoff's, where every
piece already bills as blocking. Pieces and LF are the resolved members, not the authored
runs: a band is cut at every stud and broken at openings (``framing/backing_panels.py``).
"""

from __future__ import annotations

import re

from typehaus.emit.draw.schedule_block import ScheduleTable
from typehaus.quantities import FT_PER_M
from typehaus.resolve.model import ResolvedModel

#: Use classes read off the band's authored ``purpose`` words, first match wins. A reading
#: aid only: ``WallBacking`` has no structured use field, so this is generic carpentry words,
#: never a product or house tag; the rest is OTHER. An accessory names the panel it sits under
#: ("TP ... below ... access panel"), so accessories match first.
_USES = (
    ("GRAB BAR", r"grab bar"),
    ("HANDRAIL", r"handrail"),
    ("TOWEL / TP / HOOK", r"towel|\btp\b|robe|\bpegs?\b|hook"),
    ("ACCESS PANEL", r"access panel"),
    ("MIRROR / LIGHT / BOX", r"mirror|sconce|\bbox\b|backplate"),
    ("PLUMBING FIXTURE", r"sink|basin|\blav|hydrant|flange|\btub\b|shower"),
    ("SHELF / ROD", r"shel(f|ves)|\brod\b|clips?\b|\brack\b"),
    ("CASEWORK / RAIL", r"cabinet|\bcab\b|rail|restraint|ledger|frame|bracket|fixing|"
                        r"anchor|\bstand\b"),
    ("EQUIPMENT / MANTEL", r"mount|mantel|hood"),
)


def backing_use(purpose: str) -> str:
    for label, pattern in _USES:
        if re.search(pattern, purpose, re.IGNORECASE):
            return label
    return "OTHER"


def backing_table(model: ResolvedModel) -> ScheduleTable:
    """One row per (stock, material, use): bands, walls, resolved pieces and their LF."""
    from typehaus.emit.draw.schedules.component_words import material_name
    from typehaus.emit.draw.schedules.framing_schedule import size_words
    from typehaus.emit.draw.view_titles import sentence
    from typehaus.resolve.framing.backing_panels import backing_bands

    bands = backing_bands(model.plan)
    groups: dict[tuple[str, str, str], dict] = {}
    for wall in model.walls:
        # The band ↔ member join ``resolve/backing_datum`` uses: ``backing-{ordinal}-``.
        ordered = sorted(bands.get(wall.tag, ()), key=lambda b: (b.elevation_m, b.tag))
        for ordinal, band in enumerate(ordered):
            prefix = f"backing-{ordinal}-"
            pieces = [m for m in wall.members if m.child_key.startswith(prefix)]
            if not pieces:
                continue  # clipped away entirely; advisory.backing reports the body
            row = groups.setdefault((band.profile, band.material_ref, backing_use(band.purpose)),
                                    {"bands": 0, "walls": set(), "pieces": 0, "lf": 0.0})
            row["bands"] += 1
            row["walls"].add(wall.tag)
            row["pieces"] += len(pieces)
            row["lf"] += sum(m.length_m for m in pieces) * FT_PER_M
    rows = [(size_words(profile)[0], sentence(material_name(model, material)),
             sentence(use.lower()).replace("Towel / tp", "Towel, toilet paper"),
             str(row["bands"]), str(len(row["walls"])),
             str(row["pieces"]), f"{row['lf']:,.0f}")
            for (profile, material, use), row in sorted(groups.items())]
    if rows:
        rows.append(("TOTAL", "", "", str(sum(r["bands"] for r in groups.values())),
                     str(len(set().union(*(r["walls"] for r in groups.values())))),
                     str(sum(r["pieces"] for r in groups.values())),
                     f"{sum(r['lf'] for r in groups.values()):,.0f}"))
    return ScheduleTable("WALL BACKING BY USE",
                         ("SIZE", "MATERIAL", "FOR", "BANDS", "WALLS", "PIECES", "LF"),
                         tuple(rows))
