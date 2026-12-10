#!/usr/bin/env python3
"""Flag tracker rows whose job posting has expired or been removed.

Many failed applications in the JOBIRA run were "posting expired". This checks
each queued URL once and reports which ones look closed, so they can be
marked before anyone spends time on them.

Usage: python3 tools/check_postings.py job_search_tracker.csv
Network use: one GET per queued URL, with a generic User-Agent and a timeout.
"""
import csv
import sys
import urllib.error
import urllib.request

CLOSED_PHRASES = (
    "no longer accepting applications",
    "this job has expired",
    "job has expired",
    "this job is no longer available",
    "position has been filled",
    "job posting has expired",
    "page not found",
)
USER_AGENT = "posting-checker/1.0"


def classify_response(status: int, body: str) -> str:
    """Return "open", "closed", or "unknown" for an HTTP status and page text."""
    if status in (404, 410):
        return "closed"
    if status >= 400:
        return "unknown"
    text = body.lower()
    if any(phrase in text for phrase in CLOSED_PHRASES):
        return "closed"
    return "open"


def check_url(url: str, timeout: float = 15.0) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(200_000).decode("utf-8", errors="replace")
            return classify_response(resp.status, body)
    except urllib.error.HTTPError as e:
        return classify_response(e.code, "")
    except (urllib.error.URLError, TimeoutError):
        return "unknown"


def main(path: str) -> int:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    queued = [r for r in rows if (r.get("status") or "").lower().startswith("queued")]
    closed = []
    for r in queued:
        url = (r.get("job_url") or "").strip()
        if not url.startswith("http"):
            continue
        verdict = check_url(url)
        print(f"{verdict:8} {r.get('company', '')} | {r.get('role', '')} | {url}")
        if verdict == "closed":
            closed.append(r)
    print(f"\n{len(closed)} of {len(queued)} queued rows look closed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "job_search_tracker.csv"))
