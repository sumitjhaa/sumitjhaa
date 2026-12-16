import unittest
import urllib.error

from profilegen.github import GitHub


class FakeGitHub(GitHub):
    """Serves canned pages instead of calling the API; an Exception in the list is raised."""

    def __init__(self, pages):
        super().__init__("token", "u")
        self.pages, self.paths = pages, []

    def get(self, path, body=None):
        self.paths.append(path)
        page = self.pages.pop(0)
        if isinstance(page, Exception):
            raise page
        return page


def page(n):
    return {"items": [{"commit": {"author": {"date": "2026-01-01T10:00:00+05:30"}}}] * n}


LIMITED = urllib.error.HTTPError("url", 403, "rate limited", {}, None)


class SearchCount(unittest.TestCase):
    def test_retries_once_after_rate_limit(self):
        gh = FakeGitHub([LIMITED, {"total_count": 7}])
        self.assertEqual(gh.search_count("commits", "q", wait=0), 7)
        self.assertEqual(len(gh.paths), 2)

    def test_other_errors_raise(self):
        with self.assertRaises(urllib.error.HTTPError):
            FakeGitHub([urllib.error.HTTPError("u", 500, "boom", {}, None)]).search_count("commits", "q", wait=0)


class CommitTimes(unittest.TestCase):
    def test_stops_after_a_short_page(self):
        gh = FakeGitHub([page(100), page(5)])
        self.assertEqual(len(gh.commit_times(pages=3)), 105)
        self.assertEqual(len(gh.paths), 2)

    def test_rate_limit_keeps_pages_already_fetched(self):
        self.assertEqual(len(FakeGitHub([page(100), LIMITED]).commit_times()), 100)

    def test_rate_limit_on_first_page_is_an_error(self):
        with self.assertRaises(urllib.error.HTTPError):
            FakeGitHub([LIMITED]).commit_times()


if __name__ == "__main__":
    unittest.main()
