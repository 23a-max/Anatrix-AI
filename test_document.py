
from document_utils import extract_text, split_text

print("Document utilities imported successfully!")
print("Text splitting test:")

sample_text = "Anatrix-AI " * 1000
chunks = split_text(sample_text)

print("Total chunks:", len(chunks))
print("First chunk length:", len(chunks[0]))
