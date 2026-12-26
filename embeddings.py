"""Semantic embeddings by default; explicit offline baseline for testing."""
import numpy as np
from config import MODEL_NAME


class Embedder:
    def __init__(self, mode="semantic"):
        self.mode = mode
        if mode == "semantic":
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(MODEL_NAME)
        elif mode == "offline":
            from sklearn.feature_extraction.text import HashingVectorizer
            self.model = HashingVectorizer(n_features=4096, alternate_sign=False,
                                           norm="l2", stop_words="english",
                                           ngram_range=(1, 2))
        else:
            raise ValueError("Unknown embedding mode")

    def encode(self, texts):
        if self.mode == "semantic":
            vectors = self.model.encode(list(texts), normalize_embeddings=True)
        else:
            vectors = self.model.transform(list(texts)).toarray()
        return np.ascontiguousarray(vectors, dtype=np.float32)
