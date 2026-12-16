"""Thin GitHub API client (stdlib only). Needs a token: GITHUB_TOKEN in Actions, `gh auth token` locally."""
import json
import time
import urllib.error
import urllib.request

API = "https://api.github.com"


class GitHub:
    def __init__(self, token, user):
        self.token, self.user = token, user

    def get(self, path, body=None):
        """GET (or POST with a JSON body) an API path; raises on GraphQL errors."""
        req = urllib.request.Request(f"{API}/{path}", data=body and json.dumps(body).encode(), headers={
            "Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.load(r)
        if isinstance(data, dict) and data.get("errors"):
            raise RuntimeError(data["errors"])
        return data

    def graphql(self, fields):
        """Run `fields` against user(login) and return the user object."""
        return self.get("graphql", {"query": f'{{user(login:"{self.user}"){{{fields}}}}}'})["data"]["user"]

    def overview(self):
        return self.graphql("""
          createdAt followers{totalCount} pullRequests{totalCount} issues{totalCount}
          repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){
            totalCount nodes{createdAt stargazerCount languages(first:20){edges{size node{name}}}}}
          pinnedItems(first:4,types:REPOSITORY){nodes{... on Repository{name url description pushedAt
            languages(first:8,orderBy:{field:SIZE,direction:DESC}){nodes{name}}
            repositoryTopics(first:20){nodes{topic{name}}}}}}
          contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}""")

    def calendars(self, first_year, last_year):
        """One contributionCalendar per year (one aliased call)."""
        cal = "{contributionCalendar{weeks{contributionDays{date contributionCount}}}}"
        u = self.graphql(" ".join(f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z"){cal}'
                                  for y in range(first_year, last_year + 1)))
        return [c["contributionCalendar"] for c in u.values()]

    def search_count(self, kind, query, wait=61):
        """Total hits of a search; on the search rate limit (30 calls/min) wait it out once and retry."""
        path = f"search/{kind}?q={query}&per_page=1"
        try:
            return self.get(path)["total_count"]
        except urllib.error.HTTPError as e:
            if e.code not in (403, 429):
                raise
            time.sleep(wait)
            return self.get(path)["total_count"]

    def events(self):
        return self.get(f"users/{self.user}/events/public?per_page=100")

    def commit_times(self, pages=3):
        """Author timestamps (with the author's offset) of the latest commits, up to pages x 100."""
        out = []
        for page in range(1, pages + 1):
            try:
                items = self.get(f"search/commits?q=author:{self.user}&sort=author-date&per_page=100&page={page}")["items"]
            except urllib.error.HTTPError:  # search allows 30 calls/min: keep the pages already fetched
                if out:
                    break
                raise
            out += [i["commit"]["author"]["date"] for i in items]
            if len(items) < 100:
                break
        return out
