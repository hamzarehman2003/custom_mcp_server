import os
import threading
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_openai.chat_models import ChatOpenAI
from langchain_community.vectorstores.faiss import FAISS
from langchain.schema import HumanMessage
from tools.age_tool import mcp

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
EMBEDDING_MODEL = "text-embedding-3-small"
TOP_K = 3

_vectorstore = None
_vectorstore_lock = threading.Lock()


class RAGInput(BaseModel):
    query: str
    use_generation: Optional[bool] = Field(default=True)


class RetrievedPassage(BaseModel):
    passage: str
    score: float


class RAGOutput(BaseModel):
    retrieved: List[RetrievedPassage]
    answer: Optional[str]
    used_generation: bool


def _load_vectorstore():
    """Load existing FAISS index from Vector_DB/ folder only"""
    global _vectorstore
    with _vectorstore_lock:
        if _vectorstore is not None:
            return

        index_dir = "Vector_DB"
        if not os.path.exists(index_dir):
            raise FileNotFoundError(
                f"Vector database directory '{index_dir}' not found. "
                f"Please run 'python qdb.py' first to create the "
                f"vector database."
            )

        index_file = os.path.join(index_dir, "index.faiss")
        meta_file = os.path.join(index_dir, "index.pkl")

        if not os.path.exists(index_file) or not os.path.exists(meta_file):
            available_files = (os.listdir(index_dir)
                               if os.path.exists(index_dir) else [])
            raise FileNotFoundError(
                f"Vector database files not found in '{index_dir}'. "
                f"Expected: index.faiss and index.pkl. "
                f"Available files: {available_files}. "
                f"Please run 'python qdb.py' first to create the "
                f"vector database."
            )

        api_key = OPENAI_API_KEY

        embeddings = OpenAIEmbeddings(
            model=EMBEDDING_MODEL,
            timeout=30.0,
            openai_api_key=api_key
        )

        try:
            print(f"Loading vector database from {index_dir}...")
            _vectorstore = FAISS.load_local(
                index_dir,
                embeddings,
                allow_dangerous_deserialization=True
            )
            print(f"Successfully loaded vector database with "
                  f"{_vectorstore.index.ntotal} vectors")

        except Exception as e:
            raise RuntimeError(
                f"Error loading vector database from '{index_dir}': {e}. "
                f"The database might be corrupted. Please run "
                f"'python qdb.py' to recreate it."
            )


def _retrieve(query: str) -> List[RetrievedPassage]:
    """Retrieve relevant passages from the loaded vector database"""
    if _vectorstore is None:
        raise RuntimeError("Vector database not loaded. "
                           "Call _load_vectorstore() first.")

    try:
        retriever = _vectorstore.as_retriever(search_kwargs={"k": TOP_K})
        docs = retriever.get_relevant_documents(query)

        results = []
        for doc in docs:
            score = getattr(doc, 'metadata', {}).get('score', 0.0)
            results.append(RetrievedPassage(
                passage=doc.page_content,
                score=score
            ))

        return results

    except Exception as e:
        print(f"Error during retrieval: {e}")
        return []


def _generate_answer(query: str, contexts: List[str]) -> str:
    """Generate answer using only the provided context"""
    if not contexts or not any(ctx.strip() for ctx in contexts):
        return "chal bay nahin mila context"

    context_combined = "\n\n".join(contexts)
    prompt = (
        "You must answer **only** using the information in the context below. "
        "Do not use outside knowledge. If the answer is not in the context, "
        "respond with 'chal bay nahin mila context'.\n\n"
        f"Context:\n{context_combined}\n\n"
        f"Question: {query}\nAnswer:"
    )

    try:
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.0,
            timeout=30.0,
        )
        resp = llm.generate([[HumanMessage(content=prompt)]])
        return resp.generations[0][0].message.content

    except Exception as e:
        return f"Error generating answer: {e}"


@mcp.tool()
async def rag_tool(input: RAGInput) -> RAGOutput:
    """
    Search the pre-built vector database and optionally generate answers.

    The vector database must be created first by running 'python qdb.py'.
    """
    try:
        _load_vectorstore()

        retrieved = _retrieve(input.query)

        if not retrieved:
            return RAGOutput(
                retrieved=[],
                answer="chal bay nahin mila context",
                used_generation=True
            )

        answer = None
        used = False

        if input.use_generation:
            contexts = [r.passage for r in retrieved]
            answer = _generate_answer(input.query, contexts)
            used = True

        return RAGOutput(
            retrieved=retrieved,
            answer=answer,
            used_generation=used
        )

    except Exception as e:
        return RAGOutput(
            retrieved=[],
            answer=f"Error: {str(e)}",
            used_generation=False
        )


try:
    _load_vectorstore()
    print("Vector database preloaded successfully")
except Exception as e:
    print(f"Warning: Could not preload vector database: {e}")
    print("Make sure to run 'python qdb.py' first to create the "
          "vector database")
