# 🤖 Multi-Agent AI Recruitment & Talent Intelligence Platform

> **Final Year Project** | B.Tech Computer Science | Basant Yadav
> GitHub: [github.com/BasantYadav51/ai-recruitment](https://github.com/BasantYadav51/ai-recruitment)

[![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2-purple)](https://langchain-ai.github.io/langgraph/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.112-green)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 🧠 What is this project?

An end-to-end **Multi-Agent AI Recruitment Platform** powered by LangGraph, RAG architecture, and LLMs. It automates the entire hiring pipeline — from resume ingestion to final hiring recommendation — using specialized AI agents orchestrated by a supervisor graph.

---

## 🏗️ Architecture

```
Job Description Input
        │
        ▼
┌──────────────────┐
│  JD Analyzer     │  Extracts skills, experience, role requirements
└────────┬─────────┘
         │
┌────────▼─────────┐      ┌──────────────────────────────┐
│ Resume Screener  │─────▶│ RAG Pipeline (FAISS + BM25)  │
│     Agent        │      │ Semantic resume search        │
└────────┬─────────┘      └──────────────────────────────┘
         │
┌────────▼─────────┐
│  ATS Scorer      │  Keyword match + skill gap analysis
│     Agent        │
└────────┬─────────┘
         │
┌────────▼─────────┐
│  Ranker Agent    │  Multi-criteria scoring & shortlisting
└────────┬─────────┘
         │
┌────────▼─────────┐
│ Interview Q Gen  │  Role-specific, competency-based questions
│     Agent        │
└────────┬─────────┘
         │
┌────────▼─────────┐
│ Hiring Advisor   │  Final recommendation + culture fit
│     Agent        │
└────────┬─────────┘
         │
  Recruiter Dashboard (Streamlit)
```

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 Resume Screening | Semantic parsing of PDF/DOCX resumes with RAG |
| 🎯 ATS Scoring | Automated keyword & skill-gap scoring vs JD |
| 🏆 Candidate Ranking | Multi-criteria AI ranking with explainability |
| ❓ Interview Q Gen | Competency-based, role-specific questions per candidate |
| 💡 Hiring Recommendation | LLM-powered final hire/reject/hold decision |
| 🔍 Semantic Search | Find candidates by natural language query |
| 📊 Analytics Dashboard | Real-time hiring funnel & diversity analytics |
| 🤖 Multi-Agent Graph | LangGraph supervisor orchestration |

---

## 📁 Project Structure

```
ai-recruitment/
├── agents/
│   ├── orchestrator.py          # LangGraph supervisor graph
│   ├── jd_analyzer.py           # Job description parser
│   ├── resume_screener.py       # Resume screening agent
│   ├── ats_scorer.py            # ATS keyword scoring agent
│   ├── candidate_ranker.py      # Multi-criteria ranker
│   ├── interview_generator.py   # Interview question generator
│   └── hiring_advisor.py        # Final hiring recommendation
├── pipeline/
│   ├── resume_ingestion.py      # PDF/DOCX ingestion & chunking
│   ├── rag_pipeline.py          # FAISS + BM25 hybrid retrieval
│   └── embeddings.py            # Embedding model setup
├── api/
│   └── main.py                  # FastAPI REST endpoints
├── dashboard/
│   └── app.py                   # Streamlit recruiter dashboard
├── tools/
│   ├── pdf_extractor.py         # Resume PDF text extraction
│   ├── skill_extractor.py       # NLP skill extraction
│   └── analytics.py             # Hiring analytics helpers
├── tests/
│   ├── test_agents.py
│   ├── test_pipeline.py
│   └── test_api.py
├── data/
│   └── sample_resumes/          # Sample resumes for testing
├── .github/workflows/
│   └── ci.yml
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/BasantYadav51/ai-recruitment.git
cd ai-recruitment
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Fill in: OPENAI_API_KEY, etc.
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Run API
```bash
uvicorn api.main:app --reload --port 8000
```

### 5. Launch Dashboard
```bash
streamlit run dashboard/app.py
```

---

## 📡 API Usage

```python
import requests

# Upload resumes
with open("resume.pdf", "rb") as f:
    requests.post("http://localhost:8000/upload-resume", files={"file": f})

# Run full pipeline for a job
result = requests.post("http://localhost:8000/screen", json={
    "job_title": "Senior ML Engineer",
    "job_description": "We need an ML engineer with 4+ years...",
    "top_k": 5
}).json()

for candidate in result["ranked_candidates"]:
    print(f"{candidate['name']} — ATS: {candidate['ats_score']}/100")
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Agentic Framework | LangGraph, LangChain |
| LLM | OpenAI GPT-4o |
| Vector Store | FAISS + BM25 hybrid |
| Embeddings | BAAI/bge-large-en-v1.5 |
| API | FastAPI + Uvicorn |
| Dashboard | Streamlit |
| Resume Parsing | PyPDF2, python-docx |
| NLP | spaCy, transformers |
| Infra | Docker, Docker Compose |
| CI/CD | GitHub Actions |

---

## 👤 Author

**Basant Yadav**
B.Tech Computer Science | Delhi, India
GitHub: [@BasantYadav51](https://github.com/BasantYadav51)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
