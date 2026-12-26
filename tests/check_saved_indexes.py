from pathlib import Path
import json
import faiss
import numpy as np

root=Path(__file__).resolve().parents[1]/"vector_store"
for name in ("corpus","demo"):
    path=root/name
    meta=json.loads((path/"metadata.json").read_text())
    matrix=np.load(path/"vectors.npy")
    index=faiss.read_index(str(path/"index.faiss"))
    assert index.ntotal==len(meta["records"])==len(matrix)
    assert index.d==matrix.shape[1]==meta["dimension"]
    assert np.allclose(index.reconstruct_n(0,index.ntotal),matrix)
    print(f"PASS: {name}, {index.ntotal} rows x {index.d} dimensions.")
