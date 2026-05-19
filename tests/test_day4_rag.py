from src.rag import (
    load_markdown_documents,
    split_documents,
    build_vector_store,
    retrieve_context,
    format_retrieved_context
)


if __name__ == "__main__":
    print("Loading markdown documents...")
    docs = load_markdown_documents()
    print(f"Loaded documents: {len(docs)}")

    print("\nSplitting documents...")
    chunks = split_documents(docs)
    print(f"Created chunks: {len(chunks)}")

    print("\nBuilding vector store...")
    vector_store = build_vector_store(force_rebuild=True)
    print("Vector store built successfully.")

    print("\nRetrieving context...")
    query = "How should I improve my resume for an AI Engineer Intern role?"
    retrieved_docs = retrieve_context(query=query, k=3)

    print(f"Retrieved chunks: {len(retrieved_docs)}")

    print("\nFormatted context:")
    print(format_retrieved_context(retrieved_docs))