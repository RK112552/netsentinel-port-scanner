"""Generate the Brainware University Mini Project-I report for NetSentinel.

Produces documentation/NetSentinel_Mini_Project_Report.docx following the
required Mini Project-I (BTY38101 / BTD38101) template structure, embedding
high-resolution architecture/flowchart/ER diagrams and live UI screenshots.
"""

import math
import tempfile
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parents[1]
PPTX_PATH = Path(__file__).with_name("NetSentinel_Project_Presentation.pptx")
OUTPUT_DOCX = Path(__file__).with_name("NetSentinel_Mini_Project_Report.docx")

# Fonts available on Windows for crisp diagram rendering
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"
FONT_MONO_BOLD = r"C:\Windows\Fonts\consolab.ttf"

DARK_HEX = "16352D"
ACCENT_HEX = "267A5A"
LIGHT_HEX = "F2F7F5"

DARK = "#16352D"
ACCENT = "#267A5A"
LIGHT_FILL = "#F2F7F5"
MINT_FILL = "#E4F2EC"
AMBER_FILL = "#FFF7E6"
AMBER_BORDER = "#C48B28"
ERR_FILL = "#FCEAEA"
ERR_BORDER = "#B43C3C"
ERR_TEXT = "#8B2323"
TEXT = "#1F2926"
MUTED = "#4F5E59"
BORDER = "#B7CBC3"
WHITE = "#FFFFFF"
LAYER_BG = "#F8FBFA"


def _font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _draw_centered_text(draw, box, text, font, fill, line_spacing=6):
    x1, y1, x2, y2 = box
    lines = text.split("\n")
    heights, widths = [], []
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        widths.append(bb[2] - bb[0])
        heights.append(bb[3] - bb[1])
    total_h = sum(heights) + line_spacing * max(len(lines) - 1, 0)
    cur_y = y1 + (y2 - y1 - total_h) / 2
    for line, w, h in zip(lines, widths, heights):
        cur_x = x1 + (x2 - x1 - w) / 2
        draw.text((cur_x, cur_y), line, font=font, fill=fill)
        cur_y += h + line_spacing


def _draw_box(draw, x, y, w, h, title, subtitle="", fill=LIGHT_FILL, border=DARK, title_color=DARK, radius=14):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=border, width=3)
    if subtitle:
        _draw_centered_text(draw, (x + 12, y + 8, x + w - 12, y + 48), title, _font(FONT_BOLD, 21), title_color)
        _draw_centered_text(draw, (x + 14, y + 48, x + w - 14, y + h - 8), subtitle, _font(FONT_REG, 16), MUTED, line_spacing=5)
    else:
        _draw_centered_text(draw, (x + 12, y + 8, x + w - 12, y + h - 8), title, _font(FONT_BOLD, 21), title_color)


def _draw_arrow(draw, x1, y1, x2, y2, label="", label_offset=(0, -24), color=DARK):
    draw.line([(x1, y1), (x2, y2)], fill=color, width=3)
    angle = math.atan2(y2 - y1, x2 - x1)
    size = 13
    p1 = (x2 - size * math.cos(angle - math.pi / 6), y2 - size * math.sin(angle - math.pi / 6))
    p2 = (x2 - size * math.cos(angle + math.pi / 6), y2 - size * math.sin(angle + math.pi / 6))
    draw.polygon([(x2, y2), p1, p2], fill=color)
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        font = _font(FONT_BOLD, 15)
        bb = draw.textbbox((0, 0), label, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pad = 6
        draw.rectangle([mx - tw / 2 - pad, my - th / 2 - 2, mx + tw / 2 + pad, my + th / 2 + 4], fill=WHITE)
        draw.text((mx - tw / 2, my - th / 2), label, font=font, fill=ACCENT)


def render_architecture(out_path):
    w, h = 1800, 1140
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)
    _draw_centered_text(d, (0, 20, w, 74), "NetSentinel — Layered System Architecture", _font(FONT_BOLD, 30), DARK)

    d.rounded_rectangle([55, 95, 1745, 325], radius=16, fill=LAYER_BG, outline=BORDER, width=2)
    d.text((80, 108), "LAYER 1: ENTRY POINT & PRESENTATION (PySide6 Qt Widgets)", font=_font(FONT_BOLD, 17), fill=ACCENT)
    _draw_box(d, 80, 148, 330, 150, "app.py / desktop_app.py", "Initializes QApplication,\nFusion style & ScanStore", fill=MINT_FILL)
    _draw_box(d, 455, 148, 360, 150, "AuthDialog", "desktop/auth_dialog.py\nSign in, Registration, Demo mode")
    _draw_box(d, 860, 148, 490, 150, "MainWindow (5 Views)", "desktop/main_window.py\nDashboard, Scanner, History, Results, Network")
    _draw_box(d, 1395, 148, 325, 150, "Custom Widgets", "desktop/widgets.py\nMetricCard, ActivityChart, StatusDonut")
    _draw_arrow(d, 410, 223, 455, 223)
    _draw_arrow(d, 815, 223, 860, 223)
    _draw_arrow(d, 1350, 223, 1395, 223)

    d.rounded_rectangle([55, 365, 1745, 560], radius=16, fill=LAYER_BG, outline=BORDER, width=2)
    d.text((80, 378), "LAYER 2: BACKGROUND WORKER & NON-BLOCKING CONCURRENCY", font=_font(FONT_BOLD, 17), fill=ACCENT)
    _draw_box(d, 210, 418, 620, 118, "ScanWorker (QThread)", "desktop/scanner_worker.py\nQt Signals: completed, failed, finished (keeps UI responsive)", fill=AMBER_FILL, border=AMBER_BORDER)
    _draw_box(d, 960, 418, 620, 118, "psutil Interface Inspector", "MainWindow._refresh_network()\nLocal hostname, IPv4 & IPv6 interface enumeration")
    _draw_arrow(d, 1020, 298, 630, 418, "start()", label_offset=(-20, -10))
    _draw_arrow(d, 1180, 298, 1270, 418, "query NICs", label_offset=(55, -10))

    d.rounded_rectangle([55, 600, 1745, 815], radius=16, fill=LAYER_BG, outline=BORDER, width=2)
    d.text((80, 613), "LAYER 3: AUTHORIZED TCP SCANNER & SECURITY GUARDRAILS", font=_font(FONT_BOLD, 17), fill=ACCENT)
    _draw_box(d, 80, 653, 430, 138, "config.py (Allowlist)", "NETSENTINEL_AUTHORIZED_TARGETS\nDefault: localhost, 127.0.0.1, ::1", fill=MINT_FILL)
    _draw_box(d, 560, 653, 530, 138, "Scope & Port Validators", "is_authorized_target() + parse_ports()\nLoopback/Private check · Range 1–65535 · Max 200 ports")
    _draw_box(d, 1140, 653, 580, 138, "TCP Socket Engine (scanner.py)", "ThreadPoolExecutor (<=50 workers)\nsocket.connect_ex (0.35s) -> Open / Closed / Unknown")
    _draw_arrow(d, 520, 536, 1320, 653, "scan_ports(target, ports)", label_offset=(0, -14))
    _draw_arrow(d, 510, 722, 560, 722)
    _draw_arrow(d, 1090, 722, 1140, 722)

    d.rounded_rectangle([55, 855, 1745, 1090], radius=16, fill=LAYER_BG, outline=BORDER, width=2)
    d.text((80, 868), "LAYER 4: PERSISTENCE, PASSWORD SECURITY & PDF REPORTING", font=_font(FONT_BOLD, 17), fill=ACCENT)
    _draw_box(d, 80, 910, 500, 152, "ScanStore (desktop/database.py)", "Parameterized SQLite queries (?)\nWerkzeug PBKDF2 password hashing")
    _draw_box(d, 635, 910, 515, 152, "SQLite (database/netsentinel.db)", "Tables: users, scan_history, port_results\nPRAGMA foreign_keys = ON (CASCADE)", fill=MINT_FILL)
    _draw_box(d, 1205, 910, 515, 152, "ReportLab Exporter (reports.py)", "write_scan_report()\nA4 PDF scan metadata + styled findings table")
    _draw_arrow(d, 580, 986, 635, 986)
    _draw_arrow(d, 1150, 986, 1205, 986)

    img.save(str(out_path))


def render_flowchart(out_path):
    w, h = 1650, 1320
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)
    _draw_centered_text(d, (0, 20, w, 70), "Authorized TCP Port Scan Execution Flowchart", _font(FONT_BOLD, 30), DARK)

    cx = 560
    d.rounded_rectangle([cx - 190, 95, cx + 190, 160], radius=32, fill=DARK)
    _draw_centered_text(d, (cx - 190, 95, cx + 190, 160), "START (Operator Authenticated)", _font(FONT_BOLD, 20), WHITE)

    _draw_arrow(d, cx, 160, cx, 205)
    _draw_box(d, cx - 280, 205, 560, 95, "Enter Target Host & Port Specification", "e.g., 127.0.0.1 and 22,80,443 or 20-25")

    _draw_arrow(d, cx, 300, cx, 345)
    _draw_box(d, cx - 290, 345, 580, 102, "Validate Ports: parse_ports()", "Integer range 1–65535 · Deduplicate · Maximum 200 unique ports", fill=AMBER_FILL, border=AMBER_BORDER)

    _draw_arrow(d, cx, 447, cx, 495)
    _draw_box(d, cx - 290, 495, 580, 102, "Validate Target: is_authorized_target()", "Check allowlist + loopback / private IP address scope", fill=AMBER_FILL, border=AMBER_BORDER)

    _draw_arrow(d, cx + 290, 396, 1100, 396, "Invalid Ports", label_offset=(0, -20))
    _draw_arrow(d, cx + 290, 546, 1100, 546, "Public / Blocked", label_offset=(0, -20))
    _draw_box(d, 1100, 405, 470, 135, "Display Inline Error Banner", "Reject before any socket is created;\nshow clear validation message in UI", fill=ERR_FILL, border=ERR_BORDER, title_color=ERR_TEXT)

    _draw_arrow(d, cx, 597, cx, 655, "Authorized", label_offset=(65, -4))
    _draw_box(d, cx - 290, 655, 580, 98, "Launch ScanWorker (QThread)", "Disable scan button · Show SCANNING status badge", fill=MINT_FILL)

    _draw_arrow(d, cx, 753, cx, 800)
    _draw_box(d, cx - 320, 800, 640, 110, "Concurrent TCP Check: scan_ports()", "ThreadPoolExecutor (up to 50 workers)\nsocket(AF_INET, SOCK_STREAM).connect_ex (0.35s timeout)")

    _draw_arrow(d, cx, 910, cx, 958)
    _draw_box(d, cx - 320, 958, 640, 105, "Classify Port Status & Map Service", "code == 0 -> Open | else -> Closed | timeout/OSError -> Unknown\nLookup COMMON_SERVICES dictionary")

    _draw_arrow(d, cx, 1063, cx, 1110)
    _draw_box(d, cx - 320, 1110, 640, 108, "Persist to SQLite & Update UI", "Save scan_history + port_results via ScanStore\nRefresh Dashboard · Open Results view (PDF Export ready)", fill=MINT_FILL)

    _draw_arrow(d, cx, 1218, cx, 1250)
    d.rounded_rectangle([cx - 120, 1250, cx + 120, 1300], radius=25, fill=DARK)
    _draw_centered_text(d, (cx - 120, 1250, cx + 120, 1300), "END", _font(FONT_BOLD, 20), WHITE)

    img.save(str(out_path))


def render_er_diagram(out_path):
    w, h = 1750, 660
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)
    _draw_centered_text(d, (0, 20, w, 70), "SQLite Relational Database Schema & Relationships", _font(FONT_BOLD, 30), DARK)

    def draw_table_box(x, y, bw, title, fields):
        row_h, header_h = 44, 54
        total_h = header_h + len(fields) * row_h + 12
        d.rounded_rectangle([x, y, x + bw, y + total_h], radius=12, fill=WHITE, outline=DARK, width=3)
        d.rounded_rectangle([x, y, x + bw, y + header_h], radius=12, fill=DARK)
        d.rectangle([x, y + header_h - 14, x + bw, y + header_h], fill=DARK)
        d.text((x + 18, y + 12), title, font=_font(FONT_BOLD, 22), fill=WHITE)
        for idx, (col, typ) in enumerate(fields):
            ry = y + header_h + idx * row_h
            if idx % 2 == 1:
                d.rectangle([x + 3, ry, x + bw - 3, ry + row_h], fill=LIGHT_FILL)
            is_key = "PK" in typ or "FK" in typ
            d.text((x + 18, ry + 10), col, font=_font(FONT_MONO_BOLD if is_key else FONT_MONO, 17), fill=TEXT)
            tf = _font(FONT_BOLD if is_key else FONT_REG, 15)
            bb = d.textbbox((0, 0), typ, font=tf)
            d.text((x + bw - 18 - (bb[2] - bb[0]), ry + 12), typ, font=tf, fill=ACCENT if is_key else MUTED)

    draw_table_box(60, 120, 460, "users", [
        ("user_id", "INTEGER PK"),
        ("username", "TEXT UNIQUE"),
        ("email", "TEXT UNIQUE"),
        ("password_hash", "TEXT NOT NULL"),
        ("created_at", "DATETIME"),
    ])
    draw_table_box(630, 100, 490, "scan_history", [
        ("scan_id", "INTEGER PK"),
        ("user_id", "INTEGER FK -> users"),
        ("target_ip", "TEXT NOT NULL"),
        ("scan_date", "DATETIME"),
        ("total_ports", "INTEGER"),
        ("open_ports", "INTEGER"),
        ("closed_ports", "INTEGER"),
    ])
    draw_table_box(1230, 110, 460, "port_results", [
        ("result_id", "INTEGER PK"),
        ("scan_id", "INTEGER FK -> scan_history"),
        ("port_number", "INTEGER"),
        ("protocol", "TEXT"),
        ("service_name", "TEXT"),
        ("status", "TEXT"),
    ])
    _draw_arrow(d, 520, 210, 630, 210, "1 : N", label_offset=(0, -24))
    _draw_arrow(d, 1120, 210, 1230, 210, "1 : N", label_offset=(0, -24))
    _draw_centered_text(
        d, (60, 545, 1690, 620),
        "Integrity & Indexing: PRAGMA foreign_keys = ON  |  ON DELETE CASCADE  |  Indexes: idx_scan_history_user, idx_port_results_scan",
        _font(FONT_REG, 18), MUTED,
    )
    img.save(str(out_path))


def render_logo_placeholder(out_path):
    img = Image.new("RGB", (400, 400), WHITE)
    d = ImageDraw.Draw(img)
    d.ellipse([24, 24, 376, 376], fill="#F7FAF9", outline=ACCENT, width=5)
    d.ellipse([42, 42, 358, 358], fill="#F7FAF9", outline=DARK, width=2)
    _draw_centered_text(d, (55, 120, 345, 210), "BRAINWARE\nUNIVERSITY", _font(FONT_BOLD, 26), DARK, line_spacing=6)
    _draw_centered_text(d, (55, 220, 345, 290), "[Insert Official Logo]", _font(FONT_REG, 18), MUTED)
    img.save(str(out_path))


def extract_pptx_screenshots(dest_dir):
    extracted = {}
    if not PPTX_PATH.exists():
        return extracted
    with zipfile.ZipFile(PPTX_PATH) as zf:
        for name in zf.namelist():
            if name.startswith("ppt/media/") and name.endswith(".png"):
                target = dest_dir / Path(name).name
                target.write_bytes(zf.read(name))
                extracted[target.name] = target
    return extracted


# --- Word helpers ---

def shade_cell(cell, fill_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill_hex)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn("w:tcMar"))
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:tblHeader"))


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def add_page_number_field(run):
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)
    run._r.append(fld_char3)


def add_center_line(doc, text, size=12, bold=False, italic=False, color=None, space_before=0, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return p


def add_section_heading(doc, text, space_before=9, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(12.5)
    run.bold = True
    run.font.color.rgb = RGBColor.from_string(DARK_HEX)
    # Subtle bottom border on major headings
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), ACCENT_HEX)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)
    return p


def add_subheading(doc, text, space_before=6, space_after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(10.5)
    run.bold = True
    run.font.color.rgb = RGBColor.from_string(ACCENT_HEX)
    return p


def add_body(doc, text, space_after=4):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.08
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def add_bullets(doc, items):
    for item in items:
        if isinstance(item, tuple):
            lead, rest = item
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.06
            r1 = p.add_run(lead)
            r1.bold = True
            p.add_run(rest)
        else:
            p = doc.add_paragraph(item, style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.06


def add_styled_table(doc, headers, rows, col_widths=None, font_size=8.5, cell_pad_v=40):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0]
    set_repeat_header(hdr)
    prevent_row_split(hdr)
    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        set_cell_margins(cell, top=cell_pad_v + 10, bottom=cell_pad_v + 10, left=85, right=85)
        shade_cell(cell, DARK_HEX)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(255, 255, 255)
        if col_widths:
            cell.width = Inches(col_widths[i])

    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for i, val in enumerate(row_data):
            cell = row.cells[i]
            cell.text = ""
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=85, right=85)
            if r_idx % 2 == 1:
                shade_cell(cell, LIGHT_HEX)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
            if col_widths:
                cell.width = Inches(col_widths[i])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_figure(doc, img_path, caption, width_in=5.6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(4)
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(80, 92, 88)


def add_screenshot_grid(doc, items):
    """Render 6 screenshots in a compact 2x3 grid preserving every UI figure."""
    cols = 3
    rows_cnt = (len(items) + cols - 1) // cols
    table = doc.add_table(rows=rows_cnt, cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Subtle light border around cells
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "D5E2DC")
        borders.append(b)
    tbl_pr.append(borders)

    for idx, (img_path, caption, size_kw) in enumerate(items):
        r_idx, c_idx = divmod(idx, cols)
        if c_idx == 0:
            prevent_row_split(table.rows[r_idx])
        cell = table.cell(r_idx, c_idx)
        cell.width = Inches(2.22)
        set_cell_margins(cell, top=45, bottom=45, left=55, right=55)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p_img = cell.paragraphs[0]
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(0)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(img_path), **size_kw)

        p_cap = cell.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(0)
        p_cap.paragraph_format.line_spacing = 1.0
        rc = p_cap.add_run(caption)
        rc.italic = True
        rc.font.size = Pt(7.5)
        rc.font.color.rgb = RGBColor(80, 92, 88)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_code_block(doc, text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    shade_cell(cell, "F4F7F5")
    set_cell_margins(cell, top=90, bottom=90, left=130, right=130)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(30, 42, 38)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build_cover_page(doc, logo_path):
    add_center_line(doc, "Mini Project Report on", size=13, bold=False, space_before=4, space_after=4)
    add_center_line(
        doc,
        "NetSentinel: Authorized Desktop TCP Port Scanner",
        size=16,
        bold=True,
        color=DARK_HEX,
        space_after=4,
    )
    add_center_line(doc, "for", size=12, bold=False, space_after=4)
    add_center_line(
        doc,
        "Mini Project-I (BTY38101) of 2nd Year (Semester-III)",
        size=12.5,
        bold=True,
        space_after=4,
    )
    add_center_line(doc, "in", size=12, bold=False, space_after=4)
    add_center_line(
        doc,
        "Bachelor of Technology in Computer Science & Engineering-Cyber Security",
        size=12.5,
        bold=True,
        space_after=10,
    )
    add_center_line(doc, "Submitted by", size=11, bold=True, italic=True, space_after=6)

    # 3x2 student / guide table matching the exact front page
    table = doc.add_table(rows=3, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    student_slots = [
        (0, 0, "Name :", "Pranoy Mohanta", "BWU/BCC/25/023", "25103610021"),
        (0, 1, "Name:", "Rajdeep Karmakar", "BWU/BCC/25/024", "25103610022"),
        (1, 0, "Name :", "Sikta Halsa", "BWU/BCC/25/027", "25103610025"),
        (1, 1, "Name:", "Arijit Mandal", "BWU/BCC/25/028", "25103610026"),
        (2, 0, "Name:", "", "", ""),
    ]
    for r_idx, c_idx, name_lbl, name_val, code_val, roll_val in student_slots:
        cell = table.cell(r_idx, c_idx)
        cell.width = Inches(3.3)
        set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
        prevent_row_split(table.rows[r_idx])
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        lines = [
            (f"{name_lbl} " if name_val else name_lbl, f"{name_val}\n" if name_val else "\n"),
            ("Student Code: " if code_val else "Student Code:", f"{code_val}\n" if code_val else "\n"),
            ("Roll Number: " if roll_val else "Roll Number:", f"{roll_val}\n" if roll_val else "\n"),
            ("GitHub Link:", "\n"),
            ("LinkedIn Link:", "\n"),
            ("Student Signature:", ""),
        ]
        for lbl, val in lines:
            r1 = p.add_run(lbl)
            r1.bold = True
            r1.font.size = Pt(9.5)
            r1.font.name = "Calibri"
            if val:
                r2 = p.add_run(val)
                r2.font.size = Pt(9.5)
                r2.font.name = "Calibri"
                r2.font.color.rgb = RGBColor(33, 40, 38)

    guide_cell = table.cell(2, 1)
    guide_cell.width = Inches(3.3)
    set_cell_margins(guide_cell, top=65, bottom=65, left=100, right=100)
    guide_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    gp = guide_cell.paragraphs[0]
    gp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    gp.paragraph_format.space_after = Pt(0)
    gp.paragraph_format.line_spacing = 1.15

    gr1 = gp.add_run("Under the Guidance of\n")
    gr1.bold = True
    gr1.font.size = Pt(11)
    gr2 = gp.add_run("Mr. Saurav Bhaumik\n\n\n")
    gr2.font.size = Pt(10.5)
    gr3 = gp.add_run("Signature of the Guide")
    gr3.bold = True
    gr3.font.size = Pt(10)

    # University Logo placeholder centered below table
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(10)
    p_logo.paragraph_format.space_after = Pt(6)
    p_logo.add_run().add_picture(str(logo_path), width=Inches(0.95))

    add_center_line(
        doc,
        "Department of Computer Science & Engineering -Cyber Security & Data Science",
        size=12,
        bold=True,
        space_after=2,
    )
    add_center_line(doc, "Brainware University", size=12, bold=True, space_after=2)
    add_center_line(doc, "Academic Year – Odd Semester 2026-27", size=12, bold=True, space_after=0)

    doc.add_page_break()


def build_report():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)   # A4 width
    section.page_height = Inches(11.69) # A4 height
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = RGBColor(33, 40, 38)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        arch_img = tmp_dir / "fig1_architecture.png"
        flow_img = tmp_dir / "fig2_flowchart.png"
        er_img = tmp_dir / "fig3_er_schema.png"
        logo_img = tmp_dir / "logo_placeholder.png"
        render_architecture(arch_img)
        render_flowchart(flow_img)
        render_er_diagram(er_img)
        render_logo_placeholder(logo_img)
        screenshots = extract_pptx_screenshots(tmp_dir)

        # Page 1: Cover Page (unchanged)
        build_cover_page(doc, logo_img)

        # Page 2: Project Report Formulation -> i. Problem Identification + ii. Design (Architecture)
        title_p = doc.add_paragraph()
        title_p.paragraph_format.space_before = Pt(0)
        title_p.paragraph_format.space_after = Pt(4)
        tr = title_p.add_run("Project Report Formulation")
        tr.font.name = "Calibri"
        tr.font.size = Pt(14.5)
        tr.bold = True
        tr.font.color.rgb = RGBColor.from_string(DARK_HEX)

        # i. Problem Identification
        add_section_heading(doc, "i. Problem Identification", space_before=4, space_after=3)
        add_body(
            doc,
            "In networking and cybersecurity laboratories, verifying open Transmission Control Protocol (TCP) ports "
            "on a host is essential: unexpected open ports expand the attack surface, whereas closed or misconfigured "
            "ports prevent web servers, databases, and remote services from operating reliably.",
            space_after=3,
        )
        add_subheading(doc, "Existing Situation and Challenges", space_before=4, space_after=2)
        add_bullets(doc, [
            ("Lack of Persistent Audit Trail: ", "CLI tools (netstat, telnet, Test-NetConnection) print transient output lost after closing the terminal."),
            ("No Structured Reporting: ", "Preparing formatted scan evidence for lab evaluations or documentation requires manual copy-pasting."),
            ("Scope & Safety Risks: ", "Unrestricted scanners can accidentally probe public IP addresses if an operator mistypes a target."),
            ("UI Blocking & No Telemetry: ", "Single-threaded scripts freeze on socket timeouts and provide no visual summary of port-state trends or NICs."),
        ])
        add_subheading(doc, "Who Is Affected and Why It Needs to Be Addressed", space_before=4, space_after=2)
        add_bullets(doc, [
            ("Students & Lab Learners: ", "Need a safe, guided desktop environment to inspect TCP sockets and service mappings without unauthorized scans."),
            ("Developers & Administrators: ", "Need a lightweight standalone Windows utility to verify local services (HTTP, SSH, MySQL, PostgreSQL, Redis) with searchable history."),
            ("Instructors & Evaluators: ", "Benefit from standardized A4 PDF scan reports generated directly from persisted session records."),
        ])

        # ii. Design
        add_section_heading(doc, "ii. Design", space_before=7, space_after=3)
        add_body(
            doc,
            "NetSentinel uses a four-layer native Windows desktop architecture (PySide6 Qt Widgets, QThread + "
            "ThreadPoolExecutor socket concurrency, SQLite persistence, and ReportLab PDF export) so the GUI stays "
            "responsive and every target passes scope guardrails before any socket is opened.",
            space_after=3,
        )

        add_subheading(doc, "1. System Architecture & Component Layout", space_before=5, space_after=3)
        add_figure(doc, arch_img, "Figure 1: Layered System Architecture of NetSentinel Desktop Application.", width_in=6.0)
        doc.add_page_break()

        # Page 3: Module Table + Flowchart + ER Schema
        add_styled_table(
            doc,
            ["Module / File", "Layer", "Primary Responsibility & Component Interaction"],
            [
                ["app.py, desktop_app.py", "Bootstrap", "Launches QApplication (Fusion), initializes ScanStore, manages AuthDialog & MainWindow."],
                ["desktop/auth_dialog.py", "Presentation", "Operator sign-in, account creation, password toggle, inline validation, and Demo Workspace."],
                ["desktop/main_window.py", "Presentation", "5 stacked views (Overview Dashboard, Port Scanner, Scan History, Scan Details, Network Info)."],
                ["desktop/widgets.py", "Presentation", "Custom QPainter widgets: MetricCard, Panel, ActivityChart (7-day), StatusDonut ring chart."],
                ["desktop/scanner_worker.py", "Concurrency", "ScanWorker (QThread) executes scan_ports() off the GUI thread via completed/failed signals."],
                ["scanner/scanner.py", "Core Engine", "normalize_target(), is_authorized_target(), parse_ports(), check_port() (connect_ex), scan_ports()."],
                ["config.py", "Config", "Config.AUTHORIZED_TARGETS from NETSENTINEL_AUTHORIZED_TARGETS (default: localhost, 127.0.0.1, ::1)."],
                ["desktop/database.py", "Persistence", "ScanStore manages SQLite schema, foreign keys, Werkzeug PBKDF2 hashes, and dashboard queries."],
                ["desktop/reports.py", "Reporting", "write_scan_report() builds styled A4 PDF scan reports with ReportLab."],
            ],
            col_widths=[1.6, 0.95, 4.1],
            font_size=8.0,
            cell_pad_v=26,
        )

        add_subheading(doc, "2. Scan Execution Flowchart & Security Guardrails", space_before=3, space_after=2)
        add_body(
            doc,
            "Before spawning ScanWorker, parse_ports() enforces integer bounds (1–65535), expands ranges, deduplicates, "
            "and caps runs at 200 ports; is_authorized_target() restricts resolution strictly to the configured "
            "allowlist and loopback/private IPv4/IPv6 addresses, rejecting public targets with an inline error.",
            space_after=2,
        )
        add_figure(doc, flow_img, "Figure 2: Authorized TCP Port Scan Execution and Validation Flowchart.", width_in=3.8)

        add_subheading(doc, "3. Database Schema & Entity-Relationship Design", space_before=3, space_after=2)
        add_body(
            doc,
            "Storage uses a normalized three-table SQLite schema (database/netsentinel.db) with PRAGMA foreign_keys = ON, "
            "ON DELETE CASCADE, and B-tree indexes (idx_scan_history_user, idx_port_results_scan).",
            space_after=2,
        )
        add_figure(doc, er_img, "Figure 3: SQLite Relational Database Schema and Cardinality (1 : N : N).", width_in=5.1)
        doc.add_page_break()

        # Page 4: Schema Table + iii. Development
        add_styled_table(
            doc,
            ["Table", "Columns & Keys", "Purpose & Integrity Constraints"],
            [
                ["users", "user_id (PK), username (UNIQUE), email (UNIQUE), password_hash, created_at", "Operator profiles; stores salted PBKDF2 hashes via Werkzeug."],
                ["scan_history", "scan_id (PK), user_id (FK -> users), target_ip, scan_date, total_ports, open_ports, closed_ports", "Per-operator scan summary; indexed on user_id for fast trend queries."],
                ["port_results", "result_id (PK), scan_id (FK -> scan_history), port_number, protocol, service_name, status", "Per-port TCP state (Open/Closed/Unknown) and mapped service name."],
            ],
            col_widths=[1.05, 2.75, 2.85],
            font_size=8.0,
            cell_pad_v=32,
        )

        # iii. Development
        add_section_heading(doc, "iii. Development", space_before=6, space_after=3)
        add_body(
            doc,
            "NetSentinel was built iteratively in Python (.venv) on Windows with automated unittest coverage and "
            "compiled via PyInstaller into a standalone desktop executable (NetSentinel.exe, ~58.2 MB).",
            space_after=3,
        )

        add_subheading(doc, "1. Hardware and Software Environment", space_before=4, space_after=2)
        add_styled_table(
            doc,
            ["Category", "Component / Specification", "Role in Project"],
            [
                ["Hardware & OS", "x86_64 PC (>=4 GB RAM); Windows 10/11", "Host for development, PySide6 GUI, and NetSentinel.exe binary."],
                ["Python Runtime", "Python 3.10+ (verified on 3.14 in .venv)", "Core runtime and stdlib (socket, sqlite3, ipaddress, concurrent.futures, unittest)."],
                ["GUI & Graphics", "PySide6 (>=6.8, <7.0)", "Native Qt Widgets, Fusion theme, QThread worker, custom QPainter charts."],
                ["Security & Auth", "Werkzeug (>=3.0, <4.0)", "Salted PBKDF2 password hashing (generate_password_hash / check_password_hash)."],
                ["PDF & Telemetry", "ReportLab (>=4.0), psutil (>=5.9)", "A4 PDF scan reports with repeating headers; local NIC IPv4/IPv6 inspection."],
                ["Packaging", "PyInstaller (>=6.0), python-docx (>=1.2)", "Bundles standalone NetSentinel.exe via NetSentinel.spec; automates docs."],
            ],
            col_widths=[1.25, 2.35, 3.05],
            font_size=8.0,
            cell_pad_v=32,
        )

        add_subheading(doc, "2. Technology Stack Rationale", space_before=4, space_after=2)
        add_styled_table(
            doc,
            ["Technology", "Why Selected", "Considered Alternative"],
            [
                ["PySide6 (Qt Widgets)", "Native Windows desktop UI, custom QPainter charts, zero-browser startup.", "Flask + Browser or Tkinter (web server overhead / dated UI)."],
                ["socket (connect_ex)", "Demonstrates TCP handshake via stdlib without raw-packet drivers.", "Nmap / Scapy binaries (heavy driver permissions)."],
                ["SQLite3", "Zero-configuration single-file DB with parameterized SQL (?) queries.", "MySQL / PostgreSQL (requires external DB server)."],
                ["ThreadPool + QThread", "Up to 50 concurrent checks (0.35 s timeout) without blocking GUI.", "Sequential or main-thread socket calls (UI freezes)."],
                ["ReportLab", "Generates crisp A4 PDFs natively in Python.", "HTML-to-PDF / wkhtmltopdf (external engine overhead)."],
            ],
            col_widths=[1.45, 2.7, 2.5],
            font_size=8.0,
            cell_pad_v=32,
        )

        add_subheading(doc, "3. Major Modules Developed & Progress Achieved", space_before=4, space_after=2)
        add_bullets(doc, [
            ("Operator Authentication (desktop/auth_dialog.py, desktop/database.py): ",
             "Sign In / Create Account tabs, regex email validation, 8-char non-whitespace password policy, duplicate checks, show/hide toggle, pre-seeded demo account (demo@example.com / demopassword), and parameterized SQL."),
            ("Scope-Restricted TCP Scanner (scanner/scanner.py, config.py): ",
             "Target normalization, allowlist + loopback/private enforcement, comma/range port parsing (max 200 unique ports), 50-worker AF_INET SOCK_STREAM checks (0.35 s timeout), and 16-service mapping (FTP to HTTPS Alternate)."),
            ("Dashboard & Custom Charts (desktop/main_window.py, desktop/widgets.py): ",
             "Dark workspace with 4 MetricCards, 7-day ActivityChart, StatusDonut ring chart, recent scans, top open services, searchable Scan History, Scan Details, and psutil Network Info."),
            ("PDF Export & Distribution (desktop/reports.py, NetSentinel.spec): ",
             "One-click A4 PDF export and standalone NetSentinel.exe supported by Install/Build .bat and console-free Open NetSentinel.vbs."),
        ])

        # Page 5: iv. Result or / and Demonstrate + References
        doc.add_page_break()
        add_section_heading(doc, "iv. Result or / and Demonstrate", space_before=0, space_after=3)
        add_body(
            doc,
            "The prototype was validated across all five UI views, scope guardrails, SQLite persistence, PDF export, "
            "and standalone execution via NetSentinel.exe without a web browser.",
            space_after=3,
        )

        add_subheading(doc, "1. Working Application Screenshots", space_before=3, space_after=2)
        grid_items = []
        if "image2.png" in screenshots:
            grid_items.append((screenshots["image2.png"], "Fig 4: Operator AuthDialog (Sign In / Demo)", {"height": Inches(1.22)}))
        if "image1.png" in screenshots:
            grid_items.append((screenshots["image1.png"], "Fig 5: Security Operations Dashboard", {"width": Inches(1.85)}))
        if "image3.png" in screenshots:
            grid_items.append((screenshots["image3.png"], "Fig 6: Authorized TCP Port Scanner", {"width": Inches(1.98)}))
        if "image4.png" in screenshots:
            grid_items.append((screenshots["image4.png"], "Fig 7: Scan Details & PDF Export", {"width": Inches(1.98)}))
        if "image5.png" in screenshots:
            grid_items.append((screenshots["image5.png"], "Fig 8: Searchable Scan History Archive", {"width": Inches(1.98)}))
        if "image6.png" in screenshots:
            grid_items.append((screenshots["image6.png"], "Fig 9: Local Network Info (psutil)", {"width": Inches(1.98)}))
        if grid_items:
            add_screenshot_grid(doc, grid_items)

        add_subheading(doc, "2. Automated Test Execution & Performance Observations", space_before=3, space_after=2)
        add_body(
            doc,
            "Running .venv\\Scripts\\python.exe -m unittest discover -s tests -v under headless Qt offscreen mode "
            "passed 6/6 tests in tests/test_desktop_store.py in 1.879 s:",
            space_after=2,
        )
        add_styled_table(
            doc,
            ["Verification Case", "Test Input / Action", "Observed Result"],
            [
                ["Authorized Loopback Scan", "scan_ports('127.0.0.1', [22, 80, 443, 3306, 5432, 8080])", "Completed in 0.004 s; classified 6 TCP ports + service names."],
                ["Scope Allowlist Guardrail", "is_authorized_target('8.8.8.8', Config.AUTHORIZED_TARGETS)", "Returned False; inline error displayed before socket creation."],
                ["Auth & Registration", "Demo login + invalid email + whitespace pw + duplicate user", "Valid login accepted; malformed/duplicate inputs rejected."],
                ["SQLite Persistence", "Save scan with Open, Closed, and Unknown results", "Dashboard KPIs, 7-day trend, and status donut updated."],
                ["ReportLab PDF Export", "write_scan_report() on 6-port scan result", "Generated valid 2,228-byte A4 PDF (%PDF-1.4 header)."],
                ["Standalone EXE Build", "PyInstaller build via NetSentinel.spec", "Produced NetSentinel.exe (~58.2 MB) resolving local DB path."],
            ],
            col_widths=[1.55, 2.45, 2.65],
            font_size=8.0,
            cell_pad_v=28,
        )

        add_subheading(doc, "3. Effectiveness in Addressing the Problem", space_before=3, space_after=2)
        add_body(
            doc,
            "NetSentinel resolves all challenges from Section i: operators run fast concurrent TCP checks via a native GUI, "
            "results are archived per user in SQLite with visual trends, public targets are blocked deterministically "
            "before socket calls, and formatted A4 PDF reports export in one click.",
            space_after=3,
        )

        # References (IEEE Style)
        add_section_heading(doc, "References", space_before=5, space_after=3)
        ieee_refs = [
            "[1] Python Software Foundation, \"socket — Low-level networking interface,\" Python 3 Docs. Available: https://docs.python.org/3/library/socket.html",
            "[2] The Qt Company, \"Qt for Python (PySide6) Documentation,\" Qt Group. Available: https://doc.qt.io/qtforpython-6/",
            "[3] SQLite Consortium, \"SQLite Documentation & C/Python Interface,\" SQLite.org. Available: https://www.sqlite.org/docs.html",
            "[4] Pallets Projects, \"Werkzeug Security Helpers (Password Hashing),\" Available: https://werkzeug.palletsprojects.com/en/stable/utils/#module-werkzeug.security",
            "[5] ReportLab Inc., \"ReportLab PDF Library User Guide,\" Available: https://www.reportlab.com/docs/reportlab-userguide.pdf",
            "[6] G. Rodola, \"psutil — Cross-platform process and system utilities,\" Available: https://psutil.readthedocs.io/",
            "[7] PyInstaller Development Team, \"PyInstaller Manual,\" Available: https://pyinstaller.org/en/stable/",
            "[8] W. Eddy, \"Transmission Control Protocol (TCP),\" IETF RFC 9293, Aug. 2022.",
        ]
        for ref in ieee_refs:
            p = doc.add_paragraph(ref)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.25)
            p.paragraph_format.space_after = Pt(1.5)
            p.paragraph_format.line_spacing = 1.03
            for run in p.runs:
                run.font.size = Pt(8.0)

        # Footer for Pages 2+
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_left = footer.add_run("NetSentinel: Authorized Desktop TCP Port Scanner  |  Mini Project-I (BTY38101)  |  Page ")
        r_left.font.size = Pt(8.5)
        r_left.font.color.rgb = RGBColor(115, 125, 121)
        r_pg = footer.add_run()
        r_pg.font.size = Pt(8.5)
        r_pg.font.color.rgb = RGBColor(115, 125, 121)
        add_page_number_field(r_pg)

    doc.save(OUTPUT_DOCX)
    print(f"Generated: {OUTPUT_DOCX}")


if __name__ == "__main__":
    build_report()
