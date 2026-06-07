"""
Hiring Advisor Agent — final recommendation with reasoning
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

SYSTEM = """You are a senior hiring manager. Based on the candidate's scores and profile,
provide a final hiring recommendation. Return ONLY valid JSON:
{
  "decision": "STRONG_HIRE | HIRE | HOLD | REJECT",
  "confidence": int (0-100),
  "reasoning": string,
  "culture_fit_score": int (0-100),
  "growth_potential": "low|medium|high",
  "suggested_role_level": string,
  "suggested_salary_range": string,
  "onboarding_notes": string,
  "risk_flags": [string]
}"""

class HiringAdvisorAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.2)

    def recommend(self, candidate: dict, parsed_jd: dict) -> dict:
        prompt = f"""Job: {parsed_jd.get("role")} | Seniority: {parsed_jd.get("seniority")}
Required Skills: {", ".join(parsed_jd.get("required_skills", []))}

Candidate: {candidate.get("name", "Unknown")}
Composite Score: {candidate.get("composite_score", 0)}/100
ATS Score: {candidate.get("ats_score", 0)}/100
Skill Match: {candidate.get("skill_match_score", 0)}/100
Experience Score: {candidate.get("experience_score", 0)}/100
Matched Skills: {", ".join(candidate.get("matched_skills", []))}
Missing Skills: {", ".join(candidate.get("missing_skills", []))}
Strengths: {", ".join(candidate.get("strengths", []))}
Weaknesses: {", ".join(candidate.get("weaknesses", []))}"""

        resp = self.llm.invoke([SystemMessage(content=SYSTEM), HumanMessage(content=prompt)])
        try:
            rec = json.loads(resp.content.strip().strip("```json").strip("```"))
        except Exception:
            rec = {
                "decision": "HOLD", "confidence": 50,
                "reasoning": "Insufficient data for recommendation.",
                "culture_fit_score": 50, "growth_potential": "medium",
                "suggested_role_level": parsed_jd.get("seniority", "mid"),
                "suggested_salary_range": "N/A", "onboarding_notes": "", "risk_flags": []
            }
        return {"candidate_id": candidate.get("id"), "name": candidate.get("name"), **rec}
