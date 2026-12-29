from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
out = "/sdcard/Download/Asif_Rana_CV.pdf"
doc = SimpleDocTemplate(out, pagesize=letter, topMargin=22, bottomMargin=22, leftMargin=32, rightMargin=32)
st = getSampleStyleSheet()
t = ParagraphStyle("T", parent=st["Heading1"], fontSize=14, leading=16, spaceAfter=1)
sub = ParagraphStyle("Sub", parent=st["Normal"], fontSize=8, leading=10, spaceAfter=4)
h = ParagraphStyle("H", parent=st["Heading2"], fontSize=9, leading=11, spaceBefore=5, spaceAfter=1)
b = ParagraphStyle("B", parent=st["Normal"], fontSize=7.8, leading=9.8, spaceAfter=2)
s = [Paragraph("<b>ASIF RANA</b>", t),
Paragraph("Python &amp; FastAPI Dev | QA &amp; Data Verification | Lahore (Remote) | fisarana4@gmail.com | github.com/fisarana4-dot", sub),
Paragraph("<b>SUMMARY</b>", h),
Paragraph("Python dev &amp; ops lead (MBA Marketing, B.Com Accounting). FastAPI, Pytest, SQLite/CSV, SHA-256 &amp; trade/construction ops.", b),
Paragraph("<b>EDUCATION</b>", h),
Paragraph("<b>MBA (Marketing)</b> | <b>B.Com (Accounting)</b> | WordPress &amp; Automation (2026)", b),
Paragraph("<b>SKILLS</b>", h),
Paragraph("Python 3.13/3.14, FastAPI, Pydantic, Pytest, REST/MCP, SQLite, Postgres, Git, GitHub Actions, AWS, Docker, CSV/JSON, SHA-256.", b),
Paragraph("<b>EXPERIENCE</b>", h),
Paragraph("<b>NEXRA V16000 (Founder)</b> | 2026-Present: FastAPI MCP, Pytest (149 files; ~297 baseline, up to 593 CI), SHA-256 pipelines.", b),
Paragraph("<b>R A Trading Co. &amp; Construction (Founder)</b>: Pakistan import/export, buyer verification, construction ops &amp; costing.", b)]
doc.build(s); print("SAVED:", out)
