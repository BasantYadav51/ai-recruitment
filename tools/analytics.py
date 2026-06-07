"""
Hiring Analytics — funnel metrics and diversity stats
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

from collections import Counter


def compute_funnel(candidates: list[dict]) -> dict:
    total = len(candidates)
    shortlisted = sum(1 for c in candidates if c.get("shortlisted"))
    strong_hire = sum(1 for c in candidates if c.get("decision") == "STRONG_HIRE")
    hire        = sum(1 for c in candidates if c.get("decision") == "HIRE")
    hold        = sum(1 for c in candidates if c.get("decision") == "HOLD")
    reject      = sum(1 for c in candidates if c.get("decision") == "REJECT")
    avg_ats     = round(sum(c.get("ats_score", 0) for c in candidates) / max(total, 1), 1)

    return {
        "total_screened":   total,
        "shortlisted":      shortlisted,
        "strong_hire":      strong_hire,
        "hire":             hire,
        "hold":             hold,
        "reject":           reject,
        "average_ats_score": avg_ats,
        "shortlist_rate":   round(shortlisted / max(total, 1) * 100, 1),
    }


def top_skills_in_pool(candidates: list[dict], top_n: int = 10) -> list[tuple]:
    all_skills = []
    for c in candidates:
        all_skills.extend(c.get("matched_skills", []) + c.get("missing_skills", []))
    return Counter(all_skills).most_common(top_n)
