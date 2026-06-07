"""
Candidate Ranker Agent — multi-criteria scoring with explainability
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""


class CandidateRankerAgent:
    WEIGHTS = {
        "ats_score":         0.35,
        "skill_match_score": 0.30,
        "experience_score":  0.20,
        "education_score":   0.15,
    }

    def rank(self, scored_candidates: list[dict], top_k: int = 5) -> list[dict]:
        """Compute weighted composite score and return top-k shortlisted candidates."""
        for c in scored_candidates:
            composite = sum(
                c.get(metric, 0) * weight
                for metric, weight in self.WEIGHTS.items()
            )
            c["composite_score"] = round(composite, 2)
            c["rank_breakdown"] = {
                metric: {"score": c.get(metric, 0), "weight": w, "contribution": round(c.get(metric, 0) * w, 2)}
                for metric, w in self.WEIGHTS.items()
            }
            c["shortlisted"] = False

        ranked = sorted(scored_candidates, key=lambda x: x["composite_score"], reverse=True)
        for i, c in enumerate(ranked[:top_k]):
            c["rank"] = i + 1
            c["shortlisted"] = True

        return ranked[:top_k]
