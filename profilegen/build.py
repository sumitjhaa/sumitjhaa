"""Fetch -> compute -> render -> write. Run daily by .github/workflows/update-readme.yml:
    python -m profilegen          (needs GITHUB_TOKEN; locally: GITHUB_TOKEN=$(gh auth token))
collect() talks to GitHub; sections() and render() are pure, so tests feed them fixture data."""
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from . import config as C
from . import stats
from .doodles import loaf_dog
from .github import GitHub
from .panels import (Activity, Mascot, Badge, Card, Column, DayParts, Figures, Hero, Heading, KeyValues, Languages,
                     MonthGrid, NumberedList, Page, Row, Stats, Strip, Swatch, Weekdays, black_hole, button)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "img" / "profile"


@dataclass
class Profile:
    """Everything the images show, already computed."""
    created: date
    repos: int
    stars: int
    followers: int
    commits: int
    pull_requests: int
    issues: int
    days: list          # [(date, count)] last year
    months: dict        # {(year, month): count} since `created`
    langs: dict         # {language: bytes}
    events: list        # [(date, line)]
    day_parts: list     # [(part, range, count)]
    pinned: list        # [Card]
    year_commits: int
    year_prs: int
    year_repos: int


def collect(gh, today):
    u = gh.overview()
    created = date.fromisoformat(u["createdAt"][:10])
    repos = u["repositories"]["nodes"]
    year = today.year
    q = f"author:{gh.user}"
    pinned = [Card(r["name"], r["description"],
                   stats.tech_icons([n["name"] for n in r["languages"]["nodes"]]
                                    + [n["topic"]["name"] for n in r["repositoryTopics"]["nodes"]], C.TECH_ICONS),
                   date.fromisoformat(r["pushedAt"][:10]), r["url"])
              for r in u["pinnedItems"]["nodes"]]
    return Profile(
        created=created, repos=u["repositories"]["totalCount"], stars=sum(r["stargazerCount"] for r in repos),
        followers=u["followers"]["totalCount"], commits=gh.search_count("commits", q),
        pull_requests=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
        days=stats.calendar_days(u["contributionsCollection"]["contributionCalendar"]),
        months=stats.monthly_totals([d for cal in gh.calendars(created.year, year) for d in stats.calendar_days(cal)]),
        langs=stats.language_totals(repos, C.SKIP_LANGS),
        events=stats.recent_events(gh.events(), gh.user),
        day_parts=stats.hour_buckets(gh.commit_times()),
        pinned=pinned,
        year_commits=gh.search_count("commits", f"{q}+author-date:>={year}-01-01"),
        year_prs=gh.search_count("issues", f"{q}+type:pr+is:merged+merged:>={year}-01-01"),
        year_repos=sum(r["createdAt"][:4] == str(year) for r in repos),
    )


def sections(p, today):
    """The main image (everything below the buttons and project cards), top to bottom."""
    year = today.year
    github = [("repo", "Repos", p.repos), ("star", "Stars", p.stars), ("people", "Followers", p.followers),
              ("commit", "Commits", f"{p.commits:,}"), ("fire", "Streak", f"{stats.streak(p.days)} days"),
              ("trophy", "Longest streak", f"{stats.longest_streak(p.days)} days"),
              ("pr", "Pull requests", p.pull_requests), ("issue", "Issues", p.issues)]
    this, last = (sum(c for (y, _), c in p.months.items() if y == yr) for yr in (year, year - 1))
    trend = f"{this - last:+,} vs {year - 1}" if last else None
    year_figures = [(f"{this:,}", "contributions", trend),
                    (f"{p.year_commits:,}", "commits"),
                    (str(sum(1 for d, c in p.days if d.year == year and c)), "active days"),
                    (str(p.year_repos), "repos created"), (str(p.year_prs), "PRs merged")]
    setup = C.SETUP + [("Theme", [Swatch(n) for n in C.EDITOR_THEMES]),
                       ("Uptime", [Badge("clock", stats.uptime(C.BIRTH_DATE, today))])]
    return Page(
        Row(Column("Stack", KeyValues(C.STACK, ring_first=True), Heading("Setup"), KeyValues(setup)),
            Column("GitHub", Stats([(i, k, str(v)) for i, k, v in github])),
            Column("Research", NumberedList(C.RESEARCH)),
            weights=[0.3, 0.3, 0.4], gutter=56),
        Figures(f"{year} in numbers", year_figures),
        MonthGrid(p.months, p.created, today),
        Row(Languages(p.langs), DayParts(p.day_parts)),
        Row(Activity(p.events), Weekdays(stats.weekday_totals(p.days))),
        Row(Strip("Off screen", C.OFF_SCREEN), weights=[0.8, 0.2], gutter=0),  # right fifth: the dog's corner
        divider=True, corner=Mascot(loaf_dog, 0.95),
    )


def render(p, today):
    """{file name: svg} for every image, in every theme."""
    hero, page = Page(Hero(C.NAME, C.ROLES, C.USERNAME), backdrop=black_hole), sections(p, today)
    newest = max(p.pinned, key=lambda c: c.updated, default=None)
    if newest and (today - newest.updated).days <= 60:
        newest.sticker = "NEW"
    files = {}
    for t in C.THEMES:
        files[f"hero_{t.name}.svg"] = hero.svg(t)
        files[f"profile_{t.name}.svg"] = page.svg(t)
        for i, card in enumerate(p.pinned):
            files[f"project_{i}_{t.name}.svg"] = card.image(t, i)
        for i, (slug, label, icon, _) in enumerate(C.BUTTONS):
            files[f"btn_{slug}_{t.name}.svg"] = button(label, icon, t, i, len(C.BUTTONS))
    return files


def picture(stem, alt, width):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./img/profile/{stem}_dark.svg">'
            f'<img src="./img/profile/{stem}_light.svg" alt="{alt}" width="{width}"></picture>')


def links(items, per_row):
    """Linked images n to a row; no whitespace between them so they sit flush."""
    rows = [items[i:i + per_row] for i in range(0, len(items), per_row)]
    return "\n\n".join("<p>" + "".join(f'<a href="{url}">{picture(stem, alt, f"{100 // per_row}%")}</a>'
                                         for stem, alt, url in row) + "</p>" for row in rows)


def readme(pinned):
    """README from config and pinned repos, so links and alt text never drift from the images."""
    alt = (f"{' '.join(C.NAME)} — {', '.join(C.ROLES)}")
    body = (f"Research: {', '.join(C.RESEARCH)}. Off screen: {', '.join(s for _, s in C.OFF_SCREEN)}.")
    return "\n\n".join([
        picture("hero", alt, "100%"),
        links([(f"btn_{slug}", label, url) for slug, label, _, url in C.BUTTONS], len(C.BUTTONS)),
        links([(f"project_{i}", f"{c.name}: {c.description or ''}", c.url) for i, c in enumerate(pinned)], 2),
        picture("profile", f"Stack, setup, GitHub stats, contributions and languages. {body}", "100%"),
    ]) + "\n"


def write(files, pinned, out=OUT, readme_path=ROOT / "README.md"):
    out.mkdir(parents=True, exist_ok=True)
    for stale in set(f.name for f in out.glob("*.svg")) - set(files):
        (out / stale).unlink()
    for name, svg in files.items():
        (out / name).write_text(svg, encoding="utf-8")
    readme_path.write_text(readme(pinned), encoding="utf-8")


def main():
    today = date.today()
    p = collect(GitHub(os.environ["GITHUB_TOKEN"], C.USERNAME), today)
    write(render(p, today), p.pinned)
    print(f"ok: {p.repos} repos, {len(p.pinned)} pinned, streak {stats.streak(p.days)}")
