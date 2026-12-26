from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCUMENTS = ROOT / "documents"
REPORTS = ROOT / "reports"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
SOURCES = [
    ("LIB-01", "library_rules.txt"),
    ("EXAM-01", "examination_faq.txt"),
    ("SVC-01", "student_services.txt"),
    ("LIB-02", "library_resources.txt"),
    ("HB-01", "student_handbook.pdf"),
]
PUBLICATION_DATE = "2026-01-15"
AUDIENCE = "Fictional enrolled students"
