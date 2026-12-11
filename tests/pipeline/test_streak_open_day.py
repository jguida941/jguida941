"""Current streak across an unfinished provider day (public #49).

STREAK-OPEN-DAY: a zero-count day that the provider observation proves is still
open neither extends nor ends the current run. A completed zero ends it.
Exercised through the real collection, model, dashboard owner and publication
predicate with a patched provider response and pinned clocks.
"""
import copy
import os
import unittest
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from tests.contracts.test_dashboard_summary import inventory_fixture_model

# Published public snapshot c5162636 (generated 2026-12-05T05:38:03Z): daily
# counts from 2025-11-30 through the open day 2026-12-05.
DEC5_START = date(2025, 11, 30)
DEC5_COUNTS = [5, 41, 83, 21, 0, 0, 15, 38, 0, 0, 47, 21, 2, 79, 26, 79, 0, 9, 80, 27, 0, 19, 13, 41, 46, 35, 76, 80, 0, 1, 22, 16, 7, 14, 46, 12, 1, 26, 57, 42, 27, 4, 28, 2, 9, 1, 71, 10, 30, 6, 40, 68, 57, 71, 3, 15, 86, 16, 0, 20, 35, 7, 24, 11, 121, 20, 0, 0, 38, 16, 0, 21, 0, 0, 8, 137, 74, 16, 49, 97, 8, 156, 95, 22, 20, 67, 38, 20, 4, 6, 4, 27, 10, 45, 27, 16, 82, 43, 21, 22, 20, 38, 24, 20, 43, 27, 16, 21, 15, 19, 23, 37, 42, 23, 25, 27, 24, 38, 30, 29, 17, 18, 22, 66, 79, 70, 78, 30, 47, 95, 66, 97, 68, 27, 29, 36, 38, 91, 24, 28, 72, 33, 37, 75, 49, 24, 116, 127, 86, 86, 44, 11, 30, 116, 152, 66, 41, 159, 78, 49, 68, 35, 103, 103, 159, 174, 200, 97, 41, 11, 7, 8, 8, 8, 16, 27, 16, 41, 25, 27, 13, 42, 21, 23, 16, 17, 18, 19, 6, 14, 14, 18, 17, 27, 18, 58, 64, 5, 6, 2, 6, 4, 11, 20, 32, 1, 0, 0, 0, 9, 76, 56, 55, 57, 100, 41, 43, 52, 36, 42, 21, 68, 115, 37, 46, 17, 57, 69, 26, 22, 42, 30, 13, 43, 17, 26, 20, 49, 29, 21, 15, 11, 10, 11, 14, 41, 9, 10, 9, 6, 28, 46, 27, 22, 29, 84, 136, 62, 51, 111, 47, 69, 116, 130, 56, 25, 29, 23, 49, 16, 7, 0, 0, 0, 0, 3, 5, 42, 2, 7, 15, 5, 11, 21, 19, 26, 21, 22, 28, 0, 2, 0, 5, 4, 2, 4, 21, 0, 0, 0, 0, 0, 1, 2, 0, 0, 26, 62, 30, 32, 41, 61, 51, 27, 28, 93, 53, 65, 97, 177, 85, 92, 58, 36, 31, 38, 28, 27, 41, 36, 27, 29, 30, 30, 28, 32, 53, 29, 39, 109, 58, 33, 44, 39, 28, 34, 47, 47, 128, 70, 166, 63, 37, 24, 79, 15, 239, 82, 82, 170, 98, 23, 15, 148, 170, 71, 74, 11, 100, 13, 0]


def _clock(instant):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz)
    return Clock


def _utc(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def episode(counts, start, *, started_at, ended_at, observed_at, generated_at,
            profile_timezone="America/New_York"):
    """Run the real model over one native provider calendar response."""
    from scripts.github import github_client as gh
    from scripts.pipeline import compute_metrics
    rows = [{"date": (start + timedelta(days=i)).isoformat(), "contributionCount": count,
             "weekday": (start + timedelta(days=i)).isoweekday() % 7}
            for i, count in enumerate(counts)]

    def query(text, variables):
        shifted = copy.deepcopy(rows)
        aggregate = sum(counts)
        if "from" in variables:
            first = _utc(variables["from"])
            shifted = [{**row, "date": (first + timedelta(days=i)).date().isoformat()}
                       for i, row in enumerate(shifted)]
            aggregate = sum(row["contributionCount"] for row in shifted)
        return {"user": {"contributionsCollection": {
            "startedAt": started_at, "endedAt": ended_at,
            "contributionCalendar": {"totalContributions": aggregate,
                                     "weeks": [{"contributionDays": shifted}]}}}}

    with patch.object(gh, "_settings", replace(gh._settings, token="test", tokens=("test",))), \
         patch.object(gh, "datetime", _clock(_utc(observed_at))), \
         patch.object(compute_metrics, "datetime", _clock(_utc(generated_at))), \
         patch.dict(os.environ, {"PROFILE_TIMEZONE": profile_timezone}):
        return inventory_fixture_model(calendar_query=query)


def facts(model):
    return {row["metric_id"]: row for row in model["dashboard_summary"]["facts"]}


def published(model, profile_timezone="America/New_York"):
    from scripts.pipeline.profile_pipeline import _current_contribution_calendar
    with patch.dict(os.environ, {"PROFILE_TIMEZONE": profile_timezone}):
        return _current_contribution_calendar(model["dashboard_data"])


YEAR_START = date(2025, 11, 16)
OPEN = dict(started_at="2025-11-09T05:00:00Z", ended_at="2026-11-16T04:59:59Z",
            observed_at="2026-11-16T03:40:00Z", generated_at="2026-11-16T03:41:00Z")


class StreakOpenDayRegression(unittest.TestCase):
    def assert_run(self, model, length, start, end):
        current = facts(model)["calendar.current_streak"]
        self.assertEqual(length, model["snapshot"]["streak_days"],
                         "[STREAK-OPEN-DAY] an open zero day ended the current streak")
        self.assertEqual((length, start, end, "exact"),
                         (current["value"], current["range_start"], current["range_end"],
                          current["quality"]["status"]))
        self.assertTrue(published(model), "publication predicate refused the repaired run")

    def test_open_zero_day_keeps_the_previous_run(self):
        model = episode([1] * 364 + [0], YEAR_START, **OPEN)
        self.assertTrue(model["contribution_rhythm"]["last_day_in_progress"])
        self.assert_run(model, 364, "2025-11-16", "2026-11-14")
        self.assertEqual((364, 364, 364), tuple(facts(model)[key]["value"] for key in (
            "calendar.total", "calendar.active_days", "calendar.longest_streak")))

    def test_published_december_5_episode_keeps_64_days(self):
        model = episode(DEC5_COUNTS, DEC5_START, started_at="2025-11-30T05:00:00Z",
                        ended_at="2026-12-06T04:59:59Z", observed_at="2026-12-05T05:35:33Z",
                        generated_at="2026-12-05T05:38:03Z")
        self.assert_run(model, 64, "2026-10-02", "2026-12-04")
        self.assertEqual((14613, 341, 132), tuple(facts(model)[key]["value"] for key in (
            "calendar.total", "calendar.active_days", "calendar.longest_streak")))


class StreakOpenDayControls(unittest.TestCase):
    def run_for(self, counts, clocks):
        model = episode(counts, YEAR_START, **clocks)
        current = facts(model)["calendar.current_streak"]
        self.assertEqual(model["snapshot"]["streak_days"], current["value"])
        self.assertTrue(published(model))
        return current

    def test_completed_zero_day_ends_the_run(self):
        # Yesterday's zero is completed; only today's positive open day remains.
        current = self.run_for([1] * 363 + [0, 1], OPEN)
        self.assertEqual((1, "2026-11-15", "2026-11-15"),
                         (current["value"], current["range_start"], current["range_end"]))

    def test_positive_open_day_counts_once(self):
        current = self.run_for([1] * 365, OPEN)
        self.assertEqual((365, "2025-11-16", "2026-11-15"),
                         (current["value"], current["range_start"], current["range_end"]))

    def test_zero_yesterday_then_open_zero_today_is_zero(self):
        self.assertEqual(0, self.run_for([1] * 363 + [0, 0], OPEN)["value"])


class StreakClosureBoundary(unittest.TestCase):
    """Closure comes from the provider's own day, never from the profile date."""

    def test_utc_profile_date_ahead_of_open_provider_day_keeps_the_run(self):
        # 20:00 Eastern on Nov 15 is Nov 16 in UTC; GitHub's Eastern day is still open.
        model = episode([1] * 364 + [0], YEAR_START, **dict(OPEN, observed_at="2026-11-16T00:59:00Z", generated_at="2026-11-16T01:00:00Z"),
                        profile_timezone="UTC")
        self.assertEqual("2026-11-16", facts(model)["calendar.current_streak"]["profile_date_cutoff"])
        self.assertEqual(364, model["snapshot"]["streak_days"])
        self.assertEqual(364, facts(model)["calendar.current_streak"]["value"])
        self.assertTrue(published(model, "UTC"))

    def test_count_read_before_provider_midnight_stays_partial_after_it(self):
        # The :45 cron reads GitHub at 23:20 Eastern; generation ends after midnight.
        for observed, generated in (("2026-11-16T04:20:00Z", "2026-11-16T05:05:00Z"),
                                    ("2026-11-16T04:59:59Z", "2026-11-16T04:59:59.500000Z")):
            with self.subTest(observed=observed, generated=generated):
                model = episode([1] * 364 + [0], YEAR_START,
                                **dict(OPEN, observed_at=observed, generated_at=generated))
                self.assertEqual((364, 364), (model["snapshot"]["streak_days"],
                                              facts(model)["calendar.current_streak"]["value"]))
                self.assertTrue(published(model))
                # The published progress flag agrees with the closure the run used.
                self.assertIs(True, facts(model)["calendar.current_streak"]["last_day_in_progress"])


class StreakDaylightSaving(unittest.TestCase):
    """The provider window, not a fixed offset, decides closure in every season."""

    SUMMER = dict(started_at="2025-07-09T04:00:00Z", ended_at="2026-07-16T03:59:59Z")

    def test_summer_provider_window_ends_at_0400_utc(self):
        start = date(2025, 7, 16)
        before = episode([1] * 364 + [0], start, **self.SUMMER,
                         observed_at="2026-07-16T03:40:00Z", generated_at="2026-07-16T03:41:00Z")
        after = episode([1] * 364 + [0], start, **self.SUMMER,
                        observed_at="2026-07-16T03:59:00Z", generated_at="2026-07-16T04:00:30Z")
        self.assertEqual(364, facts(before)["calendar.current_streak"]["value"])
        self.assertTrue(published(before))
        # Read at 23:59 EDT, generated after midnight: the count is still partial.
        self.assertEqual((364, 364), (after["snapshot"]["streak_days"],
                                      facts(after)["calendar.current_streak"]["value"]))
        self.assertTrue(published(after))

    def test_winter_same_utc_instant_is_still_open(self):
        # 04:00:30Z is 23:00:30 EST: the winter provider day is still running.
        model = episode([1] * 364 + [0], YEAR_START, **dict(OPEN, observed_at="2026-11-16T03:59:00Z",
                                                            generated_at="2026-11-16T04:00:30Z"))
        self.assertEqual(364, facts(model)["calendar.current_streak"]["value"])
        self.assertTrue(published(model))

class StreakPublicationCorruption(unittest.TestCase):
    """The predicate rebuilds runs from bound inputs; copied values cannot pass."""

    def setUp(self):
        self.model = episode([1] * 364 + [0], YEAR_START, **OPEN)
        self.assertTrue(published(self.model))

    def refused(self, change):
        from scripts.pipeline.profile_pipeline import _current_contribution_calendar
        data = copy.deepcopy(self.model["dashboard_data"])
        change(data)
        return not _current_contribution_calendar(data)

    def current(self, data):
        return next(row for row in data["dashboard_summary"]["facts"] if row["metric_id"] == "calendar.current_streak")

    def test_scalar_range_and_closure_corruptions_refuse(self):
        def scalar(data):
            data["snapshot"]["streak_days"] = 0
            self.current(data).update(value=0, range_start=None, range_end=None)
        def range_end(data):
            self.current(data)["range_end"] = "2026-11-15"
        def later_generation(data):
            # Same profile date, but after the provider day closed: the zero completes.
            data["generated_at"] = "2026-11-16T05:30:00Z"
            data["dashboard_summary"]["generated_at"] = data["generated_at"]
        def observation_after_generation(data):
            # Every bound copy moves together; only the O <= G closure rule can refuse it.
            later = "2026-11-16T03:45:00Z"
            provenance = data["data_quality"]["metric_provenance"]
            for metric in ("last_year_contributions", "github_profile_contributions"):
                provenance[metric]["observed_at"] = later
            data["profile_contributions_observation"]["observed_at"] = later
            for row in data["dashboard_summary"]["facts"]:
                if row.get("observed_at") == "2026-11-16T03:40:00Z":
                    row["observed_at"] = later
        for change in (scalar, range_end, later_generation, observation_after_generation):
            with self.subTest(change.__name__):
                self.assertTrue(self.refused(change))


class StreakProjectionAgreement(unittest.TestCase):
    def test_both_cards_render_the_published_facts(self):
        import tempfile
        import xml.etree.ElementTree as ET
        from pathlib import Path
        from scripts.contracts.calendar_runs import streak_facts
        from scripts.rendering.generate_contribution_panel import generate as panel
        from scripts.rendering.generate_streak_summary import generate as summary
        model = episode(DEC5_COUNTS, DEC5_START, started_at="2025-11-30T05:00:00Z",
                        ended_at="2026-12-06T04:59:59Z", observed_at="2026-12-05T05:35:33Z",
                        generated_at="2026-12-05T05:38:03Z")
        streaks = streak_facts(model["dashboard_summary"])
        self.assertEqual((64, "2026-10-02", "2026-12-04"), tuple(streaks["current"].values()))
        calendar = {"totalContributions": 14613, "weeks": [{"contributionDays": [
            {"date": (DEC5_START + timedelta(days=i)).isoformat(), "contributionCount": count}
            for i, count in enumerate(DEC5_COUNTS)]}]}
        with tempfile.TemporaryDirectory() as tmp:
            texts = {}
            for name, render in (("panel", lambda out: panel(calendar, output_path=out, streaks=streaks)),
                                 ("summary", lambda out: summary(calendar=calendar, streaks=streaks,
                                                                 total_contributions=14613, output_path=out))):
                out = str(Path(tmp) / f"{name}.svg")
                render(out)
                root = ET.fromstring(Path(out).read_text(encoding="utf-8"))
                texts[name] = ["".join(n.itertext()).strip() for n in root.iter("{http://www.w3.org/2000/svg}text")]
        for name in ("panel", "summary"):
            self.assertIn("64", texts[name], name)
            self.assertIn("132", texts[name], name)
        self.assertIn("Oct 2 - Dec 4", texts["summary"])


class CalendarRunOwner(unittest.TestCase):
    def runs(self, counts, open_last_row, first=date(2026, 12, 1)):
        from scripts.contracts.calendar_runs import calendar_runs
        return calendar_runs([(first + timedelta(days=i), n) for i, n in enumerate(counts)], open_last_row)

    def test_unknown_closure_on_a_zero_is_unavailable_not_zero(self):
        current = self.runs([2, 3, 0], None)["current"]
        self.assertEqual(("unavailable", None, "streak_closure_unknown"),
                         (current["status"], current["length"], current["reason"]))
        self.assertEqual(3, self.runs([2, 3, 4], None)["current"]["length"])

    def test_only_the_last_row_can_be_open_and_gaps_end_runs(self):
        from scripts.contracts.calendar_runs import calendar_runs
        self.assertEqual(0, self.runs([2, 0, 0], True)["current"]["length"])
        rows = [(date(2026, 12, 1), 2), (date(2026, 12, 3), 3)]
        self.assertEqual((1, 1), (calendar_runs(rows, True)["current"]["length"],
                                  calendar_runs(rows, True)["longest"]["length"]))

    def test_utc_labelled_closure_follows_the_utc_date(self):
        from scripts.contracts.calendar_runs import last_row_open
        day = date(2026, 12, 5)
        at = lambda text: datetime.fromisoformat(text)
        self.assertTrue(last_row_open(native=False, last_row=day, generated_at=at("2026-12-05T23:00:00+00:00")))
        self.assertFalse(last_row_open(native=False, last_row=day, generated_at=at("2026-12-06T00:30:00+00:00")))
        self.assertIsNone(last_row_open(native=False, last_row=day, generated_at=at("2026-12-04T23:00:00+00:00")))
        self.assertIsNone(last_row_open(native=True, last_row=day, generated_at=at("2026-12-05T10:00:00+00:00"),
                                        observed_at=at("2026-12-05T11:00:00+00:00"),
                                        window_end=at("2026-12-06T04:59:59+00:00")))
        end = at("2026-12-06T04:59:59+00:00")
        for observed, expected in (("2026-12-06T04:59:59+00:00", True), ("2026-12-06T05:00:00+00:00", None)):
            self.assertIs(expected, last_row_open(native=True, last_row=day, window_end=end,
                                                  observed_at=at(observed),
                                                  generated_at=at("2026-12-06T05:10:00+00:00")))
        # A UTC-labelled read before UTC midnight stays open even if generation ends after it.
        self.assertTrue(last_row_open(native=False, last_row=day, observed_at=at("2026-12-05T23:59:00+00:00"),
                                      generated_at=at("2026-12-06T00:01:00+00:00")))


if __name__ == "__main__":
    unittest.main()
