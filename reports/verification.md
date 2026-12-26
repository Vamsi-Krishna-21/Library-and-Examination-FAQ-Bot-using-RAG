# Verification report

Executed on Python 3.12.16 on 2026-12-26. This is a reproducible small functional test suite, not a production benchmark.

| Configuration | Actual result |
|---|---|
| MiniLM Sentence Transformers + FAISS | 21/21 passed (`evaluation.csv`) |
| Offline word-hashing embeddings + FAISS | 21/21 passed (`evaluation_offline.csv`) |
| Streamlit application, MiniLM + FAISS | AppTest passed: submitted library query and checked answer/citation |
| Streamlit application, offline + FAISS | AppTest passed: submitted library query and checked answer/citation |
| PDF text extraction | 2 pages; all eight policy sentences matched; visually inspected |
| Persisted FAISS index, semantic corpus | 16 rows × 384 dimensions; vector matrix and metadata count match |
| Persisted FAISS index, semantic demonstration | 3 rows × 384 dimensions; vector matrix and metadata count match |

The evaluation includes 14 Q&A cases (12 answerable, one unrelated, one empty) plus 7 ingestion, PDF, chunking and vector metadata checks. The successful NumPy fallback was also exercised during development before the final PDF-body indexing change; the final regression suite was run with FAISS.

## Tested versions

| Dependency | Installed and exercised |
|---|---|
| Python | 3.12.16 |
| PyMuPDF | 1.26.6 |
| numpy | 2.3.5 |
| scikit-learn | 1.8.0 |
| Streamlit | 1.69.0 |
| faiss-cpu | 1.16.1 |
| sentence-transformers | 6.3.0 |
| torch | 2.16.0+cpu |

The CPU-only Torch installation and MiniLM download succeeded. The model was then reused from its local cache. The model weights are not bundled. Some nonessential Streamlit bare-mode and Hugging Face offline-mode logging appears in the smoke-test text files; the tests completed successfully.

## Not verified

- Local Ollama generation was not executed because there was no configured running Ollama model/server. The tested default path is extractive and cited.
- Windows execution and external GitHub deployment were not tested. The project includes Windows commands but was executed on Linux.
- No interactive graphical browser session was used; the actual Streamlit application was exercised programmatically through Streamlit AppTest.
- The small test suite does not establish universal accuracy. It uses authored held-out questions; a plural-matching failure was fixed during development. The final evaluation is therefore a regression suite, not an untouched blind benchmark.
