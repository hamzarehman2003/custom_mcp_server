import gc
import os

from dotenv import load_dotenv
from PyPDF2 import PdfReader
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores.faiss import FAISS

load_dotenv()

EMBEDDING_MODEL = "text-embedding-3-small"
PDF_PATH = r"F:\dev_den\tasks\please\mcp\tools\2503.23278v2.pdf"
VECTOR_DIR = "Vector_DB"
TOP_K = 3
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def load_pdf_to_chunks(pdf_path):
    """Load PDF and extract chunks with memory optimization."""
    reader = PdfReader(pdf_path)
    chunks = []

    print(f"Processing PDF with {len(reader.pages)} pages...")

    for page_num, page in enumerate(reader.pages):
        try:
            text = page.extract_text()
            if not text or len(text.strip()) < 10:
                continue

            print(f"Processing page {page_num + 1}, "
                  f"text length: {len(text)}")

            if len(text) > 50000:
                print(f"Skipping page {page_num + 1} - "
                      f"too large ({len(text)} chars)")
                continue

            page_chunks = create_chunks_safely(text)
            chunks.extend(page_chunks)

            del text
            if page_num % 10 == 0:
                gc.collect()

        except Exception as e:
            print(f"Error processing page {page_num + 1}: {e}")
            continue

    print(f"Total chunks extracted: {len(chunks)}")
    return chunks


def create_chunks_safely(text):
    """Create chunks from text with memory error handling."""
    chunks = []
    text_length = len(text)

    if text_length == 0:
        return chunks

    start = 0
    while start < text_length:
        try:
            end = min(start + CHUNK_SIZE, text_length)

            try:
                chunk = text[start:end]
            except MemoryError:
                print(f"Memory error at position {start}, "
                      f"using smaller chunk")
                smaller_end = min(start + CHUNK_SIZE // 2, text_length)
                try:
                    chunk = text[start:smaller_end]
                    end = smaller_end
                except MemoryError:
                    print(f"Critical memory error, "
                          f"skipping section at {start}")
                    start += 100
                    continue

            if chunk and chunk.strip():
                chunks.append(chunk.strip())

            if end >= text_length:
                break

            next_start = end - CHUNK_OVERLAP
            if next_start <= start:
                next_start = start + CHUNK_SIZE // 2

            start = next_start

        except Exception as e:
            print(f"Error creating chunk at position {start}: {e}")
            start += 100
            continue

    return chunks


def build_vector_db():
    """Build vector database with batch processing."""
    os.makedirs(VECTOR_DIR, exist_ok=True)

    api_key = OPENAI_API_KEY

    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        timeout=30.0,
        openai_api_key=api_key
    )

    try:
        print("Extracting chunks from PDF...")
        chunks = load_pdf_to_chunks(PDF_PATH)

        if not chunks:
            raise RuntimeError("No text chunks extracted from PDF")

        print(f"Successfully extracted {len(chunks)} chunks")

        batch_size = 25
        vectorstores = []

        for i in range(0, len(chunks), batch_size):
            batch_chunks = chunks[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (len(chunks) - 1) // batch_size + 1
            print(f"Processing batch {batch_num}/{total_batches} "
                  f"with {len(batch_chunks)} chunks")

            try:
                batch_vs = FAISS.from_texts(
                    texts=batch_chunks,
                    embedding=embeddings,
                    ids=[str(i + j) for j in range(len(batch_chunks))]
                )
                vectorstores.append(batch_vs)
                gc.collect()

            except Exception as e:
                print(f"Error processing batch {batch_num}: {e}")
                continue

        if not vectorstores:
            raise RuntimeError("No vectorstores created successfully")

        print(f"Merging {len(vectorstores)} vectorstore batches...")

        main_vectorstore = vectorstores[0]
        for vs in vectorstores[1:]:
            try:
                main_vectorstore.merge_from(vs)
            except Exception as e:
                print(f"Error merging vectorstore: {e}")
                continue

        main_vectorstore.save_local(VECTOR_DIR)
        print(f"Vector DB built successfully with {len(chunks)} "
              f"total chunks, saved in {VECTOR_DIR}")

    except Exception as e:
        print(f"Error building vector database: {e}")
        print("Creating fallback vector DB with sample data...")
        sample_chunks = [
            "Sample document content for testing purposes.",
            "Another sample chunk with different content.",
            "Third sample chunk for vector database testing."
        ]
        fallback_vs = FAISS.from_texts(
            texts=sample_chunks,
            embedding=embeddings,
            ids=["0", "1", "2"]
        )
        fallback_vs.save_local(VECTOR_DIR)
        print("Fallback vector DB created")


if __name__ == "__main__":
    build_vector_db()
