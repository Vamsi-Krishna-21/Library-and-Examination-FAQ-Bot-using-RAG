"""Cosine search using normalized embeddings and FAISS IndexFlatIP."""
import json
from pathlib import Path
import numpy as np
from chunking import Chunk


class VectorStore:
    def __init__(self, chunks, embedder, engine="faiss"):
        if not chunks:
            raise ValueError("Cannot index an empty corpus.")
        self.chunks = list(chunks)
        self.embedder = embedder
        self.engine = engine
        self.vectors = embedder.encode([c.text for c in self.chunks])
        if engine == "faiss":
            import faiss
            self.index = faiss.IndexFlatIP(self.vectors.shape[1])
            self.index.add(self.vectors)
        elif engine != "numpy":
            raise ValueError("Unknown search engine")

    def search(self, query, k=4):
        if not query.strip():
            return []
        q = self.embedder.encode([query])
        k = min(max(1, k), len(self.chunks))
        if self.engine == "faiss":
            scores, ids = self.index.search(q, k)
            pairs = zip(ids[0], scores[0])
        else:
            scores = self.vectors @ q[0]
            ids = np.argsort(-scores, kind="stable")[:k]
            pairs = ((i, scores[i]) for i in ids)
        return [{"score": float(score), **self.chunks[int(i)].to_dict()}
                for i, score in pairs if i >= 0]

    def save(self, path):
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        np.save(path/"vectors.npy", self.vectors)
        (path/"metadata.json").write_text(json.dumps({
            "embedding_mode": self.embedder.mode, "engine": self.engine,
            "dimension": self.vectors.shape[1],
            "records": [c.to_dict() for c in self.chunks]
        }, indent=2), encoding="utf-8")
        if self.engine == "faiss":
            import faiss
            faiss.write_index(self.index, str(path/"index.faiss"))
