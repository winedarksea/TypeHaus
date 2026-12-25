"""Stated bases a calculation builds from the house's own inputs, as :class:`StatedBasis` data.

Each is conditional: it prints only where the house authored the input or the model fact it
rests on, and its numbers are read off that. A decision in the owner's own words is a
``preferences.toml [[stated_basis]]`` row instead (``house_bases``).
"""

from __future__ import annotations

from typehaus.engineering.item import BasisKind, StatedBasis


def connector_reading(tie: str, source: str) -> StatedBasis | None:
    """A head connector graded on an owner's reading of its published table, if it is one."""
    if "owner reading" not in source.lower():
        return None
    return StatedBasis(
        BasisKind.OWNER_READING, f"{tie}: the published row it is graded on", source,
        reopens_if="the maker's current catalog edition printing a different row",
        reference="the connector's `source`, as authored on the post")


def vertical_heel_reading(reason: str) -> StatedBasis:
    """An angle tie installed heel-vertical, read at its catalog F1 along the wall."""
    return StatedBasis(
        BasisKind.OWNER_ACCEPTED, "angle ties read heel vertical", reason,
        reopens_if="lag bearing across the grain shown materially lower than the published F1, "
                   "or the maker publishing a row for this installation",
        reference="preferences.toml [structural] vertical_heel_tie_accepted")


# --- The sunken-garden court (retaining_system, retaining_wall, thermal_break_transfer) ---
# Wording is read from the drawing notes AN-SG-SOIL and AN-SG-BACKFILL, the court free body
# note (sunken_garden_court_free_body.md §15g, §15k) and the rows' own docstrings.

def specified_court_soil(bed_friction: float, bed_friction_max: float | None,
                         native_phi_deg: float) -> StatedBasis:
    """The court's soil: specified, a site report confirms (AN-SG-SOIL)."""
    import math

    top = ("" if bed_friction_max is None else
           f" (2) The same friction at most {bed_friction_max:.2f}, a specified MAXIMUM: the "
           f"court's winter-tension rows read it, because more friction pulls harder on the "
           f"side runs.")
    return StatedBasis(
        BasisKind.SPECIFIED, "the court's soil parameters",
        f"The court is designed on SPECIFIED design parameters that the site report must "
        f"confirm; they are requirements on the ground, not results of this calculation. "
        f"(1) Design friction of concrete on the compacted washed #57 bed at least "
        f"{bed_friction:.2f}, a specified MINIMUM: the rows friction helps read it (the "
        f"court's sliding cases and staged backfill, the corner delivery, the walls' base "
        f"restraint, the joint's movement).{top} "
        f"({3 if top else 2}) Drained friction angle phi' of the native at the bed bottom at "
        f"least {native_phi_deg:g} deg (tan {math.tan(math.radians(native_phi_deg)):.3f}), a "
        f"specified MINIMUM: the deep sliding plane under the beds reads it. The design is "
        f"closed on these and NOT YET CONFIRMED by a site report; where no report or "
        f"specified value exists the rows grade on the IBC Table 1806.2 presumptions.",
        reopens_if=f"the report returns a bed friction under {bed_friction:.2f} or a native "
                   f"phi' under {native_phi_deg:g} deg (the deep plane returns to the owner); "
                   + (f"a bed friction above {bed_friction_max:.2f} re-checks the winter-tension "
                      f"rows; " if bed_friction_max is not None else "")
                   + "a clay or silt bed bottom builds the lean-wall fallback",
        reference="drawing note AN-SG-SOIL: site report required before the first placement")


def snow_not_with_perched_water(fs: float, pcf: float) -> StatedBasis:
    """Owner decision: ground snow and perched water on the terrace are not concurrent."""
    return StatedBasis(
        BasisKind.OWNER_BASIS, "ground snow and perched water on the court's terrace",
        f"Full ground snow on the terrace and perched water at H/2 (a blinded drain) are "
        f"taken as NOT concurrent; each is graded alone. Combined they would read FS "
        f"{fs:.2f} at {pcf:.0f} pcf, printed for transparency.",
        reopens_if="the combination itself, lateral frost thrust in the top 42\" of retained "
                   "fill, and seasonal thermal ratcheting under the sustained thrust are not "
                   "covered",
        reference="owner basis; court free body note §15k")


BOARDS_AFTER_BACKFILL = StatedBasis(
    BasisKind.OWNER_BASIS, "isolation boards set after the backfill",
    "The isolation boards and the veneer ties go in after the three retained sides are "
    "backfilled, each board cut to its as-built slot. The backfill's own sliding is spent "
    "before the joint exists, so the joint row counts thermal closure plus only the "
    "increment from the backfilled court to the worst graded service case.",
    reopens_if="boards set before the backfill is complete: the whole mobilisation then "
               "counts, and the slot's construction tolerance is open",
    reference="owner decision on the court joint; court free body note §15g; drawing notes "
              "AN-SG-PLACEMENTS and AN-SG-BLOCKOUTS")

BACKFILL_CONDITIONS = StatedBasis(
    BasisKind.OWNER_BASIS, "backfill sequence the court and the soil's strut rely on",
    "(a) W-SG-W2, W-SG-S and W-SG-E2 are backfilled together, one 8 in lift at a time in "
    "turn: no one of the three stands more than four lifts (2 ft 8 in) above any other at any "
    "time; the staged row grades 3 ft 0 in. (b) W-SG-W1 "
    "and W-SG-E1 are not backfilled until the porch beams brace their tops (IRC R404.1.7); "
    "the porch joists are the soil's strut between them, so every joist end bears tight on "
    "its ledger face (any gap shimmed in the hanger seat), and W1 and E1 are then backfilled "
    "together, neither more than 2 ft 0 in above the other. (c) No backfill before the first "
    "placement has cured and the strut is in.",
    reopens_if="a one-sided or out-of-sequence backfill would load the far stem through the "
               "strut and is outside this design",
    reference="drawing note AN-SG-BACKFILL; court free body note §13, §15e")
