# PDF extraction verification

**Document:** `documents/student_handbook.pdf` (original fictional sample; two pages).

**Method:** Rendered both pages using PyMuPDF at 1.25× scale; visually inspected both images and compared the text with the raw extraction and corresponding original handbook JSON. The raw extracted TXT files and rendered PNGs are included here. Page count and all eight policy sentences were checked by the executable evaluation script.

| Page | Visual content | Extraction result | Missing or malformed content |
|---|---|---|---|
| 1 | Four leave rules, heading, footer | All four sentences present in extracted text | None found. Line wrapping and extra blank lines are layout effects. |
| 2 | Four examination and academic support rules, heading, footer | All four sentences present in extracted text | None found. Line wrapping and extra blank lines are layout effects. |

The original PDF uses selectable text rather than images. The raw extraction preserves the headings, footer and page numbers. For indexing this specific handbook, a fixed policy-body rectangle excludes these recurring decorative elements; page numbers remain in metadata. Other TXT files are ingested in full. No OCR is included.
