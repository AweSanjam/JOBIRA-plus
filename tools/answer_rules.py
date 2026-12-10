"""Deterministic answers for common yes/no application screeners.

Why this exists: a substring check for "sponsor" answers "No" to any question
that mentions sponsorship, including "Are you authorized to work without
sponsorship?" (correct answer: Yes). This module reads the polarity of the
question before answering, and returns None whenever it is not sure, so the
caller can ask the candidate instead of guessing.

Profile keys used (set in your local profile JSON, never committed):
    work_authorized_canada: bool       # legally authorized to work in the country
    requires_sponsorship: bool         # will you now or later need sponsorship
"""
import re

NEGATION = re.compile(r"\b(without|no need for|not require|don't require|do not require)\b", re.I)
SPONSOR_NEED = re.compile(r"\b(require|need|will you (now or in the future )?need)\b.*\bsponsor", re.I)
AUTHORIZED = re.compile(r"\b(authori[sz]ed|eligible|legally)\b.*\bwork\b", re.I)


def match_answer(question: str, profile: dict):
    """Return "Yes", "No", or None when the question is not a recognised pattern."""
    q = " ".join(question.split())
    if "sponsor" not in q.lower():
        return _authorization_answer(q, profile)

    # "authorized ... without sponsorship" is a Yes-when-authorized question.
    if AUTHORIZED.search(q) and NEGATION.search(q):
        return _yes_no(profile.get("work_authorized_canada"))

    # "Will you require / need sponsorship?" is a No-when-not-needed question.
    if SPONSOR_NEED.search(q):
        needs = profile.get("requires_sponsorship")
        if needs is None:
            return None
        return "Yes" if needs else "No"

    return None  # ambiguous wording: ask the candidate


def _authorization_answer(q: str, profile: dict):
    if AUTHORIZED.search(q) and "sponsor" not in q.lower():
        return _yes_no(profile.get("work_authorized_canada"))
    return None


def _yes_no(value):
    if value is None:
        return None
    return "Yes" if value else "No"
