"""
Recruitment RAG Pipeline — FAISS + BM25 hybrid retrieval
Author: Basant Yadav | github.com/BasantYadav51/ai-recruitment
"""

import json
import hashlib
from pathlib import Path
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain.schema import Document


class RecruitmentRAG:
    """Hybrid RAG: BM25 (40%) + Dense FAISS (60%) over resume corpus."""

    INDEX_DIR = "./faiss_resume_index"

    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-large-en-v1.5",
            encode_kwargs={"normalize_embeddings": True}
        )
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)
        self.vectorstore = None
        self.all_docs: list[Document] = []
        self.candidate_registry: dict = {}
        self._load_index()

    def ingest_resume(self, resume_text: str, candidate_meta: dict) -> str:
        """Index a single resume and register the candidate."""
        cid = hashlib.md5(resume_text[:200].encode()).hexdigest()[:10]
        candidate_meta["id"] = cid
        self.candidate_registry[cid] = candidate_meta

        doc = Document(
            page_content=resume_text,
            metadata={**candidate_meta, "candidate_id": cid}
        )
        chunks = self.splitter.split_documents([doc])
        self.all_docs.extend(chunks)

        if self.vectorstore is None:
            self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        else:
            self.vectorstore.add_documents(chunks)

        self._save_index()
        return cid

    def search(self, query: str, k: int = 10) -> list[dict]:
        """Hybrid search: returns top-k unique candidates."""
        if not self.vectorstore or not self.all_docs:
            return []

        dense = self.vectorstore.as_retriever(search_kwargs={"k": k * 2})
        bm25 = BM25Retriever.from_documents(self.all_docs)
        bm25.k = k * 2

        ensemble = EnsembleRetriever(
            retrievers=[dense, bm25], weights=[0.6, 0.4]
        )
        results = ensemble.invoke(query)

        seen, candidates = set(), []
        for doc in results:
            cid = doc.metadata.get("candidate_id")
            if cid and cid not in seen:
                seen.add(cid)
                meta = self.candidate_registry.get(cid, {})
                candidates.append({
                    **meta,
                    "id": cid,
                    "resume_text": doc.page_content,
                    "relevance_snippet": doc.page_content[:300],
                })
                if len(candidates) >= k:
                    break
        return candidates

    def _save_index(self):
        if self.vectorstore:
            Path(self.INDEX_DIR).mkdir(exist_ok=True)
            self.vectorstore.save_local(self.INDEX_DIR)
            with open(f"{self.INDEX_DIR}/registry.json", "w") as f:
                json.dump(self.candidate_registry, f)

    def _load_index(self):
        if Path(f"{self.INDEX_DIR}/index.faiss").exists():
            self.vectorstore = FAISS.load_local(
                self.INDEX_DIR, self.embeddings,
                allow_dangerous_deserialization=True
            )
            reg_path = Path(f"{self.INDEX_DIR}/registry.json")
            if reg_path.exists():
                with open(reg_path) as f:
                    self.candidate_registry = json.load(f)
