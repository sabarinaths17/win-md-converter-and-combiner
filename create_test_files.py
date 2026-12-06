"""
Creates sample test files for verifying ConvertToMD.
Run:  python create_test_files.py
Creates a  test_inputs/  directory with various file types.
"""

from pathlib import Path

ROOT = Path(__file__).parent / "test_inputs"
ROOT.mkdir(exist_ok=True)

# ── 1. Plain .md ──────────────────────────────────────────────────────────
(ROOT / "hello.md").write_text(
    "# Hello World\n\nThis is a **test** markdown file.\n",
    encoding="utf-8"
)

# ── 2. Empty .md ─────────────────────────────────────────────────────────
(ROOT / "empty.md").write_text("   \n   ", encoding="utf-8")

# ── 3. .txt ───────────────────────────────────────────────────────────────
(ROOT / "notes.txt").write_text(
    "These are plain text notes.\nLine two.\nLine three.",
    encoding="utf-8"
)

# ── 4. .csv ───────────────────────────────────────────────────────────────
(ROOT / "data.csv").write_text(
    "Name,Age,City\nAlice,30,London\nBob,25,Paris\nCharlie,35,Berlin\n",
    encoding="utf-8"
)

# ── 5. .html ──────────────────────────────────────────────────────────────
(ROOT / "page.html").write_text(
    "<!DOCTYPE html><html><body>"
    "<h1>HTML Page</h1><p>Some <b>bold</b> text.</p>"
    "</body></html>",
    encoding="utf-8"
)

# ── 6. .docx (needs python-docx) ─────────────────────────────────────────
try:
    from docx import Document
    doc = Document()
    doc.add_heading("Sample Document", 0)
    doc.add_paragraph("This is a paragraph in a Word document.")
    doc.add_paragraph("Second paragraph with some content.")
    doc.save(ROOT / "document.docx")
    print("Created document.docx")
except ImportError:
    (ROOT / "document.docx.SKIPPED").write_text("python-docx not installed")
    print("Skipped document.docx (python-docx not installed)")

# ── 7. .pptx (needs python-pptx) ─────────────────────────────────────────
try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    prs = Presentation()
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body  = slide.placeholders[1]
    title.text = "Test Presentation"
    body.text  = "First slide content"
    prs.save(ROOT / "slides.pptx")
    print("Created slides.pptx")
except ImportError:
    (ROOT / "slides.pptx.SKIPPED").write_text("python-pptx not installed")
    print("Skipped slides.pptx (python-pptx not installed)")

# ── 8. .xlsx (needs openpyxl) ─────────────────────────────────────────────
try:
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(["Product", "Price", "Stock"])
    ws.append(["Widget A", 9.99, 100])
    ws.append(["Widget B", 14.99, 50])
    wb.save(ROOT / "spreadsheet.xlsx")
    print("Created spreadsheet.xlsx")
except ImportError:
    (ROOT / "spreadsheet.xlsx.SKIPPED").write_text("openpyxl not installed")
    print("Skipped spreadsheet.xlsx (openpyxl not installed)")

# ── 9. Nested subfolder with a duplicate filename ─────────────────────────
sub = ROOT / "subfolder"
sub.mkdir(exist_ok=True)
(sub / "hello.md").write_text(
    "# Hello from Subfolder\n\nThis is a **different** file with the same name.\n",
    encoding="utf-8"
)
(sub / "extra.txt").write_text(
    "Extra text file in subfolder.",
    encoding="utf-8"
)

print(f"\nTest files created in: {ROOT}")
print("Files:", [p.name for p in ROOT.rglob("*") if p.is_file()])
