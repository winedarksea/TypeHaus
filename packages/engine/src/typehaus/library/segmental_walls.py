"""Opt-in segmental retaining-wall data: the maker's unit, wall rock and gravity-chart row.

Allan Block AB Stones at 12 deg, under ``RETAINING_BLOCK_12``. Design depth and in-place weight
are the manual's 12 deg gravity sample (p.11: d 0.97 ft, 130 pcf with the cores filled), the
interface shear Table 1.2's collection-wide minimum. The wall rock is p.22 Step 4's 12", graded
at Table 2.1's 36 deg sand/gravel; it is in no assembly, so it is not billed.
"""

from __future__ import annotations

from typehaus.model import (
    PublishedSpan,
    SegmentalWallSpec,
    SrwChartSection,
    SrwDrain,
    SrwDrainageZone,
)
from typehaus.quantities import Length, ft, inch

AB_WALL_ROCK = SrwDrainageZone(
    width=inch(12),
    friction_angle_deg=36.0,
    source=("AB Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf): p.22 gravity "
            "wall Step 4 'a minimum of 12 in (300 mm) behind the wall with wall rock'; p.20 wall "
            "rock 0.25-1.5 in compactible aggregate, <=10% passing #200, >=120 pcf; p.16 Table 2.1 "
            "Sand/Gravel 36 deg"),
)

AB_STONES_12 = SegmentalWallSpec(
    source=("Allan Block AB Stones: AB Collection specifications "
            "(allanblock.com/installation/commercial-installation/ab-collection; Commercial "
            "Installation Manual p.7 Table 1.1) 8in H x 12in D x 18in L, 75 lb, 12 deg setback; AB "
            "Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf) p.11 gravity "
            "sample (batter 12 deg) d 0.97 ft, wall density 130 pcf, Table 1.2 unit shear strength "
            "645 lb/ft"),
    batter_deg=12.0,
    unit_depth=ft(0.97),
    unit_weight_pcf=130.0,
    interface_shear_lb_per_ft=645.0,
    drainage_zone=AB_WALL_ROCK,
)

#: Table 1.3's level, clay 27 deg row. Exposed height includes the cap.
AB_GRAVITY_ROW_LEVEL_CLAY = PublishedSpan(
    source=("Allan Block Commercial Installation Manual (allanblock.com/PDF/ABCommManual.pdf), "
            "Table 1.3 p.10; AB Capstone 4 x 12 x 18 in: "
            "allanblock.com/installation/commercial-installation/ab-collection"),
    table=("Table 1.3 Maximum Wall Heights - AB Gravity Walls, 12 deg AB Stones only, Level, Clay "
           "27 deg: 3 ft 6 in"),
    member="AB Stones", span=ft(3, 6),
    condition=("heights are EXPOSED heights incl. a cap block; no seismic; the footnote's 'final "
               "designs by a local PE' is the maker's disclaimer (R404.4 is not engaged at <= 48 "
               "in of fill); not a surcharge row"),
    page="10")


def ab_gravity_wall(drain_outlet_ref: str, *, founding_compaction_pct: float, drain_pipe: str,
                    toe_clearance: Length | None = None,
                    batter_deg: float = 12.0) -> SegmentalWallSpec:
    """AB Stones held to the Table 1.3 section; ``structural.srw_gravity_chart`` compares each
    condition with what is drawn. The compaction, the drain pipe and its outlet are what this
    builder commits to, so none has a default. ``toe_clearance`` is how far off the toe this
    house lets yard water land; unstated is UNKNOWN where water lands near it."""
    return AB_STONES_12.model_copy(update={
        "batter_deg": batter_deg, "cap": "AB Capstone",
        "published": AB_GRAVITY_ROW_LEVEL_CLAY,
        "chart": SrwChartSection(
            batter_deg=12.0, soil_phi_deg=27.0, cap_height=inch(4), min_buried=inch(6),
            min_wall_rock=inch(12), founding_compaction_pct=founding_compaction_pct,
            lift=inch(8),
            drain=SrwDrain(pipe=drain_pipe, outlet_ref=drain_outlet_ref, diameter=inch(4)),
            toe_clearance=toe_clearance,
            cap_adhesive_coverage=ft(60)),  # one 29 oz tube of masonry adhesive per 60 LF
    })
