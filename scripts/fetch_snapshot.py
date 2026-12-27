"""Fetch GitHub GraphQL contributionsCollection and public non-fork repo language bytes."""

from __future__ import annotations

import json
import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT_PATH = REPO_ROOT / "data" / "snapshot.json"


def get_date_window(tz_name: str) -> tuple[date, date, datetime, datetime]:
    tz = ZoneInfo(tz_name)
    now = datetime.now(tz)
    start_dt = datetime(now.year, 1, 1, 0, 0, 0, tzinfo=tz)
    return start_dt.date(), now.date(), start_dt, now


def fetch_graphql_contributions(username: str, token: str, start_dt: datetime, end_dt: datetime) -> dict:
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
                weekday
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    resp = requests.post(
        "https://api.github.com/graphql",
        json={
            "query": query,
            "variables": {
                "login": username,
                "from": start_dt.isoformat(),
                "to": end_dt.isoformat(),
            },
        },
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-card-builder"},
        timeout=25,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"GitHub GraphQL API failed with HTTP {resp.status_code}")

    data = resp.json()
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL returned errors: {data['errors'][0].get('message', 'unknown')}")

    col = (data.get("data") or {}).get("user", {}).get("contributionsCollection")
    if not col:
        raise RuntimeError("Missing contributionsCollection in GraphQL response")

    cal = col["contributionCalendar"]
    days: list[dict] = []
    start_str = start_dt.date().isoformat()
    end_str = end_dt.date().isoformat()
    for week in cal["weeks"]:
        for d in week["contributionDays"]:
            if start_str <= d["date"] <= end_str:
                days.append(
                    {
                        "date": d["date"],
                        "count": int(d["contributionCount"]),
                        "level": level_map.get(d["contributionLevel"], 0),
                        "weekday": int(d["weekday"]),
                    }
                )
    days.sort(key=lambda x: x["date"])

    return {
        "source": "graphql",
        "commits": int(col["totalCommitContributions"]),
        "pull_requests": int(col["totalPullRequestContributions"]),
        "issues": int(col["totalIssueContributions"]),
        "repos_created": int(col["totalRepositoryContributions"]),
        "total_contributions": int(cal["totalContributions"]),
        "days": days,
    }


def fetch_public_fallback_contributions(username: str, start_d: date, end_d: date) -> dict:
    """Unauthenticated fallback when GITHUB_TOKEN is not set locally."""
    url = f"https://github.com/users/{username}/contributions?from={start_d.isoformat()}&to={end_d.isoformat()}"
    resp = requests.get(url, headers={"User-Agent": "profile-card-builder"}, timeout=25)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    tooltips: dict[str, int] = {}
    for tt in soup.find_all("tool-tip"):
        tid = tt.get("for")
        if not tid:
            continue
        m = re.match(r"^(\d+)\s+contribution", tt.get_text(" ", strip=True))
        tooltips[tid] = int(m.group(1)) if m else 0

    day_map: dict[str, dict] = {}
    for td in soup.select("td.ContributionCalendar-day[data-date]"):
        d_str = td["data-date"]
        if start_d.isoformat() <= d_str <= end_d.isoformat():
            dt = datetime.strptime(d_str, "%Y-%m-%d").date()
            day_map[d_str] = {
                "date": d_str,
                "count": tooltips.get(td.get("id", ""), 0),
                "level": int(td.get("data-level", 0)),
                "weekday": (dt.weekday() + 1) % 7,
            }

    # Ensure every day from Jan 1 to end_d is present
    days: list[dict] = []
    cur = start_d
    while cur <= end_d:
        ds = cur.isoformat()
        if ds in day_map:
            days.append(day_map[ds])
        else:
            days.append({"date": ds, "count": 0, "level": 0, "weekday": (cur.weekday() + 1) % 7})
        cur += timedelta(days=1)

    total = sum(d["count"] for d in days)

    # Public repos created this year via REST API
    repos_resp = requests.get(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
        headers={"User-Agent": "profile-card-builder"},
        timeout=20,
    )
    repos_created = 0
    if repos_resp.status_code == 200:
        yr_prefix = f"{start_d.year}-"
        repos_created = sum(
            1 for r in repos_resp.json()
            if not r.get("fork") and str(r.get("created_at", "")).startswith(yr_prefix)
        )

    return {
        "source": "public_fallback",
        "commits": total,
        "pull_requests": 0,
        "issues": 0,
        "repos_created": repos_created,
        "total_contributions": total,
        "days": days,
    }


def fetch_language_bytes(username: str, token: str | None) -> list[dict]:
    headers = {"User-Agent": "profile-card-builder", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    repos: list[dict] = []
    page = 1
    while True:
        r = requests.get(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&page={page}",
            headers=headers,
            timeout=20,
        )
        r.raise_for_status()
        batch = r.json()
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        lr = requests.get(lang_url, headers=headers, timeout=15)
        if lr.status_code == 403:
            raise RuntimeError("GitHub REST API rate limit exceeded (HTTP 403) while fetching repo languages; set GITHUB_TOKEN")
        if lr.status_code != 200:
            raise RuntimeError(f"Failed to fetch languages for {repo.get('name')}: HTTP {lr.status_code}")
        for lang, byte_count in lr.json().items():
            totals[lang] = totals.get(lang, 0) + int(byte_count)

    grand = sum(totals.values())
    if grand <= 0:
        raise RuntimeError("No language bytes found across public non-fork repos")

    sorted_langs = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    top = sorted_langs[:4]
    other_bytes = sum(v for _, v in sorted_langs[4:])
    shares = [
        {"name": name, "bytes": b, "pct": round((b / grand) * 100, 1)}
        for name, b in top
    ]
    if other_bytes > 0:
        shares.append({"name": "Other", "bytes": other_bytes, "pct": round((other_bytes / grand) * 100, 1)})
    return shares


def validate_and_build_snapshot(username: str, tz_name: str, contrib: dict, langs: list[dict], start_d: date, end_d: date) -> dict:
    days = contrib["days"]
    expected_days = (end_d - start_d).days + 1
    if len(days) != expected_days:
        raise ValueError(f"Day count mismatch: expected {expected_days} days ({start_d}..{end_d}), got {len(days)}")

    sum_counts = sum(d["count"] for d in days)
    if sum_counts != contrib["total_contributions"]:
        raise ValueError(
            f"Contribution sum mismatch: sum of days ({sum_counts}) != total ({contrib['total_contributions']})"
        )

    # Current streak & active days
    current_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["count"] > 0:
        current_streak += 1
        idx -= 1

    active_days = sum(1 for d in days if d["count"] > 0)

    return {
        "username": username,
        "timezone": tz_name,
        "start_date": start_d.isoformat(),
        "end_date": end_d.isoformat(),
        "source": contrib["source"],
        "total_contributions": contrib["total_contributions"],
        "commits": contrib["commits"],
        "pull_requests": contrib["pull_requests"],
        "issues": contrib["issues"],
        "repos_created": contrib["repos_created"],
        "current_streak": current_streak,
        "active_days": active_days,
        "total_days": len(days),
        "languages": langs,
        "days": days,
    }


def main() -> None:
    username = os.environ.get("GITHUB_USERNAME") or CONFIG["USERNAME"]
    tz_name = CONFIG["TIMEZONE"]
    token = os.environ.get("GITHUB_TOKEN", "").strip() or None

    start_d, end_d, start_dt, end_dt = get_date_window(tz_name)
    if token:
        contrib = fetch_graphql_contributions(username, token, start_dt, end_dt)
    else:
        contrib = fetch_public_fallback_contributions(username, start_d, end_d)

    langs = fetch_language_bytes(username, token)
    snapshot = validate_and_build_snapshot(username, tz_name, contrib, langs, start_d, end_d)

    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    print(
        f"Snapshot saved ({snapshot['source']}): {snapshot['total_contributions']} contributions "
        f"over {snapshot['total_days']} days ({snapshot['start_date']}..{snapshot['end_date']}), "
        f"top lang={snapshot['languages'][0]['name']} ({snapshot['languages'][0]['pct']}%)"
    )


if __name__ == "__main__":
    main()
