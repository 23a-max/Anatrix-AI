
from io import BytesIO

import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. EMBEDDING MODEL
# ==========================================

_embedding_model = None


def get_embedding_model():
    """
    Load the embedding model only once.
    """

    global _embedding_model

    if _embedding_model is None:
        print("Loading Anatrix-AI embedding model...")

        _embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Embedding model loaded successfully!")

    return _embedding_model


# ==========================================
# 2. DOCUMENT TEXT EXTRACTION
# ==========================================

def extract_text(uploaded_file):
    """
    Extract text from PDF or TXT files.
    """

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):

        pdf_reader = PdfReader(
            BytesIO(uploaded_file.getvalue())
        )

        text = ""

        for page in pdf_reader.pages:
            text += (page.extract_text() or "") + "\n"

        return text.strip()

    elif file_name.endswith(".txt"):

        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="replace"
        ).strip()

    raise ValueError("Only PDF and TXT files are supported.")


# ==========================================
# 3. TEXT CHUNKING
# ==========================================

def split_text(text, chunk_size=800, overlap=120):
    """
    Divide document text into smaller overlapping chunks.
    """

    if chunk_size <= overlap:
        raise ValueError(
            "Chunk size must be greater than overlap."
        )

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        # Try to finish at a word boundary
        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - overlap

    return chunks


# ==========================================
# 4. CREATE EMBEDDINGS
# ==========================================

def create_embeddings(chunks):
    """
    Convert document chunks into normalized vectors.
    """

    if not chunks:
        return np.empty((0, 384), dtype=np.float32)

    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings


# ==========================================
# 5. SEMANTIC SEARCH
# ==========================================

def semantic_search(
    question,
    chunks,
    embeddings,
    top_k=3
):
    """
    Retrieve the most relevant document chunks
    using cosine similarity.
    """

    if not chunks or embeddings is None:
        return []

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunks and embeddings must have matching lengths."
        )

    model = get_embedding_model()

    # Convert user question into an embedding
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )[0]

    # Calculate cosine similarity
    similarities = np.dot(
        embeddings,
        question_embedding
    )

    # Get the highest-scoring chunks
    best_indices = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in best_indices:

        results.append({
            "text": chunks[index],
            "score": float(similarities[index])
        })

    return results
