"""Pure calculations on GitHub data: no network, no drawing, so all of it is unit-tested."""
from datetime import date

WEEKDAYS = [date(2024, 1, d).strftime("%A") for d in range(1, 8)]  # 2024-01-01 is a Monday
DAY_PARTS = [("Night", "00–06"), ("Morning", "06–12"), ("Afternoon", "12–18"), ("Evening", "18–24")]


def uptime(birth, today):
    """Age as 'N years, M months'. No days on purpose: a daily-changing value would force a commit every day."""
    months = (today.year - birth.year) * 12 + today.month - birth.month - (today.day < birth.day)
    return f"{months // 12} years, {months % 12} months"


def calendar_days(calendar):
    """GraphQL contributionCalendar -> [(date, count)], oldest first."""
    return [(date.fromisoformat(d["date"]), d["contributionCount"])
            for w in calendar["weeks"] for d in w["contributionDays"]]


def streak(days):
    """Current run of active days; today at 0 doesn't break it yet (the day isn't over)."""
    counts = [c for _, c in days]
    if counts and counts[-1] == 0:
        counts.pop()
    n = 0
    for c in reversed(counts):
        if not c:
            break
        n += 1
    return n


def longest_streak(days):
    best = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def monthly_totals(days):
    out = {}
    for d, c in days:
        out[(d.year, d.month)] = out.get((d.year, d.month), 0) + c
    return out


def weekday_totals(days):
    totals = [0] * 7
    for d, c in days:
        totals[d.weekday()] += c
    return list(zip(WEEKDAYS, totals))


def hour_buckets(stamps):
    """ISO timestamps carrying the author's own UTC offset -> [(part, range, count)] by that local hour."""
    counts = [0] * len(DAY_PARTS)
    for s in stamps:
        counts[int(s[11:13]) // 6] += 1
    return [(name, rng, c) for (name, rng), c in zip(DAY_PARTS, counts)]


def describe_event(e, user):
    """One line for a public GitHub event, or None to leave it out."""
    repo, p = e["repo"]["name"].removeprefix(user + "/"), e.get("payload", {})
    if repo == user:  # the profile repo itself: daily bot noise
        return None
    action = p.get("action")
    if e["type"] == "PullRequestEvent" and action in ("opened", "closed"):
        merged = (p.get("pull_request") or {}).get("merged")
        return f"{'Merged' if merged else action.capitalize()} PR in {repo}"
    return {
        "PushEvent": f"Pushed to {repo}",
        "CreateEvent": f"Created {repo}" if p.get("ref_type") == "repository" else None,
        "IssuesEvent": f"Opened issue in {repo}" if action == "opened" else None,
        "WatchEvent": f"Starred {repo}",
        "ForkEvent": f"Forked {repo}",
        "ReleaseEvent": f"Released {repo}",
        "PublicEvent": f"Open-sourced {repo}",
    }.get(e["type"])


def recent_events(events, user):
    """[(date, line)] newest first, one line per (action, day)."""
    seen, out = set(), []
    for e in events:
        line, d = describe_event(e, user), date.fromisoformat(e["created_at"][:10])
        if line and (line, d) not in seen:
            seen.add((line, d))
            out.append((d, line))
    return out


def language_totals(repos, skip):
    """{language: bytes} over repos (GraphQL languages edges), leaving out `skip`."""
    out = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in skip:
                out[name] = out.get(name, 0) + e["size"]
    return out


def tech_icons(names, mapping):
    """Languages/topics -> icon names, in order, without duplicates or unknowns."""
    return list(dict.fromkeys(mapping[n.lower()] for n in names if n.lower() in mapping))
