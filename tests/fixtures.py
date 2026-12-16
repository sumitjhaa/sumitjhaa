"""Small fake GitHub data shared by the tests."""
from datetime import date, timedelta

from profilegen.build import Profile
from profilegen.panels import Card

TODAY = date(2026, 12, 16)


def profile():
    days = [(TODAY - timedelta(days=i), i % 3) for i in range(364, -1, -1)]
    return Profile(
        created=date(2023, 9, 1), repos=18, stars=3, followers=2, commits=460, pull_requests=5, issues=1,
        days=days, months={(2023, 9): 5, (2024, 4): 11, (2026, 11): 1468, (2026, 12): 109},
        langs={"Python": 500, "TypeScript": 300, "Rust": 20},
        events=[(TODAY, "Pushed to poof"), (TODAY, "Starred someone/a-very-long-repository-name-that-needs-cutting")],
        day_parts=[("Night", "00–06", 10), ("Morning", "06–12", 3), ("Afternoon", "12–18", 4), ("Evening", "18–24", 0)],
        pinned=[Card("poof", "One-time secret sharing", ["python-icon", "typescript", "docker"], date(2026, 7, 1),
                     "https://github.com/u/poof"),
                Card("x" * 80, None, [], date(2024, 5, 1), "https://github.com/u/x")],
        year_commits=383, year_prs=2, year_repos=14)
