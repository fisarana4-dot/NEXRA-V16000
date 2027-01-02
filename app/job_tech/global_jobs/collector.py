"""Lightweight global remote-job collector for NEXRA (Termux friendly)."""
from __future__ import annotations

import hashlib
import re
from urllib.parse import urlparse

import feedparser
import requests

SOURCES = {
    "remotive": "https://remotive.com/api/remote-jobs?limit=100",
    "remoteok": "https://remoteok.com/api",
    "reddit_remotejobs": "https://www.reddit.com/r/RemoteJobs/.rss",
    "reddit_forhire": "https://www.reddit.com/r/forhire/.rss",
}
HEADERS = {"User-Agent": "NEXRA-V16000/1.0 (global jobs radar)"}
TIMEOUT = 18
LAST_ERRORS: list[dict] = []
_URL_RE = re.compile(r"https?://[^\s<>\"']+", re.I)
_PK = re.compile(r"\b(pakistan|pakistani|\bpk\b)\b", re.I)
_WORLD = re.compile(r"\b(worldwide|anywhere|global|work from anywhere|any country)\b", re.I)
_EXCLUDE_PK = re.compile(
    r"(not|cannot|can't|unable to|ineligible for|excluding|except)\s+"
    r"(applicants?\s+from\s+)?(pakistan|pakistani)|"
    r"(only|must be located in|must reside in|live in|authorized to work in)\s+(the\s+)?"
    r"(us|usa|united states|uk|united kingdom|canada|europe|australia)\b",
    re.I,
)


def _valid_url(value):
    """Accept only absolute HTTP(S) links with a real host; never invent links."""
    if not isinstance(value, str):
        return ""
    value = value.strip().rstrip(".,);]")
    try:
        parsed = urlparse(value)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return ""
        if any(ch.isspace() for ch in value):
            return ""
        return value
    except (TypeError, ValueError):
        return ""


def pakistan_eligibility(location="", description=""):
    """Return YES/NO/REVIEW using explicit evidence only."""
    text = " ".join(str(x or "") for x in (location, description))
    if _EXCLUDE_PK.search(text):
        return "NO"
    if _WORLD.search(text) or _PK.search(location):
        return "YES"
    # A country/region-specific location that does not include Pakistan is not eligible.
    loc = str(location or "").strip().lower()
    if loc and loc not in {"remote", "remote worldwide", "unspecified", "not specified", "anywhere"}:
        return "NO"
    return "REVIEW"


def _normalise(source, title, company="", location="", description="",
               job_url="", application_url="", published=""):
    title = re.sub(r"\s+", " ", str(title or "")).strip()
    if not title:
        return None
    job_url = _valid_url(job_url)
    application_url = _valid_url(application_url)
    description = re.sub(r"<[^>]+>", " ", str(description or ""))
    description = re.sub(r"\s+", " ", description).strip()
    fingerprint = "|".join((source.lower(), title.lower(), str(company).lower(), job_url.lower()))
    return {
        "id": hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()[:16],
        "source": source,
        "title": title,
        "company": str(company or "").strip(),
        "location": str(location or "").strip(),
        "description": description[:4000],
        "published": str(published or "").strip(),
        "pakistan_eligibility": pakistan_eligibility(location, description),
        "job_url": job_url,
        "application_url": application_url,
    }


def _remotive(session):
    response = session.get(SOURCES["remotive"], headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    records = payload.get("jobs", []) if isinstance(payload, dict) else []
    jobs = []
    for item in records:
        if not isinstance(item, dict):
            continue
        job = _normalise(
            "remotive", item.get("title"), item.get("company_name"),
            item.get("candidate_required_location"), item.get("description"),
            item.get("url"), item.get("url"), item.get("publication_date"),
        )
        if job:
            jobs.append(job)
    return jobs


def _remoteok(session):
    response = session.get(SOURCES["remoteok"], headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    payload = response.json()
    records = payload[1:] if isinstance(payload, list) and payload and isinstance(payload[0], dict) and "legal" in payload[0] else payload
    jobs = []
    for item in records if isinstance(records, list) else []:
        if not isinstance(item, dict):
            continue
        job_url = item.get("url") or item.get("apply_url")
        job = _normalise(
            "remoteok", item.get("position") or item.get("title"),
            item.get("company"), item.get("location"), item.get("description"),
            job_url, item.get("apply_url") or job_url, item.get("date"),
        )
        if job:
            jobs.append(job)
    return jobs


def _reddit(session, key):
    from . import reddit_cache as rc
    c=rc.get_cached(key)
    if c is not None: return c
    response = session.get(SOURCES[key], headers=HEADERS, timeout=TIMEOUT)
    try:
            response.raise_for_status()
    except Exception as e:
        r=getattr(e,"response",None)
    feed = feedparser.parse(response.text)
    jobs = []
    for entry in getattr(feed, "entries", []):
        summary = entry.get("summary", "")
        urls = [_valid_url(u) for u in _URL_RE.findall(summary)]
        urls = [u for u in urls if u and "reddit.com" not in urlparse(u).hostname.lower()]
        post_url = _valid_url(entry.get("link"))
        job = _normalise(
            key, entry.get("title"), "", "", summary, post_url,
            urls[0] if urls else "", entry.get("published"),
        )
        if job:
            jobs.append(job)
    rc.set_cached(key,jobs)
    return jobs


def collect_jobs(session=None, return_errors=False):
    """Collect, normalise and deduplicate. Network failures are isolated per source."""
    global LAST_ERRORS
    session = session or requests.Session()
    LAST_ERRORS = []
    collected = []
    readers = {
        "remotive": _remotive,
        "remoteok": _remoteok,
        "reddit_remotejobs": lambda s: _reddit(s, "reddit_remotejobs"),
        "reddit_forhire": lambda s: _reddit(s, "reddit_forhire"),
    }
    seen = set()
    for source, reader in readers.items():
        try:
            for job in reader(session):
                key = job["job_url"] or job["id"]
                if key in seen:
                    continue
                seen.add(key)
                collected.append(job)
        except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
            LAST_ERRORS.append({"source": source, "error": str(exc)[:240]})
        except Exception as exc:  # a malformed third-party feed must not stop other sources
            LAST_ERRORS.append({"source": source, "error": f"{type(exc).__name__}: {str(exc)[:200]}"})
    if return_errors:
        return collected, list(LAST_ERRORS)
    return collected
