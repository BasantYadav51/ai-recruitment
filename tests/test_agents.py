"""Tests for recruitment agents"""
import pytest
from unittest.mock import patch, MagicMock


def test_jd_analyzer_returns_dict():
    with patch("agents.jd_analyzer.ChatOpenAI") as mock:
        mock.return_value.invoke.return_value.content = '{"role":"ML Engineer","seniority":"senior","required_skills":["Python","LangChain"],"preferred_skills":[],"min_experience_years":4,"education":"Bachelor's","responsibilities":[],"culture_keywords":[],"salary_range":null}'
        from agents.jd_analyzer import JDAnalyzerAgent
        agent = JDAnalyzerAgent()
        result = agent.analyze("ML Engineer", "We need a senior ML engineer with Python...")
        assert isinstance(result, dict)
        assert "required_skills" in result


def test_candidate_ranker_sorts_correctly():
    from agents.candidate_ranker import CandidateRankerAgent
    ranker = CandidateRankerAgent()
    candidates = [
        {"id":"a","ats_score":60,"skill_match_score":55,"experience_score":60,"education_score":65},
        {"id":"b","ats_score":90,"skill_match_score":88,"experience_score":85,"education_score":90},
        {"id":"c","ats_score":75,"skill_match_score":70,"experience_score":72,"education_score":75},
    ]
    ranked = ranker.rank(candidates, top_k=3)
    assert ranked[0]["composite_score"] > ranked[1]["composite_score"]
    assert ranked[0]["id"] == "b"
    assert ranked[0]["rank"] == 1
    assert all(c["shortlisted"] for c in ranked[:3])


def test_hiring_advisor_returns_decision():
    with patch("agents.hiring_advisor.ChatOpenAI") as mock:
        mock.return_value.invoke.return_value.content = '{"decision":"HIRE","confidence":80,"reasoning":"Good match.","culture_fit_score":75,"growth_potential":"high","suggested_role_level":"senior","suggested_salary_range":"INR 20-25 LPA","onboarding_notes":"","risk_flags":[]}'
        from agents.hiring_advisor import HiringAdvisorAgent
        advisor = HiringAdvisorAgent()
        result = advisor.recommend(
            {"id":"c1","name":"Test","ats_score":80,"skill_match_score":82,
             "experience_score":78,"education_score":80,"composite_score":80.3,
             "matched_skills":["Python"],"missing_skills":[],"strengths":[],"weaknesses":[]},
            {"role":"ML Engineer","seniority":"senior","required_skills":["Python"]}
        )
        assert result["decision"] in {"STRONG_HIRE","HIRE","HOLD","REJECT"}
