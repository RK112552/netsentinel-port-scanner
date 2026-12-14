from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUTPUT = Path(__file__).with_name("NetSentinel_Detailed_Project_Report.docx")
doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.75)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10)
styles["Normal"].font.color.rgb = RGBColor(45, 55, 52)
for name, size, color in [("Title", 30, "16352D"), ("Heading 1", 18, "16352D"), ("Heading 2", 13, "267A5A")]:
    st = styles[name]
    st.font.name = "Aptos Display"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor.from_string(color)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tr_pr.append(tbl_header)


def add_heading(text, level=1):
    doc.add_heading(text, level=level)


def add_bullets(items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def add_numbered(items):
    for item in items:
        doc.add_paragraph(item, style="List Number")


def add_table(headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header = table.rows[0]
    set_repeat_table_header(header)
    for i, text in enumerate(headers):
        cell = header.cells[i]
        cell.text = text
        shade(cell, "16352D")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row_data in rows:
        row = table.add_row()
        for i, text in enumerate(row_data):
            row.cells[i].text = str(text)
            row.cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph()

# Cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("NETSENTINEL").bold = True
p.runs[0].font.name = "Aptos Display"
p.runs[0].font.size = Pt(36)
p.runs[0].font.color.rgb = RGBColor.from_string("16352D")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Network Port Scanner")
r.bold = True
r.font.size = Pt(20)
r.font.color.rgb = RGBColor.from_string("267A5A")

for _ in range(4):
    doc.add_paragraph()
p = doc.add_paragraph("College Mini Project / Final Project Report")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Technology: Python • PySide6 • SQLite • Python Socket • ReportLab • PyInstaller")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Prepared for authorized local-network and cybersecurity laboratory use")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph("Project Version: 1.0")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Documentation Date: 13 December 2026")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_page_break()

add_heading("Document Purpose")
doc.add_paragraph("This report documents the complete NetSentinel application in a way that supports project understanding, viva preparation, implementation, deployment, testing, and future improvement. Every major technology and design decision is explained with: (1) why it was used, (2) what problem it solves, and (3) which alternative could have been used instead.")

add_heading("Table of Contents")
doc.add_paragraph("1. Project Introduction\n2. Problem Definition\n3. Objectives and Scope\n4. Functional and Non-Functional Requirements\n5. Technology Stack\n6. System Architecture\n7. Folder Structure\n8. Database Design\n9. Authentication and Security\n10. Scanner Design and Safety\n11. Application Modules\n12. User Interface and Design System\n13. PDF Report Generation\n14. Installation and Execution\n15. Testing Strategy\n16. Known Limitations\n17. Future Enhancements\n18. Viva-Oriented Explanation")

doc.add_page_break()

add_heading("1. Project Introduction", 1)
doc.add_paragraph("NetSentinel is a native Windows desktop application for authorized TCP port checks. It opens in its own PySide6 window, without requiring a browser or code editor. An operator can enter an approved target and a list or range of TCP ports, view Open, Closed, or Unknown results, review saved history, and export a PDF report.")
doc.add_paragraph("The project demonstrates practical integration of networking, desktop UI engineering, database management, authentication, native chart rendering, report generation, input validation, background work, and executable packaging.")

add_heading("2. Problem Definition", 1)
doc.add_paragraph("Manually checking many ports is repetitive and difficult to document. NetSentinel provides a repeatable interface for a limited, authorized scanning scope. It also creates an audit trail because every scan stores the target, date, totals, and individual port results.")
add_bullets([
    "Network administrators need a simple local tool for checking expected TCP services.",
    "Students need a realistic mini-project that demonstrates Python socket programming.",
    "Scan results are easier to compare when they are stored in a database.",
    "Management or instructors may need a PDF copy of a scan event."])

add_heading("3. Objectives and Scope", 1)
add_heading("Primary Objectives", 2)
add_bullets([
    "Provide secure registration and login.",
    "Display basic local network information.",
    "Scan authorized localhost or approved lab hosts.",
    "Separate Open, Closed, and Unknown states.",
    "Save complete result history.",
    "Generate downloadable PDF reports.",
    "Present operational metrics in a native desktop dashboard.",
    "Launch as a standalone Windows application without opening a browser."])
add_heading("Scope Limitations", 2)
add_bullets([
    "TCP connect scanning is the supported scan mode.",
    "Public IP addresses and arbitrary external targets are intentionally blocked.",
    "The system is a laboratory application, not a commercial vulnerability scanner.",
    "No stealth, UDP, SYN, exploit, vulnerability assessment, or penetration-testing feature is included."])

add_heading("4. Functional and Non-Functional Requirements", 1)
add_table(["Type", "Requirement", "Implementation"], [
    ["FR-01", "User registration", "Native dialog with validation and password hashing"],
    ["FR-02", "User login/logout", "Native sign-in dialog and hashed password verification"],
    ["FR-03", "Dashboard", "SQLite aggregates, custom Qt charts and recent activity"],
    ["FR-04", "Network information", "Python socket and psutil"],
    ["FR-05", "TCP port scan", "Python socket connect-ex and background worker thread"],
    ["FR-06", "Scan results", "SQLite port_results table and native detail view"],
    ["FR-07", "Scan history", "SQLite scan_history table with in-app search"],
    ["FR-08", "PDF report", "ReportLab file export"],
    ["FR-09", "Standalone launch", "Windowed PyInstaller executable and double-click launcher"],
    ["NFR-01", "Security", "Password hashes, private local database, prepared SQL statements"],
    ["NFR-02", "Validation", "Email, password, username, port and target validation"],
    ["NFR-03", "Usability", "Native controls, keyboard interaction, and scrollable layouts"],
    ["NFR-04", "Reliability", "Exception handling and Unknown status fallback"],
])

add_heading("5. Technology Stack", 1)
add_table(["Technology", "Purpose", "Why It Is Used", "Alternative / Cost of Replacing"], [
    ["Python", "Main language", "Clear syntax, networking support, and PySide6 ecosystem", "Java or Node.js; more setup and project complexity"],
    ["PySide6 / Qt Widgets", "Native desktop UI", "Creates a resizable Windows window with native controls, dialogs and tables", "Tkinter; smaller standard-library UI toolkit with less styling flexibility"],
    ["Qt Painter", "Data visualization", "Draws the activity trend and port-state ring chart directly in the desktop app", "Separate chart dependency; adds more packaging weight"],
    ["PyInstaller", "Windows packaging", "Builds a windowed standalone executable from the Python entry point", "Manual Python installation and source launch"],
    ["Python Socket", "TCP networking", "Standard library connect-ex check", "Scapy/Nmap wrappers; more dependencies and permissions"],
    ["SQLite", "Database", "Serverless local storage and zero setup", "MySQL/PostgreSQL; external server and higher deployment cost"],
    ["ReportLab", "PDF output", "Generates structured PDF bytes in Python", "wkhtmltopdf or browser print; extra binaries or CSS rendering"],
    ["Werkzeug", "Password security", "PBKDF2-style password hashing and verification", "Plain hashing or plaintext; less safe and not acceptable"],
    ["psutil", "Network interface information", "Cross-platform interface and address discovery", "Platform commands; platform-specific parsing and lower reliability"],
])

add_heading("6. System Architecture", 1)
doc.add_paragraph("The application uses a native Qt desktop interface and a small SQLite data layer. The main UI remains responsive while TCP checks run in a worker thread.")
add_bullets([
    "app.py launches the native PySide6 application.",
    "desktop/auth_dialog.py handles sign-in and account registration.",
    "desktop/main_window.py contains the desktop dashboard, scanner, history and network views.",
    "desktop/database.py stores user accounts, scan history and port findings in SQLite.",
    "desktop/scanner_worker.py runs port checks outside the UI thread.",
    "desktop/reports.py exports scan details to PDF.",
    "desktop/widgets.py provides reusable metric cards and chart painting.",
    "scanner/scanner.py validates and executes TCP connection checks.",
    "database/netsentinel.db stores persistent application data.",
    "tests/ contains native window, data-layer and scanner-scope regression tests."])

add_heading("Data Flow for a Scan", 2)
add_numbered([
    "The user enters a target and port list in the desktop scanner view.",
    "The application validates the target against the authorized allowlist.",
    "The port parser validates ranges and unique port count.",
    "The scanner creates concurrent socket tasks.",
    "Each TCP socket reports Open, Closed, or Unknown.",
    "Scan totals are inserted into scan_history.",
    "Individual results are inserted into port_results.",
    "The native results view and PDF exporter retrieve the saved records."])

add_heading("7. Folder Structure", 1)
doc.add_paragraph("netport scanner/\n├── app.py (desktop entry point)\n├── desktop_app.py\n├── Open NetSentinel.vbs (no-console launcher)\n├── Install NetSentinel.bat\n├── Build NetSentinel EXE.bat\n├── desktop/ (native UI, data, worker, charts and reports)\n├── scanner/ (authorized TCP scanner)\n├── database/ (SQLite database)\n├── tests/ (desktop and scanner-scope tests)\n└── documentation/ (project report and generator)")

add_heading("8. Database Design", 1)
add_heading("Users", 2)
add_table(["Column", "Type", "Purpose"], [
    ["user_id", "INTEGER PK", "Unique account identifier"],
    ["username", "TEXT UNIQUE", "Display name"],
    ["email", "TEXT UNIQUE", "Login identity"],
    ["password_hash", "TEXT", "Never stores the plain password"],
    ["created_at", "DATETIME", "Account creation timestamp"],
])
add_heading("Scan_History", 2)
add_table(["Column", "Type", "Purpose"], [
    ["scan_id", "INTEGER PK", "Unique scan identifier"],
    ["user_id", "INTEGER FK", "User who ran the scan"],
    ["target_ip", "TEXT", "Approved target used"],
    ["scan_date", "DATETIME", "Time of scan"],
    ["total_ports", "INTEGER", "Number of ports checked"],
    ["open_ports", "INTEGER", "Open count"],
    ["closed_ports", "INTEGER", "Closed count"],
])
add_heading("Port_Results", 2)
add_table(["Column", "Type", "Purpose"], [
    ["result_id", "INTEGER PK", "Unique individual result"],
    ["scan_id", "INTEGER FK", "Parent scan"],
    ["port_number", "INTEGER", "TCP port"],
    ["protocol", "TEXT", "Protocol, currently TCP"],
    ["service_name", "TEXT", "Known or Unknown service"],
    ["status", "TEXT", "Open, Closed or Unknown"],
])
doc.add_paragraph("Relationship: one user can perform many scans, and one scan can contain many port results. The foreign keys connect each row and protect referential integrity.")

add_heading("9. Authentication and Security", 1)
add_heading("Password Security", 2)
doc.add_paragraph("Passwords are processed with Werkzeug's generate_password_hash and check_password_hash. The original password is not retained by the database. Password hashing is a one-way operation, unlike reversible encryption.")
add_heading("Login Sessions", 2)
doc.add_paragraph("The desktop application keeps the authenticated user in the current application process. Passwords are checked against Werkzeug password hashes; the original password is never stored. The desktop database is local to the current user or project folder.")
add_heading("SQL Safety", 2)
doc.add_paragraph("Database queries use SQLite parameter placeholders rather than concatenated SQL strings. This prevents common injection payloads from changing query structure.")
add_heading("Why These Controls Are Used", 2)
add_bullets([
    "Plain-text passwords would expose every account if the database were copied.",
    "Unsalted or simple hashes would allow easier offline guessing.",
    "Account-scoped queries keep scan results separated between operators.",
    "Prepared statements prevent submitted text from becoming executable SQL."])

add_heading("10. Scanner Design and Safety", 1)
add_heading("Target Restriction", 2)
doc.add_paragraph("The scanner rejects targets outside the configured authorized allowlist. The default allowlist contains localhost, 127.0.0.1, and ::1. Additional private or loopback lab targets may be added through NETSENTINEL_AUTHORIZED_TARGETS. Public IP addresses are not accepted by the normal application workflow.")
add_heading("Port Validation", 2)
doc.add_paragraph("Port input supports comma-separated values and ranges, such as 22,80,443 or 20-25. The parser removes duplicates, verifies integer values, rejects ports outside 1–65535, and limits each scan to 200 unique ports.")
add_heading("TCP Connection Check", 2)
doc.add_paragraph("Each task opens an AF_INET SOCK_STREAM socket and calls connect_ex. A zero return code means the connection succeeded and the port is Open. A network-related failure is reported as Closed or Unknown. The application does not send application-level payloads or exploit services.")
add_heading("Concurrency", 2)
doc.add_paragraph("A ThreadPoolExecutor runs multiple independent TCP checks concurrently. This is appropriate because socket operations spend time waiting for network responses. A sequential implementation would take much longer for larger port lists.")

add_heading("11. Application Modules", 1)
add_table(["Module", "User Capability"], [
    ["Sign in / Registration", "Open the application with an existing or new operator account"],
    ["Dashboard", "Review scan totals, unique targets, port-state distribution, seven-day activity, recent scans, and most-observed open services"],
    ["Network Information", "View hostname, local IP and interface addresses"],
    ["Port Scanner", "Choose a target and TCP port preset, run authorized checks in a worker thread, and open the saved report"],
    ["Scan Results", "Review Open, Closed, and Unknown findings in a native results table"],
    ["Scan History", "Search previous scans and open details or export reports"],
    ["PDF Reports", "Save a structured scan report using the native file dialog"],
])

add_heading("12. User Interface and Design System", 1)
doc.add_paragraph("The desktop interface is built with PySide6 Qt Widgets. It uses a security-operations visual language: deep charcoal and green tones, compact panels, clear spacing, monospace telemetry, restrained borders, and status colors.")
add_bullets([
    "Dark background reduces visual fatigue and supports a monitoring aesthetic.",
    "Green is reserved for primary actions and positive Open states.",
    "Gray and neutral borders separate information without excessive decoration.",
    "Summary cards show all-time scans, unique targets, checked ports, and open observations.",
    "A seven-day trend chart and Open/Closed/Unknown distribution make scan history easier to interpret.",
    "Recent scans, frequently observed open services, and clear empty states support common operator workflows.",
    "A background worker keeps the window responsive while a scan runs.",
    "Native tables, dialogs, file pickers and keyboard interaction keep common workflows inside the app.",
    "A left navigation rail keeps dashboard, scanner, history and network views consistent."])

add_heading("13. PDF Report Generation", 1)
doc.add_paragraph("ReportLab creates a structured A4 PDF with scan metadata and a table of port numbers, protocols, services and statuses. The desktop file dialog lets the operator choose where to save the report.")

add_heading("14. Installation and Execution", 1)
add_heading("Prerequisites", 2)
add_bullets(["Windows 10/11 or compatible environment", "Python 3.10 or later", "PowerShell or Command Prompt", "Internet access only for initial package installation"])
add_heading("Steps", 2)
add_numbered([
    "Extract or open the netport scanner project folder.",
    "Run Install NetSentinel.bat if the virtual environment or packages are missing.",
    "Double-click Open NetSentinel.vbs to open the native desktop window without a console.",
    "Choose Sign in, Create account, or Open demo workspace.",
    "Optionally run Build NetSentinel EXE.bat to create dist\\NetSentinel.exe."])
doc.add_paragraph("Run the regression tests with: .\\.venv\\Scripts\\python.exe -m unittest discover -s tests. The desktop application does not start a web server or open a browser.")
add_heading("Adding an Authorized Lab Target", 2)
doc.add_paragraph("Set NETSENTINEL_AUTHORIZED_TARGETS before launching the desktop app. Example: $env:NETSENTINEL_AUTHORIZED_TARGETS='localhost,127.0.0.1,::1,192.168.1.10'; .\\.venv\\Scripts\\python.exe app.py. The application still should only be used for systems the operator owns or is authorized to test.")

add_heading("15. Testing Strategy", 1)
add_table(["Test", "Input", "Expected Result"], [
    ["Registration", "Unique username and valid email/password", "Account created"],
    ["Duplicate registration", "Existing email or username", "Clear validation message"],
    ["Login", "Demo or registered credentials", "Native dashboard opens"],
    ["Desktop launch", "Run app.py or Open NetSentinel.vbs", "Native window opens without a browser"],
    ["Dashboard analytics", "Recorded Open, Closed and Unknown results", "Correct totals, seven-day trend, service ranking, and empty states"],
    ["Invalid port", "0, abc or 70000", "Input error"],
    ["Unauthorized host", "Public IP", "Blocked by allowlist"],
    ["Local scan", "127.0.0.1 with valid ports", "Result rows and saved scan"],
    ["History", "Saved scan ID", "Scan details and PDF link"],
])

add_heading("16. Known Limitations", 1)
add_bullets([
    "SQLite may be sufficient for the college project but may not suit many concurrent users.",
    "TCP connect scanning may classify filtered or timeout states inconsistently.",
    "Local IP resolution can be unavailable on hosts with unusual DNS or interface configuration.",
    "The included demo account provides convenience and is not intended for sensitive production use.",
    "The standalone executable may be large because it bundles the Qt desktop runtime."])

add_heading("17. Future Enhancements", 1)
add_bullets([
    "Role-based administrator and standard-user permissions.",
    "Rate limits and scan scheduling.",
    "Structured local logging and audit events.",
    "Configurable scanner timeout and worker count.",
    "A signed Windows installer and automatic application updates.",
    "Encrypted database backups for operator-managed records."])

add_heading("18. Viva-Oriented Explanation", 1)
add_heading("Why PySide6?", 2)
doc.add_paragraph("PySide6 provides a native desktop window with Qt controls, tables, dialogs and drawing APIs. It lets the application launch and run without a browser or local web server.")
add_heading("Why SQLite?", 2)
doc.add_paragraph("SQLite is serverless and stores the database in a file. It does not require MySQL or XAMPP installation and is suitable for a self-contained college project.")
add_heading("Why Socket Programming?", 2)
doc.add_paragraph("Python's socket library is the direct networking mechanism for opening a TCP connection and observing whether it succeeds. This demonstrates the core concept without a separate command-line scanning tool.")
add_heading("Why Hashing instead of Encryption?", 2)
doc.add_paragraph("Password hashes are deliberately not reversible. The application compares a newly hashed verification input against the stored hash. Encryption could recover the original password and unnecessarily increases database risk.")
add_heading("Why Allowlist Authorization?", 2)
doc.add_paragraph("Network scanning can affect or disturb systems. Restricting the application to localhost and explicitly approved lab targets makes the project safe and responsible.")

add_heading("Conclusion", 1)
doc.add_paragraph("NetSentinel combines a native desktop workspace with practical networking, authentication, SQLite persistence, visual reporting and PDF export. The implementation is intentionally scoped to authorized TCP checking and can be launched as a standalone Windows application.")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run("NetSentinel • Detailed Project Report")
run.font.size = Pt(8)
run.font.color.rgb = RGBColor(120, 130, 126)

doc.save(OUTPUT)
print(OUTPUT)
