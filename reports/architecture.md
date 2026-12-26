# RAG architecture and workflow

## Ingestion

```mermaid
flowchart TD
  A[Four TXT files + two-page PDF] --> B[Load and extract pages]
  B --> C[Manifest: ID, date, audience, extraction status]
  B --> D[40-word windows / 10-word overlap]
  D --> E[Embed chunk text]
  E --> F[FAISS IndexFlatIP]
  D --> G[Chunk metadata JSON]
  E --> H[Normalized vector matrix]
```

## Query

```mermaid
flowchart TD
  Q[Student question] --> QE[Same embedding method]
  QE --> VS[FAISS top-k similarity search]
  VS --> M[Resolve chunk IDs and page metadata]
  M --> R[Reconstruct relevant page and select supported sentence]
  R --> C{Enough term evidence?}
  C -->|No| N[Abstain]
  C -->|Yes| A[Extractive answer + source and page]
  A --> O[Optional local Ollama: generated answer + citation]
```

## What is stored between both paths?

| Artifact | Content |
|---|---|
| manifest.csv | filename, source ID, publication date, audience, extraction status, page and chunk counts |
| index.faiss | normalized embedding rows indexed for inner-product similarity |
| vectors.npy | floating-point embedding matrix, useful for inspection and NumPy fallback |
| metadata.json | array of source ID, filename, page, chunk ID, start/end word offsets and text, ordered identically to vector rows |
| Embedding settings | encoder mode, search engine and vector dimension in metadata; semantic model name in config.py |

Normalized embeddings make inner-product similarity equivalent to cosine similarity. Higher values represent closer matches; they are not probabilities. The two indexes are intentionally separate: corpus vs. three-chunk demonstration.
