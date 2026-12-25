"""A utility locate ticket, as a typed hold with two derived dates.

A locate is the one hold on this board whose dates are *not* the owner's judgement: the
place's one-call law fixes them (``JurisdictionProfile.locate``). The excavator gives notice,
the ticket arms some hours later excluding weekends and legal holidays, and it is good for a
stated number of days. A place that states no such rule derives no dates, and its ticket is
an ordinary hold the owner clears.

So this module derives two dates and nothing else. It does not guess when the digging
starts, it does not pick a notice date, and with no authored ``start`` it derives nothing
at all and says so. Decision #69 as this review loosened it: dates are derived only from
authored inputs, and a missing input yields "needs confirmation", never a default.

Legal holidays are a house fact (``[calendar]`` in ``tasks.toml``), not an engine constant:
the statute says "legal holidays" and which ones those are is a jurisdiction's answer.
Without an authored list the arming date counts weekends only, and the derived sentence
says exactly that so nobody reads it as the statutory answer.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from typehaus.jurisdictions import LocateRule

#: How many days ahead the board starts warning that a ticket is running out.
EXPIRY_WARNING_DAYS = 3


def parse_date(text: Any) -> date | None:
    """``"2027-05-03"`` -> a date. Anything else is prose and derives nothing."""
    if isinstance(text, date):
        return text
    try:
        return date.fromisoformat(str(text).strip()[:10])
    except (ValueError, TypeError):
        return None


def add_working_days(start: date, days: int, holidays: frozenset[date] = frozenset()
                     ) -> date:
    """``start`` plus ``days`` days that are neither a weekend nor a named holiday."""
    seen, cursor = 0, start
    while seen < days:
        cursor += timedelta(days=1)
        if cursor.weekday() < 5 and cursor not in holidays:
            seen += 1
    return cursor


def locate_dates(hold: Any, rule: LocateRule | None,
                 holidays: frozenset[date] = frozenset()) -> tuple[str | None, str | None, str]:
    """``(armed, expires, the sentence that says how)`` for one hold.

    Empty on any hold that is not ``kind = "locate"``. A locate with no ``start`` derives
    no dates and returns the sentence asking for one — that is the "needs confirmation"
    state, and it is a fact about the ticket, not a default for it.
    """
    if str(getattr(hold, "kind", "") or "") != "locate":
        return None, None, ""
    if rule is None:
        return None, None, ("locate ticket: this place states no notice time or ticket life, so "
                            "nothing is derived. Clear the hold when the lines are marked")
    start = parse_date(getattr(hold, "start", None))
    if start is None:
        return None, None, ("locate ticket: no notice date authored, so nothing is derived "
                            "— enter the date the ticket was called in")
    armed = add_working_days(start, rule.arming_hours // 24, holidays)
    refreshed = getattr(hold, "refresh_agreement", False)
    life = rule.refresh_days if refreshed else rule.ticket_days
    expires = start + timedelta(days=life)
    basis = ("a written refresh agreement" if refreshed
             else f"{rule.ticket_days} calendar days")
    counted = ("weekends and the house calendar's holidays" if holidays
               else "weekends only — no [calendar] holidays are authored")
    return (armed.isoformat(), expires.isoformat(),
            f"{rule.statute}: notice {start.isoformat()}, arms after {rule.arming_hours}h "
            f"excluding {counted}, expires on {basis}")


def locate_state(hold: Any, rule: LocateRule | None, today: date | None = None,
                 holidays: frozenset[date] = frozenset()) -> str:
    """``""`` | ``"pending"`` | ``"armed"`` | ``"expiring"`` | ``"expired"``.

    A locate blocks its visit before it arms *and* after it expires, which is the one hold
    on this board that can close again on its own.
    """
    armed, expires, _ = locate_dates(hold, rule, holidays)
    if armed is None:
        return "needs_confirmation" if str(getattr(hold, "kind", "")) == "locate" else ""
    now = today or date.today()
    if now < date.fromisoformat(armed):
        return "pending"
    if expires is not None:
        end = date.fromisoformat(expires)
        if now > end:
            return "expired"
        if (end - now).days <= EXPIRY_WARNING_DAYS:
            return "expiring"
    return "armed"
