"""Whitespace-token windows with reproducible zero-based offsets."""
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source_id: str
    filename: str
    page: int
    start_word: int
    end_word: int  # exclusive
    text: str

    def to_dict(self):
        return asdict(self)


def chunk_text(text, source_id, filename, page, size=40, overlap=10):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require size > 0 and 0 <= overlap < size.")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size-overlap):
        end = min(start+size, len(words))
        chunks.append(Chunk(f"{source_id}:p{page}:w{start}", source_id, filename,
                            page, start, end, " ".join(words[start:end])))
        if end == len(words):
            break
    return chunks
