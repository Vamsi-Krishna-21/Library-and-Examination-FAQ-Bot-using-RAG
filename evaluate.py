"""Execute held-out Q&A cases plus ingestion, chunking and retrieval checks."""
import argparse
import csv
import json
import sys
from config import ROOT, DOCUMENTS, REPORTS
from embeddings import Embedder
from ingestion import extract_pages, ingest
from chunking import chunk_text
from demo import DEMO_TEXT
from retriever import VectorStore
from rag import answer_question, NO_ANSWER


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["semantic","offline"], default="semantic")
    parser.add_argument("--engine", choices=["faiss","numpy"], default="faiss")
    parser.add_argument("--output", default="evaluation.csv")
    args = parser.parse_args()
    rows = []

    def record(test_id, scenario, expected, actual, ok):
        rows.append(dict(test_id=test_id, scenario=scenario, expected=expected,
                         actual=actual, status="PASS" if ok else "FAIL",
                         embedding=args.mode, engine=args.engine))

    chunks, manifest = ingest(manifest_path=ROOT/"manifest.csv")
    record("I01","All registered documents extracted","5 successful",
           str([r["extraction_status"] for r in manifest]),
           len(manifest)==5 and all(r["extraction_status"]=="extracted" for r in manifest))
    pages = extract_pages(DOCUMENTS/"student_handbook.pdf")
    expected_pages = json.loads((DOCUMENTS/"handbook_source.json").read_text())
    for (page,text), expected in zip(pages, expected_pages):
        normalized = " ".join(text.split())
        missing = [line for line in expected["lines"] if line not in normalized]
        record(f"P0{page}",f"PDF page {page} extraction","All source policy sentences present",
               str(missing) if missing else "No missing policy sentences", not missing)
    record("P03","PDF page count","2",str(len(pages)), len(pages)==2)
    samples = chunk_text(DEMO_TEXT,"DEMO-01","chunking_demo.txt",1)
    offsets = [c.start_word for c in samples]
    sizes = [c.end_word-c.start_word for c in samples]
    record("C01","100-word sliding windows","Offsets [0, 30, 60]; sizes [40, 40, 40]",
           f"{offsets}; {sizes}", len(DEMO_TEXT.split())==100 and offsets==[0,30,60] and sizes==[40,40,40])
    overlap = [a.text.split()[-10:]==b.text.split()[:10] for a,b in zip(samples,samples[1:])]
    record("C02","Adjacent 10-word overlaps","[True, True]",str(overlap),overlap==[True,True])
    embedder = Embedder(args.mode)
    store = VectorStore(chunks,embedder,args.engine)
    demo_store = VectorStore(samples,embedder,args.engine)
    hits = demo_store.search("collaborative learning group study rooms",3)
    record("V01","Demo vector metadata","3 records; DEMO-01 page 1; 3 vector rows",
           f"{len(hits)} hits; {[h['chunk_id'] for h in hits]}; {demo_store.vectors.shape}",
           len(hits)==3 and all(h["source_id"]=="DEMO-01" and h["page"]==1 for h in hits)
           and demo_store.vectors.shape[0]==3)
    cases = json.loads((ROOT/"tests/test_questions.json").read_text())
    for case in cases:
        result = answer_question(case["question"], store)
        if case.get("empty"):
            expected = "Input validation"
            ok = result["answer"]=="Please enter a question." and not result["sources"]
        elif case.get("abstain"):
            expected = "Abstention with no citations"
            ok = result["answer"]==NO_ANSWER and not result["sources"]
        else:
            expected = f"{case['contains']} [{case['source']}, p. {case['page']}]"
            ok = case["contains"].lower() in result["answer"].lower() and any(
                s["source_id"]==case["source"] and s["page"]==case["page"] for s in result["sources"])
        record(case["id"],case["question"],expected,result["answer"],ok)
    output = ROOT/args.output
    with output.open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(r["status"]=="PASS" for r in rows)
    print(f"{passed}/{len(rows)} passed; {output.name} ({args.mode}/{args.engine})")
    for row in rows:
        if row["status"]=="FAIL":
            print(row["test_id"], row["actual"])
    return 0 if passed==len(rows) else 1

if __name__=="__main__":
    sys.exit(main())
