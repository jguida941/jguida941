"""The one owner of contribution-calendar runs: current and longest streak.

STREAK-OPEN-DAY. Provider date labels are never rebucketed. The provider's last
calendar row is its open day when the provider was read while that day was still
running: for GitHub's native calendar, observed at or before the window end (the
inclusive last second, as instants are truncated to seconds); for a UTC-labelled
calendar, observed on the same UTC date. A count read from a running day is
partial, so generation finishing after the provider's midnight does not complete
it; the next observation does. A zero on the open
day neither extends nor ends the current run and a positive open day counts once.
Every other zero, and every gap between dates, ends a run. A zero on the last
row whose closure cannot be established makes the current run unavailable: it is
neither reported as a verified zero nor carried forward. Projections consume
this result; they do not recompute runs.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any, Iterable

STREAK_CLOSURE_UNKNOWN = "streak_closure_unknown"


def last_row_open(*, native: bool, last_row: date | None, generated_at: datetime | None,
                  observed_at: datetime | None = None,
                  window_end: datetime | None = None) -> bool | None:
    """Whether the provider day labelled ``last_row`` was still running when it was read."""
    if last_row is None or generated_at is None or generated_at.utcoffset() is None:
        return None
    if observed_at is not None and (observed_at.utcoffset() is None or observed_at > generated_at):
        return None
    if native:
        if window_end is None or observed_at is None or window_end.utcoffset() is None:
            return None
        return True if observed_at <= window_end else None
    today = (observed_at or generated_at).astimezone(timezone.utc).date()
    return True if today == last_row else False if today > last_row else None


def _run(rows: list[tuple[date, int]]) -> dict[str, Any]:
    return {"length": len(rows), "start": rows[0][0].isoformat() if rows else None,
            "end": rows[-1][0].isoformat() if rows else None,
            "status": "available", "reason": "calendar_run"}


def _next(previous: date, day: date) -> bool:
    return day - previous == timedelta(days=1)


def calendar_runs(rows: Iterable[tuple[date, int]], open_last_row: bool | None,
                  through: date | None = None) -> dict[str, dict[str, Any]]:
    """Return ``{"current": run, "longest": run}`` for dated non-negative counts.

    ``open_last_row`` describes the provider's last row; ``through`` only drops
    rows after a date for callers without a validated provider window.
    """
    ordered = sorted(rows)
    eligible = [row for row in ordered if through is None or row[0] <= through]
    longest: list[tuple[date, int]] = []
    run: list[tuple[date, int]] = []
    for day, count in eligible:
        if count > 0:
            run = run + [(day, count)] if run and _next(run[-1][0], day) else [(day, count)]
            if len(run) > len(longest):
                longest = run
        else:
            run = []

    measured = eligible
    if measured and measured[-1][1] == 0 and measured[-1] == ordered[-1]:
        if open_last_row is None:
            return {"current": {"length": None, "start": None, "end": None,
                                "status": "unavailable", "reason": STREAK_CLOSURE_UNKNOWN},
                    "longest": _run(longest)}
        if open_last_row:
            measured = measured[:-1]
    current: list[tuple[date, int]] = []
    for day, count in reversed(measured):
        if count <= 0 or (current and not _next(day, current[0][0])):
            break
        current.insert(0, (day, count))
    return {"current": _run(current), "longest": _run(longest)}


STREAK_FACT_IDS = {"current": "calendar.current_streak", "longest": "calendar.longest_streak"}


def streak_facts(summary: dict | None) -> dict[str, dict[str, Any]]:
    """The published current/longest streak facts (value and range) for renderers."""
    rows = {row.get("metric_id"): row for row in (summary or {}).get("facts", []) if isinstance(row, dict)}
    return {key: {"value": rows.get(metric, {}).get("value"),
                  "range_start": rows.get(metric, {}).get("range_start"),
                  "range_end": rows.get(metric, {}).get("range_end")}
            for key, metric in STREAK_FACT_IDS.items()}
