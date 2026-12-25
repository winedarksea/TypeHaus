"""Stated bases a calculation builds from the house's own inputs, as :class:`StatedBasis` data.

Each is conditional: it prints only where the house authored the input or the model fact it
rests on, and its numbers are read off that. A decision in the owner's own words is a
``preferences.toml [[stated_basis]]`` row instead (``house_bases``).
"""

from __future__ import annotations

import math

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


# --- A closed loop of retaining walls (retaining_system, thermal_break_transfer) ---

def specified_court_soil(params, *, lean_wall: bool) -> StatedBasis:  # type: ignore[no-untyped-def]
    """``Site.specified_soil`` until a site report confirms it."""
    bed, top, phi = params.bed_friction, params.bed_friction_max, params.native_phi_deg
    upper = ("" if top is None else
             f" (2) The same friction at most {top:.2f}, a specified MAXIMUM: the court's "
             f"winter-tension rows read it, because more friction pulls harder on the side runs.")
    return StatedBasis(
        BasisKind.SPECIFIED, "the court's soil parameters",
        f"The court is designed on SPECIFIED design parameters that the site report must "
        f"confirm; they are requirements on the ground, not results of this calculation. "
        f"(1) Design friction of concrete on the compacted washed-stone bed at least "
        f"{bed:.2f}, a specified MINIMUM: the rows friction helps read it (the "
        f"court's sliding cases and staged backfill, the corner delivery, the walls' base "
        f"restraint, the joint's movement).{upper} "
        f"({3 if upper else 2}) Drained friction angle phi' of the native at the bed bottom at "
        f"least {phi:g} deg (tan {math.tan(math.radians(phi)):.3f}), a "
        f"specified MINIMUM: the deep sliding plane under the beds reads it. The design is "
        f"closed on these and NOT YET CONFIRMED by a site report; where no report or "
        f"specified value exists the rows grade on the IBC Table 1806.2 presumptions.",
        reopens_if=f"the report returns a bed friction under {bed:.2f} or a native "
                   f"phi' under {phi:g} deg"
                   + (f"; a bed friction above {top:.2f} re-checks the winter-tension rows"
                      if top is not None else "")
                   + ("; a clay or silt bed bottom builds the lean-wall fallback"
                      if lean_wall else ""),
        reference=(f"{params.source}: " if params.source else "")
                  + "site report required before the first placement")


def snow_not_with_perched_water(fs: float, pcf: float, reason: str) -> StatedBasis:
    """Owner decision: ground snow and perched water on the retained soil are not concurrent."""
    return StatedBasis(
        BasisKind.OWNER_BASIS, "ground snow and perched water on the retained soil",
        f"Full ground snow and perched water at H/2 (a blinded drain) are taken as NOT "
        f"concurrent; each is graded alone. {reason} Combined they would read FS "
        f"{fs:.2f} at {pcf:.0f} pcf, printed for transparency.",
        reopens_if="the combination itself is not covered",
        reference="preferences.toml [structural] retaining_perched_snow_excluded")


BOARDS_AFTER_BACKFILL = StatedBasis(
    BasisKind.OWNER_BASIS, "isolation boards set after the backfill",
    "The isolation boards go in after the retained sides are backfilled, each cut to its "
    "as-built slot, as their placement on the drawings states. The backfill's own sliding is "
    "spent before the joint exists, so the joint row counts thermal closure plus only the "
    "increment from the backfilled court to the worst graded service case.",
    reopens_if="boards set before the backfill is complete: the whole mobilisation then "
               "counts, and the slot's construction tolerance is open",
    reference="each board's `set_after_backfill` and the placement note it names")
