"""RAG search helper: loads FAISS and returns an answer from context."""

import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from tools.web_search import mcp

load_dotenv()


def _load_faiss(index_dir: str):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", api_key=api_key)
    return FAISS.load_local(index_dir, embeddings, allow_dangerous_deserialization=True)

@mcp.tool()
def rag_search(query: str, index_dir: str = "./vector_db", k: int = 4) -> Dict[str, Any]:
    if os.path.isfile(index_dir):
        index_dir = os.path.dirname(index_dir)

    faiss_path = os.path.join(index_dir, "index.faiss")
    pkl_path = os.path.join(index_dir, "index.pkl")
    if not (os.path.isfile(faiss_path) and os.path.isfile(pkl_path)):
        return {
            "tool": "rag_search",
            "answer": f"FAISS index not found at {index_dir}. Expecting index.faiss and index.pkl.",
            "sources": [],
        }

    vs = _load_faiss(index_dir)
    docs = vs.similarity_search(query, k=k)

    sources: List[Dict[str, str]] = []
    context_chunks: List[str] = []
    for d in docs:
        src = d.metadata.get("source", "unknown") if hasattr(d, "metadata") else "unknown"
        txt = d.page_content if hasattr(d, "page_content") else str(d)
        sources.append({"source": src, "content": txt})
        context_chunks.append(f"Source: {src}\n{txt}")

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    system_msg = (
        "You are a retrieval assistant. Answer ONLY using the provided context. "
        "If the answer is not present, say you don't know."
    )
    context_text = "\n\n---\n\n".join(context_chunks)
    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": f"Question: {query}\n\nContext:\n{context_text}"},
    ]
    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.2,
        )
        answer = completion.choices[0].message.content
    except Exception as e:
        answer = f"Failed to generate answer from context: {e}"

    return {
        "tool": "rag_search",
        "answer": answer,
        "sources": sources,
        "index_dir": index_dir,
    }

