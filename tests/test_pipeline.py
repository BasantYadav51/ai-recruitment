"""Tests for RAG pipeline"""
import pytest
from unittest.mock import patch, MagicMock


def test_skill_extractor():
    from tools.skill_extractor import extract_skills
    text = "Experienced Python developer with PyTorch, FastAPI, Docker, and RAG experience."
    skills = extract_skills(text)
    assert "python" in skills
    assert "pytorch" in skills
    assert "fastapi" in skills
    assert "docker" in skills


def test_skill_overlap():
    from tools.skill_extractor import compute_skill_overlap
    result = compute_skill_overlap(["Python","PyTorch","FastAPI"], ["Python","LangChain","FastAPI"])
    assert "python" in result["matched"]
    assert "langchain" in result["missing"]
    assert result["overlap_pct"] > 0


def test_analytics_funnel():
    from tools.analytics import compute_funnel
    candidates = [
        {"shortlisted":True, "decision":"STRONG_HIRE","ats_score":90},
        {"shortlisted":True, "decision":"HIRE","ats_score":80},
        {"shortlisted":False,"decision":"REJECT","ats_score":45},
    ]
    funnel = compute_funnel(candidates)
    assert funnel["total_screened"] == 3
    assert funnel["shortlisted"] == 2
    assert funnel["strong_hire"] == 1
