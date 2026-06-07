"""
Multi-Agent Recruitment Orchestrator — LangGraph Supervisor
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

from typing import Annotated, TypedDict, Literal
import operator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

from agents.jd_analyzer import JDAnalyzerAgent
from agents.resume_screener import ResumeScreenerAgent
from agents.ats_scorer import ATSScorerAgent
from agents.candidate_ranker import CandidateRankerAgent
from agents.interview_generator import InterviewGeneratorAgent
from agents.hiring_advisor import HiringAdvisorAgent


class RecruitmentState(TypedDict):
    job_title: str
    job_description: str
    top_k: int
    parsed_jd: dict
    screened_candidates: list
    ats_scores: list
    ranked_candidates: list
    interview_questions: dict
    hiring_recommendations: list
    messages: Annotated[list, operator.add]
    errors: list


class RecruitmentOrchestrator:
    """
    LangGraph supervisor orchestrating 6 specialized recruitment agents.
    Pipeline: JD Parse → Screen → ATS Score → Rank → Interview Qs → Recommend
    """

    def __init__(self):
        self.jd_analyzer = JDAnalyzerAgent()
        self.screener = ResumeScreenerAgent()
        self.ats_scorer = ATSScorerAgent()
        self.ranker = CandidateRankerAgent()
        self.interview_gen = InterviewGeneratorAgent()
        self.advisor = HiringAdvisorAgent()
        self.graph = self._build_graph()

    def _build_graph(self):
        g = StateGraph(RecruitmentState)

        g.add_node("analyze_jd",        self._analyze_jd)
        g.add_node("screen_resumes",     self._screen_resumes)
        g.add_node("score_ats",          self._score_ats)
        g.add_node("rank_candidates",    self._rank_candidates)
        g.add_node("generate_questions", self._generate_questions)
        g.add_node("recommend_hiring",   self._recommend_hiring)

        g.set_entry_point("analyze_jd")
        g.add_edge("analyze_jd",        "screen_resumes")
        g.add_edge("screen_resumes",     "score_ats")
        g.add_edge("score_ats",          "rank_candidates")
        g.add_edge("rank_candidates",    "generate_questions")
        g.add_edge("generate_questions", "recommend_hiring")
        g.add_edge("recommend_hiring",   END)

        return g.compile()

    def _analyze_jd(self, state: RecruitmentState) -> dict:
        parsed = self.jd_analyzer.analyze(state["job_title"], state["job_description"])
        return {"parsed_jd": parsed, "messages": [HumanMessage(content=f"JD analyzed: {state['job_title']}")]}

    def _screen_resumes(self, state: RecruitmentState) -> dict:
        candidates = self.screener.screen(state["parsed_jd"], top_k=state["top_k"] * 3)
        return {"screened_candidates": candidates}

    def _score_ats(self, state: RecruitmentState) -> dict:
        scored = self.ats_scorer.score_all(state["screened_candidates"], state["parsed_jd"])
        return {"ats_scores": scored}

    def _rank_candidates(self, state: RecruitmentState) -> dict:
        ranked = self.ranker.rank(state["ats_scores"], top_k=state["top_k"])
        return {"ranked_candidates": ranked}

    def _generate_questions(self, state: RecruitmentState) -> dict:
        questions = {}
        for candidate in state["ranked_candidates"]:
            questions[candidate["id"]] = self.interview_gen.generate(
                candidate, state["parsed_jd"]
            )
        return {"interview_questions": questions}

    def _recommend_hiring(self, state: RecruitmentState) -> dict:
        recommendations = []
        for candidate in state["ranked_candidates"]:
            rec = self.advisor.recommend(candidate, state["parsed_jd"])
            recommendations.append(rec)
        return {"hiring_recommendations": recommendations}

    def run(self, job_title: str, job_description: str, top_k: int = 5) -> dict:
        initial: RecruitmentState = {
            "job_title": job_title,
            "job_description": job_description,
            "top_k": top_k,
            "parsed_jd": {},
            "screened_candidates": [],
            "ats_scores": [],
            "ranked_candidates": [],
            "interview_questions": {},
            "hiring_recommendations": [],
            "messages": [],
            "errors": [],
        }
        result = self.graph.invoke(initial)
        return {
            "parsed_jd":              result["parsed_jd"],
            "ranked_candidates":      result["ranked_candidates"],
            "interview_questions":    result["interview_questions"],
            "hiring_recommendations": result["hiring_recommendations"],
        }
