
from io import BytesIO
from pypdf import PdfReader


def extract_text(uploaded_file):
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
            "utf-8", errors="replace"
        ).strip()

    else:
        raise ValueError("Only PDF and TXT files are supported.")


def split_text(text, chunk_size=4000, overlap=300):
    if chunk_size <= overlap:
        raise ValueError("Chunk size must be greater than overlap.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks
