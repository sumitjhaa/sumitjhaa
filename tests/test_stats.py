import unittest
from datetime import date

from profilegen import stats


def days(*counts):
    return [(date(2026, 1, i + 1), c) for i, c in enumerate(counts)]


class Stats(unittest.TestCase):
    def test_uptime_counts_whole_months(self):
        self.assertEqual(stats.uptime(date(2000, 7, 24), date(2026, 12, 16)), "26 years, 4 months")
        self.assertEqual(stats.uptime(date(2000, 7, 24), date(2026, 7, 23)), "25 years, 11 months")
        self.assertEqual(stats.uptime(date(2000, 7, 24), date(2026, 7, 24)), "26 years, 0 months")

    def test_streak_ignores_an_empty_today(self):
        self.assertEqual(stats.streak(days(1, 0, 2, 3, 0)), 2)
        self.assertEqual(stats.streak(days(1, 0)), 1)
        self.assertEqual(stats.streak(days(0, 0)), 0)
        self.assertEqual(stats.streak([]), 0)

    def test_longest_streak(self):
        self.assertEqual(stats.longest_streak(days(1, 1, 0, 1)), 2)
        self.assertEqual(stats.longest_streak(days(0, 0)), 0)

    def test_calendar_days_flattens_weeks(self):
        cal = {"weeks": [{"contributionDays": [{"date": "2026-01-01", "contributionCount": 2}]},
                         {"contributionDays": [{"date": "2026-01-08", "contributionCount": 1}]}]}
        self.assertEqual(stats.calendar_days(cal), [(date(2026, 1, 1), 2), (date(2026, 1, 8), 1)])

    def test_monthly_and_weekday_totals(self):
        d = [(date(2026, 1, 5), 2), (date(2026, 1, 12), 3), (date(2026, 2, 1), 1)]  # two Mondays, a Sunday
        self.assertEqual(stats.monthly_totals(d), {(2026, 1): 5, (2026, 2): 1})
        week = dict(stats.weekday_totals(d))
        self.assertEqual((week["Monday"], week["Sunday"], week["Friday"]), (5, 1, 0))

    def test_hour_buckets_use_the_authors_local_hour(self):
        parts = stats.hour_buckets(["2026-12-16T13:08:28.000+05:30", "2026-12-16T23:59:00+05:30",
                                    "2026-12-16T00:00:00Z"])
        self.assertEqual([c for *_, c in parts], [1, 0, 1, 1])

    def test_describe_event(self):
        ev = lambda kind, repo="u/r", **payload: {"type": kind, "repo": {"name": repo}, "payload": payload}
        self.assertEqual(stats.describe_event(ev("PushEvent"), "u"), "Pushed to r")
        self.assertEqual(stats.describe_event(ev("WatchEvent", "o/lib"), "u"), "Starred o/lib")
        self.assertIsNone(stats.describe_event(ev("PushEvent", "u/u"), "u"))  # profile repo noise
        self.assertIsNone(stats.describe_event(ev("CreateEvent", ref_type="branch"), "u"))
        self.assertEqual(stats.describe_event(ev("CreateEvent", ref_type="repository"), "u"), "Created r")
        self.assertEqual(stats.describe_event(ev("PullRequestEvent", action="closed", pull_request={"merged": True}), "u"),
                         "Merged PR in r")
        self.assertEqual(stats.describe_event(ev("PullRequestEvent", action="opened"), "u"), "Opened PR in r")
        self.assertIsNone(stats.describe_event(ev("GollumEvent"), "u"))

    def test_recent_events_dedupe_per_day(self):
        e = {"type": "PushEvent", "repo": {"name": "u/r"}, "payload": {}, "created_at": "2026-12-05T14:00:00Z"}
        self.assertEqual(stats.recent_events([e, dict(e), dict(e, created_at="2026-12-04T01:00:00Z")], "u"),
                         [(date(2026, 12, 5), "Pushed to r"), (date(2026, 12, 4), "Pushed to r")])

    def test_language_totals_skip(self):
        repos = [{"languages": {"edges": [{"size": 5, "node": {"name": "Python"}}, {"size": 9, "node": {"name": "HTML"}}]}},
                 {"languages": {"edges": [{"size": 1, "node": {"name": "Python"}}]}}]
        self.assertEqual(stats.language_totals(repos, {"HTML"}), {"Python": 6})

    def test_tech_icons_map_dedupe_and_drop_unknown(self):
        mapping = {"python": "py", "dockerfile": "docker", "docker": "docker"}
        self.assertEqual(stats.tech_icons(["Python", "Procfile", "Dockerfile", "docker"], mapping), ["py", "docker"])


if __name__ == "__main__":
    unittest.main()
