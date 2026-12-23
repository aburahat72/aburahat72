#!/usr/bin/env python3
"""Refresh verified public profile stats; never overwrite the snapshot with incomplete data."""
from __future__ import annotations
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "assets" / "stats.json"
LOGIN = "aburahat72"
TOKEN = os.environ.get("PROFILE_READ_TOKEN") or os.environ.get("GITHUB_TOKEN", "")

def request(url, payload=None, api=False):
    headers = {"User-Agent": "aburahat72-profile-dashboard/1.0", "Accept": "application/vnd.github+json" if api else "text/html"}
    if api and TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None, headers=headers)
    with urllib.request.urlopen(req, timeout=35) as response:
        body = response.read().decode("utf-8")
    return json.loads(body) if api else body

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.tips = {}
        self.tip_id = None
        self.tip_parts = []
        self.header = False
        self.header_parts = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and a.get("data-date") and a.get("id") and "ContributionCalendar-day" in a.get("class", ""):
            self.days[a["id"]] = a["data-date"]
        if tag == "tool-tip" and a.get("for", "").startswith("contribution-day-component-"):
            self.tip_id, self.tip_parts = a["for"], []
        if tag == "h2" and a.get("id") == "js-contribution-activity-description":
            self.header = True
    def handle_data(self, data):
        if self.tip_id:
            self.tip_parts.append(data)
        if self.header:
            self.header_parts.append(data)
    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.tip_id:
            s = "".join(self.tip_parts).strip()
            m = re.match(r"(No|[\d,]+) contributions? on ", s)
            if m:
                self.tips[self.tip_id] = 0 if m[1] == "No" else int(m[1].replace(",", ""))
            self.tip_id = None
        if tag == "h2" and self.header:
            self.header = False
    def result(self, start=None, end=None):
        match = re.search(r"([\d,]+)\s+contributions?", " ".join(self.header_parts))
        if not match or not self.days or set(self.days) - set(self.tips):
            raise ValueError("GitHub contribution calendar HTML incomplete or changed")
        total = int(match[1].replace(",", ""))
        daily = {date:self.tips[key] for key,date in self.days.items()}
        if sum(daily.values()) != total:
            raise ValueError("Contribution calendar total does not match daily data")
        if start and end:
            daily = {d:c for d,c in daily.items() if start <= d <= end}
            if sum(daily.values()) != total:
                raise ValueError("Unexpected contributions outside requested dates")
        return total, daily

def public_calendar(year=None):
    url = f"https://github.com/users/{LOGIN}/contributions"
    if year is not None:
        url += "?" + urllib.parse.urlencode({"from": f"{year}-01-01", "to": f"{year}-12-31"})
    parser = Calendar()
    parser.feed(request(url))
    return parser.result()

def graphql_calendar(start, end):
    query = """query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) { contributionsCollection(from: $from, to: $to) {
        contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      } }
    }"""
    response = request("https://api.github.com/graphql", {"query":query,"variables":{
        "login":LOGIN,"from":start + "T00:00:00Z","to":end + "T23:59:59Z"}}, api=True)
    if response.get("errors"):
        raise ValueError("GraphQL contribution request rejected")
    c = response["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    daily = {d["date"]:d["contributionCount"] for w in c["weeks"] for d in w["contributionDays"] if start <= d["date"] <= end}
    if not daily or sum(daily.values()) != c["totalContributions"]:
        raise ValueError("GraphQL calendar mismatch")
    return c["totalContributions"], daily

def get_stats():
    now = dt.datetime.now(dt.timezone.utc).date()
    user = request(f"https://api.github.com/users/{LOGIN}", api=True)
    first_year = int(user["created_at"][:4])
    if now.year - first_year > 30:
        raise ValueError("Unexpected account age")
    repos = []
    for page in range(1, 51):
        page_repos = request(f"https://api.github.com/users/{LOGIN}/repos?per_page=100&page={page}&type=owner", api=True)
        if not isinstance(page_repos, list):
            raise ValueError("Unexpected repository response")
        repos.extend(page_repos)
        if len(page_repos) < 100:
            break
    else:
        raise ValueError("Repository pagination limit reached")
    repos = [r for r in repos if not r.get("private") and r["owner"]["login"].lower() == LOGIN]
    if len(repos) != user["public_repos"]:
        raise ValueError("Repository count changed while refreshing; retry later")

    # Prefer the documented GraphQL calendar when a token is available.
    # The public calendar fallback is token-free and strictly checks totals.
    def collect():
        recent_start = (now - dt.timedelta(days=364)).isoformat()
        recent, daily = graphql_calendar(recent_start, now.isoformat())
        years = {}
        for year in range(first_year, now.year + 1):
            end = min(now, dt.date(year, 12, 31)).isoformat()
            years[str(year)], _ = graphql_calendar(f"{year}-01-01", end)
        return recent, daily, years, "GitHub GraphQL contribution calendar"
    try:
        if not TOKEN:
            raise ValueError("No token; using public calendar")
        recent, daily, years, source = collect()
    except Exception as error:
        print(f"Using public calendar fallback: {type(error).__name__}", file=sys.stderr)
        recent, daily = public_calendar()
        years = {str(year):public_calendar(year)[0] for year in range(first_year, now.year + 1)}
        source = "GitHub public contribution calendar"
    if recent > sum(years.values()):
        raise ValueError("Recent contributions exceed lifetime contributions")
    return {
        "login": LOGIN, "as_of": now.isoformat(), "source":source,
        "total_contributions":sum(years.values()), "last_12_months":recent,
        "public_repositories":len(repos), "repository_stars":sum(r["stargazers_count"] for r in repos),
        "followers":user["followers"], "yearly":years, "daily":daily,
    }

if __name__ == "__main__":
    try:
        stats = get_stats()
        temp = SNAPSHOT.with_suffix(".tmp")
        temp.write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        temp.replace(SNAPSHOT)
        print("Verified:", {k:stats[k] for k in ("total_contributions","last_12_months","public_repositories","repository_stars","followers","yearly")})
    except Exception as exc:
        print(f"Refresh failed; existing snapshot retained: {exc}", file=sys.stderr)
        sys.exit(1)
