"""Deterministic core: search-plan generation and candidate validation.

This package does not scrape social platforms and does not invent places.
It (1) turns user criteria into a keyword matrix a human or agent runs on
social/web search, and (2) validates collected candidates against hard
evidence rules before they reach the returned list.
"""
from __future__ import annotations
import re, unicodedata
from dataclasses import dataclass, field
from datetime import date
from urllib.parse import quote_plus, urlparse

OPENING_PHRASES = ["grand opening", "now open", "soft opening", "new branch",
                   "baru buka", "cabang baru", "resmi dibuka", "opening soon"]
PROMO_WORDS = ["promo", "discount", "diskon", "buy 1 get 1", "cashback", "giveaway"]
PLATFORMS = ["instagram", "tiktok", "facebook", "threads", "web"]

@dataclass
class Criteria:
    city: str
    category: str
    since: date | None = None
    until: date | None = None
    target: int = 10
    require_viral: bool = False
    exclude: list[str] = field(default_factory=list)

@dataclass
class Candidate:
    name: str
    category: str = ""
    address: str = ""
    district: str = ""
    city: str = ""
    evidence_url: str = ""
    evidence_date: str = ""          # ISO date of the opening evidence
    opening_evidence: str = ""       # quoted text proving an actual opening
    maps_url: str = ""
    viral_signal: str = ""           # e.g. queue/crowd/viral post evidence
    notes: str = ""

def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

def keyword_matrix(c: Criteria) -> list[dict]:
    """One row per platform x opening phrase, with a ready search URL for web."""
    rows = []
    for platform in PLATFORMS:
        for phrase in OPENING_PHRASES:
            query = f'"{phrase}" {c.category} {c.city}'
            rows.append({"platform": platform, "phrase": phrase, "query": query,
                         "search_url": "https://www.google.com/search?q=" + quote_plus(query)})
    return rows

def maps_search_url(name: str, city: str) -> str:
    return "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f"{name} {city}")

def _valid_url(u: str) -> bool:
    p = urlparse(u or "")
    return p.scheme in ("http", "https") and bool(p.netloc)

def validate(cand: Candidate, c: Criteria, known: set[str]) -> tuple[str, list[str]]:
    """Return (verdict, reasons). verdict: valid | needs_check | rejected."""
    hard, soft = [], []
    if not cand.name.strip(): hard.append("missing name")
    if normalize(cand.city) != normalize(c.city):
        hard.append(f"city mismatch: {cand.city!r} != {c.city!r}")
    if not _valid_url(cand.evidence_url): hard.append("missing/invalid evidence_url")
    if not _valid_url(cand.maps_url): soft.append("missing/invalid maps_url")
    if not cand.address.strip() or not cand.district.strip():
        soft.append("missing address or district")
    text = normalize(cand.opening_evidence)
    if not any(normalize(p) in text for p in OPENING_PHRASES):
        hard.append("no actual-opening evidence (promo or announcement only?)")
    if text and all(normalize(p) in text for p in PROMO_WORDS if normalize(p) in text) \
       and not any(normalize(p) in text for p in OPENING_PHRASES):
        hard.append("promo-only evidence")
    try:
        d = date.fromisoformat(cand.evidence_date)
        if c.since and d < c.since: hard.append("evidence before date range")
        if c.until and d > c.until: hard.append("evidence after date range")
    except ValueError:
        soft.append("missing/invalid evidence_date (YYYY-MM-DD)")
    if c.require_viral and not cand.viral_signal.strip():
        soft.append("viral/crowd signal required but missing")
    key = normalize(cand.name) + "|" + normalize(cand.address)
    if normalize(cand.name) in known or key in known:
        hard.append("duplicate of known/excluded place")
    if hard: return "rejected", hard + soft
    if soft: return "needs_check", soft
    return "valid", []

def evaluate(candidates: list[Candidate], c: Criteria) -> dict:
    known = {normalize(x) for x in c.exclude}
    out = {"valid": [], "needs_check": [], "rejected": []}
    for cand in candidates:
        verdict, reasons = validate(cand, c, known)
        row = {**cand.__dict__, "verdict": verdict, "reasons": reasons,
               "maps_url": cand.maps_url or maps_search_url(cand.name, c.city)}
        out[verdict].append(row)
        if verdict == "valid":
            known.add(normalize(cand.name))
            known.add(normalize(cand.name) + "|" + normalize(cand.address))
    out["valid"] = out["valid"][: c.target]
    return out

def render_markdown(result: dict, c: Criteria) -> str:
    lines = [f"# New {c.category} in {c.city}", "",
             "| Name | District | Evidence date | Source | Maps | Notes |",
             "|---|---|---|---|---|---|"]
    for r in result["valid"]:
        lines.append(f"| {r['name']} | {r['district']} | {r['evidence_date']} | "
                     f"[source]({r['evidence_url']}) | [maps]({r['maps_url']}) | {r['notes']} |")
    for section in ("needs_check", "rejected"):
        if result[section]:
            lines += ["", f"## {section.replace('_', ' ').title()}", ""]
            for r in result[section]:
                lines.append(f"- {r['name']}: {'; '.join(r['reasons'])}")
    return "\n".join(lines) + "\n"
