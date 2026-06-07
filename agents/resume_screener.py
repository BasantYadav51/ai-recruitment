"""
Resume Screener Agent — RAG-based semantic candidate search
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

from pipeline.rag_pipeline import RecruitmentRAG


class ResumeScreenerAgent:
    def __init__(self):
        self.rag = RecruitmentRAG()

    def screen(self, parsed_jd: dict, top_k: int = 15) -> list[dict]:
        """Semantically search resumes matching the JD requirements."""
        query = self._build_query(parsed_jd)
        results = self.rag.search(query, k=top_k)
        return results

    def _build_query(self, parsed_jd: dict) -> str:
        skills = ", ".join(parsed_jd.get("required_skills", [])[:8])
        role = parsed_jd.get("role", "")
        exp = parsed_jd.get("min_experience_years", 0)
        return f"{role} with {exp}+ years experience in {skills}"
