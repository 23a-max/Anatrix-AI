
from document_utils import (
    split_text,
    create_embeddings,
    semantic_search
)

document = """
Anatrix-AI is an intelligent chatbot application.

The application uses Groq to generate AI responses.

The system stores conversation history using SQLite.

Document processing allows users to upload PDF files.

The application helps users understand information
from uploaded documents.

The system can improve productivity by reducing
the time required to find relevant information.
"""

chunks = split_text(
    document,
    chunk_size=150,
    overlap=30
)

print("Document chunks:", len(chunks))

print("\nGenerating embeddings...")

embeddings = create_embeddings(chunks)

print("Embedding shape:", embeddings.shape)

question = "How does this application save users time?"

print("\nQuestion:", question)

results = semantic_search(
    question,
    chunks,
    embeddings,
    top_k=3
)

for result in results:
    print("\nSimilarity:", round(result["score"], 4))
    print("Passage:", result["text"])

print("\nSemantic search test completed!")
