"""
Resume Ingestion — PDF/DOCX parsing + metadata extraction
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import re
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
import json

META_SYSTEM = """Extract candidate metadata from resume text. Return ONLY JSON:
{
  "name": string,
  "email": string | null,
  "phone": string | null,
  "location": string | null,
  "years_experience": int,
  "current_role": string | null,
  "education": string | null,
  "skills": [string],
  "certifications": [string]
}"""

def extract_text_from_pdf(file_path: str) -> str:
    pages = PyPDFLoader(file_path).load()
    return "\n\n".join(p.page_content for p in pages)

def extract_text_from_docx(file_path: str) -> str:
    import docx2txt
    return docx2txt.process(file_path)

def extract_resume_text(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(file_path)
    elif ext == ".txt":
        with open(file_path) as f:
            return f.read()
    else:
        raise ValueError(f"Unsupported resume format: {ext}")

def extract_candidate_metadata(resume_text: str) -> dict:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    resp = llm.invoke([
        SystemMessage(content=META_SYSTEM),
        HumanMessage(content=resume_text[:4000])
    ])
    try:
        return json.loads(resp.content.strip().strip("```json").strip("```"))
    except Exception:
        return {"name": "Unknown", "email": None, "phone": None, "location": None,
                "years_experience": 0, "current_role": None, "education": None,
                "skills": [], "certifications": []}
