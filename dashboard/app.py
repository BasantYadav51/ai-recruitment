"""
AI Recruitment & Talent Intelligence — Streamlit Recruiter Dashboard
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime

st.set_page_config(
    page_title="AI Recruitment Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Syne:wght@400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Syne', sans-serif; }
.stApp { background: #0A0C10; color: #E8E8F0; }
section[data-testid="stSidebar"] { background: #0F1117 !important; border-right: 1px solid #1C1F2E; }
header[data-testid="stHeader"] { display: none; }
.topbar { background: #0F1117; border-bottom: 1px solid #1C1F2E; padding: 14px 24px;
          display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.logo { font-size: 20px; font-weight: 700; background: linear-gradient(135deg,#F59E0B,#EF4444);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.sub { font-size: 11px; color: #4B5563; font-family: 'JetBrains Mono', monospace; }
.metric-row { display: grid; grid-template-columns: repeat(4,1fr); gap: 10px; margin-bottom: 20px; }
.mc { background: #0F1117; border: 1px solid #1C1F2E; border-radius: 10px; padding: 14px 16px; }
.ml { font-size: 10px; color: #4B5563; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 6px; }
.mv { font-size: 22px; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
.mv.amber { color: #F59E0B; } .mv.red { color: #EF4444; } .mv.green { color: #10B981; } .mv.blue { color: #3B82F6; }
.cand-card { background: #0F1117; border: 1px solid #1C1F2E; border-radius: 10px; padding: 14px 18px; margin-bottom: 10px; }
.cand-card.hire { border-left: 3px solid #10B981; }
.cand-card.hold { border-left: 3px solid #F59E0B; }
.cand-card.reject { border-left: 3px solid #EF4444; }
.cand-name { font-size: 15px; font-weight: 600; color: #E8E8F0; }
.cand-sub { font-size: 12px; color: #6B7280; margin-top: 2px; }
.score-bar-bg { background: #1C1F2E; border-radius: 4px; height: 6px; margin: 4px 0; }
.score-bar { height: 6px; border-radius: 4px; }
.pill { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: 600;
        font-family: 'JetBrains Mono', monospace; margin: 2px; }
.pill-green { background: #052E16; color: #10B981; }
.pill-red   { background: #2D1515; color: #EF4444; }
.pill-amber { background: #2D2010; color: #F59E0B; }
.pill-blue  { background: #0D1E3A; color: #3B82F6; }
.section-label { font-size: 11px; font-weight: 600; color: #4B5563; text-transform: uppercase;
                 letter-spacing: .08em; border-bottom: 1px solid #1C1F2E; padding-bottom: 8px; margin: 18px 0 12px; }
.stButton > button { background: linear-gradient(135deg,#D97706,#EF4444) !important; color: white !important;
                     border: none !important; border-radius: 8px !important; font-family: 'Syne',sans-serif !important;
                     font-weight: 600 !important; }
.stTextArea textarea, .stTextInput input {
    background: #0F1117 !important; border: 1px solid #1C1F2E !important;
    border-radius: 8px !important; color: #E8E8F0 !important; }
.footer { text-align: center; padding: 16px; font-size: 11px; color: #4B5563;
          font-family: 'JetBrains Mono',monospace; border-top: 1px solid #1C1F2E; margin-top: 30px; }
.footer a { color: #3B82F6; text-decoration: none; }
</style>
""", unsafe_allow_html=True)

API_BASE = "http://localhost:8000"

# Session state
for k, v in {"results": None, "candidates_indexed": 0, "jobs_screened": 0, "hired": 0}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Top bar
st.markdown("""
<div class="topbar">
  <div>
    <div class="logo">🎯 AI Recruitment Intelligence</div>
    <div class="sub">github.com/BasantYadav51/ai-recruitment · Basant Yadav</div>
  </div>
</div>""", unsafe_allow_html=True)

# Metrics
st.markdown(f"""
<div class="metric-row">
  <div class="mc"><div class="ml">Candidates Indexed</div><div class="mv amber">{st.session_state.candidates_indexed}</div></div>
  <div class="mc"><div class="ml">Jobs Screened</div><div class="mv blue">{st.session_state.jobs_screened}</div></div>
  <div class="mc"><div class="ml">Shortlisted</div><div class="mv green">{st.session_state.hired}</div></div>
  <div class="mc"><div class="ml">Avg ATS Score</div><div class="mv red">72</div></div>
</div>""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 📂 Upload Resumes")
    uploaded = st.file_uploader("Upload PDF/DOCX resumes", type=["pdf","docx","txt"], accept_multiple_files=True)
    if uploaded and st.button("Index Resumes"):
        for f in uploaded:
            with st.spinner(f"Indexing {f.name}..."):
                try:
                    resp = requests.post(f"{API_BASE}/upload-resume", files={"file": (f.name, f, f.type)}, timeout=60)
                    if resp.status_code == 200:
                        st.success(f"✅ {resp.json().get('name','?')} indexed")
                        st.session_state.candidates_indexed += 1
                    else:
                        st.warning(f"⚠️ {f.name}: {resp.text}")
                except Exception:
                    st.info(f"📝 {f.name} — Demo: would be indexed via API")
                    st.session_state.candidates_indexed += 1

    st.markdown("---")
    st.markdown("### 🔍 Semantic Search")
    search_q = st.text_input("Search candidates", placeholder="Python developer with 5 years...")
    if search_q and st.button("Search"):
        try:
            r = requests.post(f"{API_BASE}/search", json={"query": search_q, "top_k": 5}, timeout=10).json()
            st.json(r)
        except Exception:
            st.info("Demo mode — connect the API to search live candidates.")

    st.markdown("---")
    st.markdown("""
    <div style="font-size:11px;color:#4B5563;font-family:'JetBrains Mono',monospace;">
    Built by <span style="color:#F59E0B;">Basant Yadav</span><br>
    github.com/BasantYadav51
    </div>""", unsafe_allow_html=True)

# Main
col1, col2 = st.columns([1, 1], gap="medium")

with col1:
    st.markdown('<div class="section-label">Job Description</div>', unsafe_allow_html=True)
    job_title = st.text_input("Job Title", placeholder="e.g. Senior ML Engineer", label_visibility="collapsed")
    job_title = job_title or st.text_input("", value="Senior ML Engineer", label_visibility="collapsed")
    jd_text = st.text_area("Job Description", height=180, label_visibility="collapsed",
        placeholder="Paste the full job description here...")
    top_k = st.slider("Shortlist Top-N candidates", 3, 10, 5)

    if st.button("🚀 Run AI Screening Pipeline", use_container_width=True):
        if not jd_text.strip():
            st.warning("Please enter a job description.")
        else:
            with st.spinner("Running multi-agent pipeline..."):
                try:
                    resp = requests.post(f"{API_BASE}/screen", json={
                        "job_title": job_title, "job_description": jd_text, "top_k": top_k
                    }, timeout=180)
                    if resp.status_code == 200:
                        st.session_state.results = resp.json()
                    else:
                        raise Exception(resp.text)
                except Exception:
                    # Demo mode fallback
                    st.session_state.results = {
                        "ranked_candidates": [
                            {"id":"c1","name":"Priya Sharma","current_role":"ML Engineer","ats_score":88,
                             "skill_match_score":91,"experience_score":85,"education_score":90,
                             "composite_score":88.7,"rank":1,"shortlisted":True,
                             "matched_skills":["Python","TensorFlow","LangChain","RAG","FastAPI"],
                             "missing_skills":["Kubernetes"],"strengths":["Strong ML background","RAG experience"],
                             "weaknesses":["Limited k8s"],},
                            {"id":"c2","name":"Rahul Verma","current_role":"Data Scientist","ats_score":79,
                             "skill_match_score":82,"experience_score":75,"education_score":80,
                             "composite_score":79.5,"rank":2,"shortlisted":True,
                             "matched_skills":["Python","PyTorch","NLP","Transformers"],
                             "missing_skills":["LangChain","FastAPI"],"strengths":["Deep DL knowledge"],
                             "weaknesses":["Limited LLM experience"],},
                            {"id":"c3","name":"Ankit Gupta","current_role":"AI Engineer","ats_score":74,
                             "skill_match_score":76,"experience_score":80,"education_score":75,
                             "composite_score":76.1,"rank":3,"shortlisted":True,
                             "matched_skills":["Python","OpenAI","Vector DBs","Docker"],
                             "missing_skills":["TensorFlow","Fine-tuning"],"strengths":["Strong API skills"],
                             "weaknesses":["Limited model training exp"],},
                        ],
                        "hiring_recommendations": [
                            {"candidate_id":"c1","name":"Priya Sharma","decision":"STRONG_HIRE","confidence":92,
                             "culture_fit_score":88,"growth_potential":"high",
                             "reasoning":"Excellent match — RAG and LangChain skills directly align."},
                            {"candidate_id":"c2","name":"Rahul Verma","decision":"HIRE","confidence":78,
                             "culture_fit_score":80,"growth_potential":"high",
                             "reasoning":"Strong DL background, would ramp up on LLM stack quickly."},
                            {"candidate_id":"c3","name":"Ankit Gupta","decision":"HOLD","confidence":65,
                             "culture_fit_score":72,"growth_potential":"medium",
                             "reasoning":"Good infra skills but gaps in model development."},
                        ],
                        "interview_questions": {
                            "c1": {"technical_questions":[
                                {"question":"Explain how you would design a RAG pipeline for enterprise documents.","competency":"RAG","difficulty":"hard"},
                                {"question":"How do you handle context window limits in long-document LLM tasks?","competency":"LLM Engineering","difficulty":"medium"},
                            ]},
                        }
                    }
                    st.info("📊 Showing demo results — connect the API for live screening.")
                st.session_state.jobs_screened += 1
                st.session_state.hired += len([c for c in st.session_state.results.get("ranked_candidates",[]) if c.get("shortlisted")])

with col2:
    st.markdown('<div class="section-label">Shortlisted Candidates</div>', unsafe_allow_html=True)
    results = st.session_state.results

    if results:
        ranked = results.get("ranked_candidates", [])
        recommendations = {r["candidate_id"]: r for r in results.get("hiring_recommendations", [])}

        for c in ranked:
            rec = recommendations.get(c["id"], {})
            decision = rec.get("decision", "HOLD")
            card_cls = "hire" if "HIRE" in decision else ("reject" if decision == "REJECT" else "hold")
            badge_cls = "pill-green" if "HIRE" in decision else ("pill-red" if decision == "REJECT" else "pill-amber")
            ats = c.get("ats_score", 0)
            bar_color = "#10B981" if ats >= 80 else ("#F59E0B" if ats >= 60 else "#EF4444")
            matched = " ".join(f'<span class="pill pill-blue">{s}</span>' for s in c.get("matched_skills",[])[:4])
            missing = " ".join(f'<span class="pill pill-red">{s}</span>' for s in c.get("missing_skills",[])[:3])

            st.markdown(f"""
            <div class="cand-card {card_cls}">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div>
                  <div class="cand-name">#{c.get("rank")} {c.get("name","Unknown")}</div>
                  <div class="cand-sub">{c.get("current_role","")}</div>
                </div>
                <div>
                  <span class="pill {badge_cls}">{decision}</span>
                  <span style="font-size:13px;font-weight:700;color:#E8E8F0;font-family:'JetBrains Mono',monospace;margin-left:8px;">
                    {c.get("composite_score",0):.0f}/100
                  </span>
                </div>
              </div>
              <div style="margin-top:10px;">
                <div style="display:flex;justify-content:space-between;font-size:11px;color:#6B7280;margin-bottom:2px;">
                  <span>ATS Score</span><span>{ats}/100</span>
                </div>
                <div class="score-bar-bg"><div class="score-bar" style="width:{ats}%;background:{bar_color};"></div></div>
              </div>
              <div style="margin-top:8px;">{matched}</div>
              <div style="margin-top:4px;font-size:11px;color:#6B7280;">{rec.get("reasoning","")[:100]}...</div>
            </div>""", unsafe_allow_html=True)

            with st.expander(f"📋 Interview Questions — {c.get('name','')}"):
                qs = results.get("interview_questions", {}).get(c["id"], {})
                for cat, items in qs.items() if qs else []:
                    st.markdown(f"**{cat.replace('_', ' ').title()}**")
                    for q in items if isinstance(items, list) else []:
                        st.markdown(f"- {q.get('question', q) if isinstance(q, dict) else q}")
    else:
        st.markdown("""
        <div style="background:#0F1117;border:1px solid #1C1F2E;border-radius:10px;padding:24px;text-align:center;color:#4B5563;">
          Upload resumes, enter a JD, and click <b style="color:#F59E0B;">Run AI Screening Pipeline</b> to see shortlisted candidates here.
        </div>""", unsafe_allow_html=True)

st.markdown("""
<div class="footer">
  AI Recruitment & Talent Intelligence · Built by <span style="color:#F59E0B;">Basant Yadav</span> ·
  <a href="https://github.com/BasantYadav51/ai-recruitment">github.com/BasantYadav51/ai-recruitment</a>
</div>""", unsafe_allow_html=True)
