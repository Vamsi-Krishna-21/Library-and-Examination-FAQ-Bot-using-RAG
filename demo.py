"""Build indexes and write the assignment's chunking / retrieval demonstrations."""
import argparse
import json
from pathlib import Path
from config import ROOT, REPORTS
from chunking import chunk_text
from ingestion import ingest
from embeddings import Embedder
from retriever import VectorStore
from rag import GENERAL_LEAVE, answer_question

DEMO_TEXT = """The campus library welcomes students who want quiet study spaces. Readers may consult reference books inside the designated reading area. Borrowers should check the due date printed on each receipt. Overdue books may prevent additional borrowing until students settle fines; students seeking journals can use computers near the information desk. Staff members explain catalogue searches during regular library opening hours. Before leaving the building everyone must return borrowed reading materials. Group study rooms support collaborative learning and require advance reservations. Students should keep shared spaces tidy and respect other readers. Library feedback helps staff improve services for all campus users."""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["semantic","offline"], default="semantic")
    parser.add_argument("--engine", choices=["faiss","numpy"], default="faiss")
    args = parser.parse_args()
    chunks, manifest = ingest(manifest_path=ROOT/"manifest.csv")
    if any(r["extraction_status"] != "extracted" for r in manifest):
        raise RuntimeError("Incomplete ingestion")
    embedder = Embedder(args.mode)
    full = VectorStore(chunks, embedder, args.engine)
    full.save(ROOT/"vector_store"/"corpus")
    assert len(DEMO_TEXT.split()) == 100
    samples = chunk_text(DEMO_TEXT, "DEMO-01", "chunking_demo.txt", 1)
    demo = VectorStore(samples, embedder, args.engine)
    demo.save(ROOT/"vector_store"/"demo")
    REPORTS.mkdir(exist_ok=True)
    (REPORTS/"chunking_demo.txt").write_text(DEMO_TEXT+"\n", encoding="utf-8")
    (REPORTS/"chunking_demo.json").write_text(json.dumps([c.to_dict() for c in samples], indent=2),encoding="utf-8")
    query = "How can students reserve group study rooms?"
    result = demo.search(query, k=3)
    (REPORTS/"vector_inspection.json").write_text(json.dumps({
        "mode":args.mode,"engine":args.engine,"query":query,"records": result
    }, indent=2), encoding="utf-8")
    comparison = answer_question("How many days of personal leave can students take per semester?", full)
    (REPORTS/"leave_comparison.json").write_text(json.dumps({
        "mode":args.mode,"engine":args.engine,"general_answer":GENERAL_LEAVE,
        "grounded_answer":comparison
    }, indent=2), encoding="utf-8")
    print(f"Indexed {len(chunks)} corpus chunks and {len(samples)} demonstration chunks.")

if __name__ == "__main__":
    main()
