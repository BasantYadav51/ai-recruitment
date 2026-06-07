"""
ATS Scorer Agent — keyword match + semantic skill gap analysis
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

SCORER_SYSTEM = """You are an ATS (Applicant Tracking System) scoring expert.
Score this resume against the job requirements and return ONLY valid JSON:
{
  "ats_score": int (0-100),
  "skill_match_score": int (0-100),
  "experience_score": int (0-100),
  "education_score": int (0-100),
  "matched_skills": [string],
  "missing_skills": [string],
  "skill_gap_analysis": string,
  "strengths": [string],
  "weaknesses": [string]
}"""

class ATSScorerAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)

    def score(self, candidate: dict, parsed_jd: dict) -> dict:
        prompt = f"""Job Requirements:
{json.dumps(parsed_jd, indent=2)}

Candidate Resume:
Name: {candidate.get("name", "Unknown")}
{candidate.get("resume_text", "")[:3000]}"""

        resp = self.llm.invoke([SystemMessage(content=SCORER_SYSTEM), HumanMessage(content=prompt)])
        try:
            scores = json.loads(resp.content.strip().strip("```json").strip("```"))
        except Exception:
            scores = {
                "ats_score": 50, "skill_match_score": 50, "experience_score": 50,
                "education_score": 50, "matched_skills": [], "missing_skills": [],
                "skill_gap_analysis": "Could not parse.", "strengths": [], "weaknesses": []
            }
        return {**candidate, **scores}

    def score_all(self, candidates: list[dict], parsed_jd: dict) -> list[dict]:
        return [self.score(c, parsed_jd) for c in candidates]
