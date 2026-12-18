from reportlab.platypus import *
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
def build_planner(output):
    doc = SimpleDocTemplate(output, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("DAILY PLANNER", styles["Title"])]
    story.append(Spacer(1, 15*mm))
    story.append(Paragraph("TOP 3 PRIORITIES", styles["Heading2"]))
    story.append(Paragraph("1. __________________", styles["BodyText"]))
    story.append(Paragraph("2. __________________", styles["BodyText"]))
    story.append(Paragraph("3. __________________", styles["BodyText"]))
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph("DAILY TO-DO LIST", styles["Heading2"]))
    story.append(Paragraph("1. [ ] __________________", styles["BodyText"]))
    story.append(Paragraph("2. [ ] __________________", styles["BodyText"]))
    story.append(Paragraph("3. [ ] __________________", styles["BodyText"]))
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph("NOTES", styles["Heading2"]))
    story.append(Paragraph("____________________________", styles["BodyText"]))
    doc.build(story)
    return output
