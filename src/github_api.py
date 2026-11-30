import json
import os
import urllib.error
import urllib.parse
import urllib.request


API_URL = "https://api.github.com"
API_VERSION = "2022-11-28"


class GitHubAPI:

    def __init__(self):
        self.token = os.environ.get("GH_STATS_TOKEN")

        if not self.token:
            raise RuntimeError(
                "GH_STATS_TOKEN not set"
            )

    def get(self, endpoint):
        url = API_URL + endpoint

        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": API_VERSION,
                "User-Agent": "GitHub-Language-Stats"
            }
        )

        try:
            with urllib.request.urlopen(request) as response:
                return json.loads(response.read())

        except urllib.error.HTTPError as error:
            details = error.read().decode(
                "utf-8", errors="replace"
            )

            raise RuntimeError(
                f"GitHub API error {error.code}: {details}"
            ) from error

    def get_repositories(self):
        repositories = []
        page = 1

        while True:
            params = urllib.parse.urlencode({
                "type": "owner",
                "sort": "updated",
                "per_page": 100,
                "page": page
            })

            result = self.get(
                f"/user/repos?{params}"
            )

            repositories.extend(result)

            if len(result) < 100:
                break

            page += 1

        return repositories

    def get_languages(self, owner, repository):
        return self.get(
            f"/repos/{owner}/{repository}/languages"
        )
