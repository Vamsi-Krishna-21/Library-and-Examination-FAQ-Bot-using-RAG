# Chunking experiment

The original demonstration text is in `chunking_demo.txt` and contains exactly 100 whitespace-separated words. It is separate from the chatbot corpus.

Window size = 40 words; overlap = 10 words; stride = 40 − 10 = 30.

| Chunk | Start offset (0-based) | End (exclusive) | Word numbers (1-based) |
|---|---:|---:|---|
| 1 | 0 | 40 | 1–40 |
| 2 | 30 | 70 | 31–70 |
| 3 | 60 | 100 | 61–100 |

The boundary sentence begins “Overdue books may prevent additional borrowing until students settle fines; students seeking journals can use computers near the information desk.” It starts at offset 30 and ends at offset 50 (exclusive). Chunk 1 ends after “fines;” and therefore cuts the sentence. Chunk 2 contains the complete sentence because it starts ten words before chunk 1 ends. This illustrates why overlap can preserve meaning lost at a fixed window boundary.

The executed evaluation verifies the three start offsets, sizes and both adjacent overlaps. The exact chunks and offsets are in `chunking_demo.json`. The three demonstration vector records and their ranked query results appear in `vector_inspection.json`.
