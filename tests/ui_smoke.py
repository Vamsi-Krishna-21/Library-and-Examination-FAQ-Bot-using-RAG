"""Streamlit AppTest smoke test: python tests/ui_smoke.py [--offline]."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

parser=argparse.ArgumentParser()
parser.add_argument("--offline",action="store_true")
args=parser.parse_args()
app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=60)
app.run()
if args.offline:
    app.radio[0].set_value("Offline (word hashing)").run()
assert not app.exception, app.exception
assert not app.error, app.error
next(el for el in app.text_input if el.label=="Your question").set_value("How many books may students borrow at a time?")
app.button[0].click().run()
assert not app.exception, app.exception
assert any("3 books" in el.value and "LIB-01" in el.value for el in app.markdown)
print("PASS: Streamlit rendered, retrieved a cited answer using " + ("offline/FAISS" if args.offline else "MiniLM/FAISS"))
