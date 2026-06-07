"""
Job Description Analyzer Agent
Extracts: required skills, experience, role type, seniority, culture signals
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import json
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

SYSTEM = """You are an expert HR analyst. Parse job descriptions and extract structured data.
Return ONLY valid JSON matching this schema:
{
  "role": string,
  "seniority": "junior|mid|senior|lead|principal",
  "required_skills": [string],
  "preferred_skills": [string],
  "min_experience_years": int,
  "education": string,
  "responsibilities": [string],
  "culture_keywords": [string],
  "salary_range": string | null
}"""

class JDAnalyzerAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)

    def analyze(self, job_title: str, job_description: str) -> dict:
        prompt = f"Job Title: {job_title}\n\nJob Description:\n{job_description}"
        resp = self.llm.invoke([SystemMessage(content=SYSTEM), HumanMessage(content=prompt)])
        try:
            return json.loads(resp.content.strip().strip("```json").strip("```"))
        except Exception:
            return {
                "role": job_title, "seniority": "mid",
                "required_skills": [], "preferred_skills": [],
                "min_experience_years": 2, "education": "Bachelor's",
                "responsibilities": [], "culture_keywords": [], "salary_range": None
            }
