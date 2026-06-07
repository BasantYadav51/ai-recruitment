"""
NLP Skill Extractor — spaCy + regex based skill mining from resume text
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import re

COMMON_SKILLS = {
    "python","java","javascript","typescript","go","rust","c++","scala",
    "pytorch","tensorflow","keras","scikit-learn","huggingface","transformers",
    "langchain","langgraph","openai","anthropic","llm","rag","vector database",
    "faiss","qdrant","pinecone","weaviate","chromadb",
    "fastapi","django","flask","react","nextjs","nodejs",
    "docker","kubernetes","aws","gcp","azure","terraform","ci/cd",
    "postgresql","mysql","mongodb","redis","elasticsearch",
    "pandas","numpy","matplotlib","seaborn","plotly",
    "nlp","computer vision","deep learning","machine learning","data science",
    "fine-tuning","lora","qlora","prompt engineering","embeddings",
    "git","github","agile","scrum","sql","spark","kafka",
}

def extract_skills(text: str) -> list[str]:
    """Extract technical skills from resume text."""
    text_lower = text.lower()
    found = []
    for skill in COMMON_SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))

def compute_skill_overlap(candidate_skills: list, required_skills: list) -> dict:
    """Compute overlap between candidate skills and JD requirements."""
    cset = {s.lower() for s in candidate_skills}
    rset = {s.lower() for s in required_skills}
    matched = list(cset & rset)
    missing = list(rset - cset)
    extra   = list(cset - rset)
    overlap_pct = round(len(matched) / max(len(rset), 1) * 100, 1)
    return {"matched": matched, "missing": missing, "extra": extra, "overlap_pct": overlap_pct}
