"""Fetch a user's GitHub contribution calendar using the GraphQL API."""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_contributions(username: str, token: str) -> dict:
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=364)
    payload = {
        "query": QUERY,
        "variables": {
            "login": username,
            "from": start.isoformat(),
            "to": now.isoformat(),
        },
    }
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer {}".format(token),
            "Content-Type": "application/json",
            "User-Agent": "heyritesh-profile-art",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError("GitHub API returned HTTP {}: {}".format(exc.code, detail)) from exc
    except URLError as exc:
        raise RuntimeError("Could not reach the GitHub API: {}".format(exc.reason)) from exc

    if result.get("errors"):
        messages = "; ".join(error.get("message", "Unknown GraphQL error") for error in result["errors"])
        raise RuntimeError("GitHub GraphQL request failed: {}".format(messages))

    user = result.get("data", {}).get("user")
    if user is None:
        raise RuntimeError("GitHub user {!r} was not found or is inaccessible".format(username))

    calendar = user["contributionsCollection"]["contributionCalendar"]
    return {
        "username": username,
        "fetched_at": now.isoformat().replace("+00:00", "Z"),
        "total_contributions": calendar["totalContributions"],
        "weeks": [
            {
                "days": [
                    {
                        "date": day["date"],
                        "count": day["contributionCount"],
                    }
                    for day in week["contributionDays"]
                ]
            }
            for week in calendar["weeks"]
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", default="heyrritesh")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("data/contributions.json"),
        help="destination JSON (default: data/contributions.json)",
    )
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        parser.error(
            "GITHUB_TOKEN is required; set it to a token with read:user access"
        )

    try:
        data = fetch_contributions(args.username, token)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(data, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, RuntimeError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    print("Saved contribution data to {}".format(args.output))


if __name__ == "__main__":
    main()
