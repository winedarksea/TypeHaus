"""A heat pump's published capacity table, read at one outdoor temperature."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HeatPumpCapacity:
    """A heat pump's three capacity levels read at ONE outdoor temperature, with provenance.

    ``basis`` is a sentence, not an enum: a finding prints it so a reader sees where the
    number came from — "read at −15 °F (manufacturer)" or "interpolated between −13 °F and
    5 °F (neep)". A capacity with no provenance is the defect the ratings table closed, and
    losing the provenance on the way out would reopen it one layer down.
    """

    outdoor_db_f: float
    minimum_btuh: float | None
    rated_btuh: float | None
    maximum_btuh: float | None
    basis: str


def _interpolate(low_t: float, low: float | None, high_t: float, high: float | None,
                 at: float) -> float | None:
    """Linear between two rows, per column, and ``None`` unless BOTH state that column.

    Per column and not per row, because the published tables are ragged: a manufacturer's
    extended ratings state maximum at every temperature and minimum at three of them, and a
    maximum interpolated across a gap in the minimum column would be fine while a minimum
    interpolated from one endpoint would be invented.
    """
    if low is None or high is None:
        return None
    if high_t == low_t:
        return low
    return low + (high - low) * (at - low_t) / (high_t - low_t)


def capacity_at(rows, odb_f: float) -> HeatPumpCapacity | None:
    """Read a heat pump's capacity table at one outdoor temperature.

    **Refuses to extrapolate at BOTH ends**, which is one more than ``erv_static._delivered``
    does — and the difference is deliberate. A fan curve may be clamped at its low end
    because a fan cannot beat its own free-air flow, so the clamp is a physical bound. There
    is no such bound here: a compressor below the coldest published row is not "at least the
    coldest row's output", it is a machine the manufacturer declined to characterise, and
    quite possibly one that has locked out. Returning the endpoint would turn a gap in the
    document into a number the check then passes on.

    ``None`` where the table is empty, or where ``odb_f`` falls outside its span.
    """
    if not rows:
        return None
    if odb_f < rows[0].outdoor_db_f or odb_f > rows[-1].outdoor_db_f:
        return None
    exact = next((row for row in rows if row.outdoor_db_f == odb_f), None)
    if exact is not None:
        return HeatPumpCapacity(
            odb_f, exact.minimum_btuh, exact.rated_btuh, exact.maximum_btuh,
            f"read at {odb_f:g} °F ({exact.basis.value})")
    low = max((row for row in rows if row.outdoor_db_f < odb_f),
              key=lambda row: row.outdoor_db_f)
    high = min((row for row in rows if row.outdoor_db_f > odb_f),
               key=lambda row: row.outdoor_db_f)
    bases = dict.fromkeys((low.basis.value, high.basis.value))
    return HeatPumpCapacity(
        odb_f,
        _interpolate(low.outdoor_db_f, low.minimum_btuh,
                     high.outdoor_db_f, high.minimum_btuh, odb_f),
        _interpolate(low.outdoor_db_f, low.rated_btuh,
                     high.outdoor_db_f, high.rated_btuh, odb_f),
        _interpolate(low.outdoor_db_f, low.maximum_btuh,
                     high.outdoor_db_f, high.maximum_btuh, odb_f),
        f"interpolated between {low.outdoor_db_f:g} °F and {high.outdoor_db_f:g} °F "
        f"({'/'.join(bases)})")
