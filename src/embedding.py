"""Build the embedding index for the CT RAG chatbot.

Reads the documents in docs/, splits them into chunks, embeds each chunk with
a local multilingual sentence-transformers model and saves everything into a
single numpy .npz file:

    embeddings  float32 array, shape (n_chunks, dim), L2-normalised
    texts       str array, shape (n_chunks,), the chunk text
    sources     str array, shape (n_chunks,), file the chunk came from
    model       str, name of the embedding model (queries must use the same one)

Usage:
    python src/embedding.py      # from the project root
"""

import re
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent.parent  # project root
DOCS_DIR = BASE_DIR / "docs"
OUTPUT_FILE = BASE_DIR / "embeddings.npz"

# The German consent form is a scanned PDF without a text layer, so we read
# its transcribed .txt version instead. The English guide is a normal PDF.
DOCUMENTS = [
    DOCS_DIR / "ct_aufklaerungsbogen.txt",
    DOCS_DIR / "how-to-prepare-your-ct-exam.pdf",
    # Written by the team: what happens after the CT (German and English,
    # so questions in either language find it).
    DOCS_DIR / "nach_der_untersuchung.txt",
    # Written by the team: no companions in the room; staff outside but can
    # see and hear the patient.
    DOCS_DIR / "im_untersuchungsraum.txt",
]

# Multilingual model (German + English, cross-lingual retrieval), 384 dims.
# E5 models expect the prefix "passage: " for documents and "query: " for
# user questions.
MODEL_NAME = "intfloat/multilingual-e5-small"
PASSAGE_PREFIX = "passage: "

# Parts of the documents that are not patient information. They only add
# noise to retrieval, so they are cut before chunking. Both dicts hold regular
# expressions; the PDF text has line breaks in odd places, hence the \s+.
# - German form: everything from "Wichtige Fragen" on (the medical
#   questionnaire, doctor's notes, consent and signature sections)
# - English guide: everything from the disclaimer on (disclaimer, copyright)
CUT_FROM = {
    "ct_aufklaerungsbogen.txt": r"^Wichtige Fragen$",
    "how-to-prepare-your-ct-exam.pdf": r"^Disclaimer$",
}
REMOVE_PATTERNS = [
    # Contact details of the institute that issued the German form. Siemon
    # must not give patients another institute's address or phone number.
    r"^CT-MRTinstitut Berlin.*$",
    # Page footer of the English guide, which also splits sentences.
    r"How to Prepare for Your CT Exam\s+Page\s+\d+\s+of\s+\d+\s+"
    r"Copyright©\s*\d{4},\s*RadiologyInfo\.org\s+Reviewed\s+\S+",
    # Links in brackets, e.g. "( https://www.radiologyinfo.org/... )".
    r"\s*\(\s*https?://[^)]*\)",
]

MAX_CHUNK_CHARS = 500  # target maximum chunk size
OVERLAP_CHARS = 150  # carry the last paragraph/sentence over if it is this short


def load_text(path: Path) -> str:
    """Return the raw text of a .txt or .pdf file. PDF pages are separated by a blank line."""
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(path)
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def clean_text(name: str, text: str) -> str:
    """Remove the parts listed in CUT_FROM and REMOVE_PATTERNS."""
    marker = CUT_FROM.get(name)
    if marker:
        match = re.search(marker, text, flags=re.MULTILINE)
        if not match:
            raise ValueError(f"{name}: cut marker {marker!r} not found")
        text = text[: match.start()]
    for pattern in REMOVE_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.MULTILINE)
    return text


def split_sentences(text: str) -> list[str]:
    """Split text after sentence-ending punctuation followed by whitespace."""
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def split_units(text: str) -> list[str]:
    """Split text into paragraphs (blank-line separated).

    Paragraphs longer than MAX_CHUNK_CHARS are split further into sentences,
    so every unit fits into a chunk on its own.
    """
    units = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = " ".join(paragraph.split())  # join wrapped lines
        if not paragraph:
            continue
        if len(paragraph) <= MAX_CHUNK_CHARS:
            units.append(paragraph)
        else:
            units.extend(split_sentences(paragraph))
    return units


def chunk_text(text: str) -> list[str]:
    """Greedily merge paragraphs/sentences into chunks of up to MAX_CHUNK_CHARS.

    When a chunk is full, the next chunk starts with the previous chunk's last
    unit (if it is short enough) so context is not lost at chunk boundaries.
    """
    chunks: list[str] = []
    current: list[str] = []
    for unit in split_units(text):
        if current and len(" ".join(current + [unit])) > MAX_CHUNK_CHARS:
            chunks.append(" ".join(current))
            last = current[-1]
            current = [last] if len(last) <= OVERLAP_CHARS else []
        current.append(unit)
    if current:
        chunks.append(" ".join(current))
    return chunks


def build_index() -> None:
    texts: list[str] = []
    sources: list[str] = []
    for path in DOCUMENTS:
        chunks = chunk_text(clean_text(path.name, load_text(path)))
        texts.extend(chunks)
        sources.extend([path.name] * len(chunks))
        print(f"{path.name}: {len(chunks)} chunks")

    model = SentenceTransformer(MODEL_NAME)
    embeddings = model.encode(
        [PASSAGE_PREFIX + t for t in texts],
        normalize_embeddings=True,  # cosine similarity == dot product
        show_progress_bar=True,
    ).astype(np.float32)

    np.savez(
        OUTPUT_FILE,
        embeddings=embeddings,
        texts=np.array(texts),
        sources=np.array(sources),
        model=np.array(MODEL_NAME),
    )
    print(f"Saved {embeddings.shape} embeddings to {OUTPUT_FILE}")


if __name__ == "__main__":
    build_index()
