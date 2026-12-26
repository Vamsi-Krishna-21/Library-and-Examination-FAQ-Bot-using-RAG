"""Extract TXT/PDF pages and emit a manifest with actual extraction status."""
import csv
from pathlib import Path
import fitz
from config import DOCUMENTS, SOURCES, PUBLICATION_DATE, AUDIENCE
from chunking import chunk_text


def extract_pages(path, policy_body_only=False):
    path = Path(path)
    if path.suffix.lower() == ".txt":
        return [(1, path.read_text(encoding="utf-8"))]
    if path.suffix.lower() == ".pdf":
        with fitz.open(path) as doc:
            # The original handbook uses a fixed layout. Only its policy body
            # is indexed; raw page extraction remains available for verification.
            clip = fitz.Rect(0, 230, 595, 730) if policy_body_only and path.name == "student_handbook.pdf" else None
            return [(i, p.get_text("text", sort=True, clip=clip)) for i, p in enumerate(doc, 1)]
    raise ValueError(f"Unsupported file: {path.name}")


def ingest(directory=DOCUMENTS, manifest_path=None):
    chunks, manifest = [], []
    for sid, filename in SOURCES:
        row = dict(filename=filename, source_id=sid, publication_date=PUBLICATION_DATE,
                   allowed_audience=AUDIENCE, extraction_status="", pages=0, chunks=0)
        try:
            pages = extract_pages(Path(directory)/filename, policy_body_only=True)
            row["pages"] = len(pages)
            if not pages or any(not text.strip() for _, text in pages):
                raise ValueError("Empty page; OCR is not supported.")
            for page, text in pages:
                parts = chunk_text(text, sid, filename, page)
                chunks.extend(parts)
                row["chunks"] += len(parts)
            row["extraction_status"] = "extracted"
        except (OSError, RuntimeError, ValueError) as exc:
            row["extraction_status"] = f"error: {exc}"
        manifest.append(row)
    if manifest_path is not None:
        with open(manifest_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest[0]))
            writer.writeheader()
            writer.writerows(manifest)
    return chunks, manifest
