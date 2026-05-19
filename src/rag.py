from pathlib import Path
from typing import List, Dict, Any

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from src.config import (
    GEMINI_API_KEY,
    GEMINI_EMBEDDING_MODEL,
    KNOWLEDGE_BASE_DIR,
    CHROMA_DIR
)


COLLECTION_NAME = "careermate_knowledge_base"


def get_embedding_model() -> GoogleGenerativeAIEmbeddings:
    """
    Create Gemini embedding model for converting text into vectors.
    """
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Please add it to your .env file."
        )

    return GoogleGenerativeAIEmbeddings(
        model=GEMINI_EMBEDDING_MODEL,
        google_api_key=GEMINI_API_KEY
    )


def load_markdown_documents(kb_dir: Path = KNOWLEDGE_BASE_DIR) -> List[Document]:
    """
    Load all markdown files from the knowledge base directory.

    Returns:
        List of LangChain Document objects.
    """
    documents = []

    if not kb_dir.exists():
        raise FileNotFoundError(f"Knowledge base directory not found: {kb_dir}")

    markdown_files = list(kb_dir.glob("*.md"))

    if not markdown_files:
        raise FileNotFoundError(f"No markdown files found in: {kb_dir}")

    for file_path in markdown_files:
        text = file_path.read_text(encoding="utf-8")

        if not text.strip():
            continue

        doc = Document(
            page_content=text,
            metadata={
                "source": file_path.name,
                "path": str(file_path)
            }
        )
        documents.append(doc)

    return documents


def split_documents(documents: List[Document]) -> List[Document]:
    """
    Split long documents into smaller chunks for retrieval.

    chunk_size:
        Maximum characters per chunk.

    chunk_overlap:
        Overlap between chunks to avoid losing context across boundaries.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n## ", "\n### ", "\n\n", "\n", ". ", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)
    return chunks


def build_vector_store(force_rebuild: bool = False) -> Chroma:
    """
    Build or load a persistent Chroma vector store.

    Args:
        force_rebuild:
            If True, delete existing collection and rebuild from markdown files.

    Returns:
        Chroma vector store.
    """
    embeddings = get_embedding_model()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    if force_rebuild:
        try:
            vector_store.delete_collection()
        except Exception:
            pass

        vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(CHROMA_DIR)
        )

    existing_count = vector_store._collection.count()

    if existing_count == 0:
        documents = load_markdown_documents()
        chunks = split_documents(documents)

        vector_store.add_documents(chunks)

    return vector_store


def retrieve_context(query: str, k: int = 4) -> List[Dict[str, Any]]:
    """
    Retrieve relevant chunks from ChromaDB for a query.

    Args:
        query: User query or system query.
        k: Number of chunks to retrieve.

    Returns:
        List of dictionaries containing content and metadata.
    """
    if not query or not query.strip():
        raise ValueError("Query is empty.")

    vector_store = build_vector_store(force_rebuild=False)

    docs = vector_store.similarity_search(query, k=k)

    results = []

    for doc in docs:
        results.append({
            "content": doc.page_content,
            "metadata": doc.metadata
        })

    return results


def format_retrieved_context(retrieved_docs: List[Dict[str, Any]]) -> str:
    """
    Convert retrieved documents into a single context string for prompting.
    """
    if not retrieved_docs:
        return ""

    formatted_chunks = []

    for index, item in enumerate(retrieved_docs, start=1):
        source = item.get("metadata", {}).get("source", "unknown")
        content = item.get("content", "")

        formatted_chunks.append(
            f"[Context {index} | Source: {source}]\n{content}"
        )

    return "\n\n".join(formatted_chunks)