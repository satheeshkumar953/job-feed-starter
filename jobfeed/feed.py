
"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

TRACKING_PARAMS = {"fbclid", "gclid"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

# 
def normalize_city(city):
    if not isinstance(city, str) or not city.strip():
        return city

    c = " ".join(city.strip().split())
    return CITY_ALIASES.get(c.casefold(), c.title())

#  
def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None

    e = experience.lower()

    if "fresher" in e or "intern" in e:
        return 0

    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

# first
def _normalize_url(url):
    """Remove tracking parameters before comparing URLs."""
    if not isinstance(url, str) or not url:
        return ""

    parts = urlsplit(url)
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in TRACKING_PARAMS
    ]

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        parts.path,
        urlencode(sorted(query)),
        ""
    ))

# 
def dedupe(jobs):
    """Remove duplicate posts using company, title, city and URL."""
    seen = set()
    out = []

    for j in jobs:
        company = j.get("company", "").strip().casefold()
        title = j.get("title", "").strip().casefold()
        city = normalize_city(j.get("city", "")).casefold()
        url = _normalize_url(j.get("url", ""))

        # URL is included when present; records without URLs use
        # company + title + city as their identity.
        k = (company, title, city, url)

        if k not in seen:
            seen.add(k)
            out.append(j)

    return out


def fresher_feed(jobs):
    return [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
        if is_fresher(j)
    ]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city, role keyword and fresher eligibility."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"]))
        for j in dedupe(jobs)
    ]

    if city:
        target_city = normalize_city(city).casefold()
        results = [
            j for j in results
            if j["city"].casefold() == target_city
        ]

    if role_contains:
        keyword = role_contains.strip().casefold()
        results = [
            j for j in results
            if keyword in j.get("title", "").casefold()
        ]

    return results
