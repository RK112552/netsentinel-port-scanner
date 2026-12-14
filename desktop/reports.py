from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def write_scan_report(path, scan, results, username):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="SentinelTitle",
        parent=styles["Title"],
        alignment=TA_LEFT,
        textColor=colors.HexColor("#16352d"),
        fontSize=22,
        spaceAfter=8,
    ))
    document = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )
    story = [
        Paragraph("NetSentinel · Scan report", styles["SentinelTitle"]),
        Paragraph(f"Target: {escape(scan['target_ip'])}", styles["Heading2"]),
        Paragraph(f"Scan date: {escape(str(scan['scan_date']))}", styles["Normal"]),
        Paragraph(f"Operator: {escape(username)}", styles["Normal"]),
        Spacer(1, 8 * mm),
    ]

    data = [["Port", "Protocol", "Service", "Status"]]
    data.extend([
        [str(row["port_number"]), row["protocol"], row["service_name"], row["status"]]
        for row in results
    ])
    table = Table(data, repeatRows=1, colWidths=[25 * mm, 30 * mm, 75 * mm, 35 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16352d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cfddd6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f6f3")]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    document.build(story)
