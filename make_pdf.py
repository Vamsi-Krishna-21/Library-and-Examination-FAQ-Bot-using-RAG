"""Create the original two-page fictional handbook from its source text."""
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent

def main():
    sections = json.loads((ROOT / "documents/handbook_source.json").read_text(encoding="utf-8"))
    pdf = fitz.open()
    for n, section in enumerate(sections, 1):
        page = pdf.new_page(width=595, height=842)
        page.draw_rect(fitz.Rect(0, 0, 595, 155), color=None, fill=(.08,.18,.29))
        page.insert_text((46, 52), "CEDAR VALLEY COLLEGE", fontsize=13, color=(.72,.88,.92))
        page.insert_text((46, 84), "Student handbook", fontsize=28, color=(1,1,1))
        page.insert_text((46, 117), "FICTIONAL TRAINING DOCUMENT", fontsize=11, color=(.72,.88,.92))
        page.insert_text((46, 207), section["heading"], fontsize=20, color=(.08,.18,.29))
        y = 242
        for line in section["lines"]:
            rect = fitz.Rect(46, y, 549, y+75)
            rem = page.insert_textbox(rect, line, fontsize=13, lineheight=1.5, color=(.13,.19,.24))
            if rem < 0:
                raise RuntimeError("PDF text did not fit")
            y += 87
        page.draw_line((46, 744),(549,744),color=(.75,.81,.85))
        page.insert_text((46, 772), "Sample policy only | Published 2026-01-15", fontsize=10, color=(.3,.4,.5))
        page.insert_text((510, 772), f"Page {n}", fontsize=10, color=(.3,.4,.5))
    pdf.save(ROOT / "documents/student_handbook.pdf")
    pdf.close()

if __name__ == "__main__":
    main()
