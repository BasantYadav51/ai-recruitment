"""
Interview Question Generator Agent
Generates competency-based, role-specific, personalized questions
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

SYSTEM = """You are a senior technical recruiter and interview specialist.
Generate personalized interview questions based on the candidate profile and job requirements.
Return ONLY valid JSON:
{
  "technical_questions": [{"question": string, "competency": string, "difficulty": "easy|medium|hard"}],
  "behavioral_questions": [{"question": string, "competency": string}],
  "situational_questions": [{"question": string, "scenario": string}],
  "culture_fit_questions": [{"question": string}],
  "red_flag_probes": [{"question": string, "concern": string}]
}
Generate 3 questions per category."""

class InterviewGeneratorAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.4)

    def generate(self, candidate: dict, parsed_jd: dict) -> dict:
        prompt = f"""Job Role: {parsed_jd.get("role", "N/A")} ({parsed_jd.get("seniority","")})
Required Skills: {", ".join(parsed_jd.get("required_skills", []))}

Candidate: {candidate.get("name", "Candidate")}
ATS Score: {candidate.get("ats_score", "N/A")}/100
Matched Skills: {", ".join(candidate.get("matched_skills", []))}
Missing Skills: {", ".join(candidate.get("missing_skills", []))}
Skill Gap: {candidate.get("skill_gap_analysis", "")}
Strengths: {", ".join(candidate.get("strengths", []))}
Weaknesses: {", ".join(candidate.get("weaknesses", []))}"""

        resp = self.llm.invoke([SystemMessage(content=SYSTEM), HumanMessage(content=prompt)])
        try:
            return json.loads(resp.content.strip().strip("```json").strip("```"))
        except Exception:
            return {
                "technical_questions": [], "behavioral_questions": [],
                "situational_questions": [], "culture_fit_questions": [], "red_flag_probes": []
            }
