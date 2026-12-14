import socket
import sqlite3
from pathlib import Path

import psutil
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView, QFileDialog, QFrame, QGridLayout, QHBoxLayout,
    QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox, QProgressBar,
    QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from config import Config
from scanner.scanner import is_authorized_target, parse_ports
from .reports import write_scan_report
from .scanner_worker import ScanWorker
from .widgets import ActivityChart, MetricCard, Panel, StatusDonut, legend_row


APP_STYLES = """
QMainWindow { background:#08110f; color:#e7f2ed; font-family:"Segoe UI"; font-size:12px; }
QWidget { color:#e7f2ed; font-family:"Segoe UI"; font-size:12px; }
QFrame#sidebar { background:#091310; border-right:1px solid #20352f; }
QFrame#workspace, QWidget#workspace, QWidget#pageBody, QWidget#pageViewport { background:#08110f; }
QFrame#topbar { background:#091310; border-bottom:1px solid #20352f; }
QFrame#operatorCard { background:#0d1c17; border:1px solid #1e352d; border-radius:8px; }
QDialog { background:#0b1512; }
QLabel#authTitle { color:#edf6f2; font-size:22px; font-weight:650; }
QFrame#panel, QFrame#metricCard, QFrame#metricCardAccent, QFrame#authCard {
  background:#0d1916; border:1px solid #20352f; border-radius:10px;
}
QFrame#metricCardAccent { border-color:#315b4b; background:#0e1c17; }
QFrame#authTabBar { background:#08110f; border:1px solid #20352f; border-radius:8px; }
QPushButton#authTabButton {
  background:transparent; border:1px solid transparent; border-radius:6px;
  color:#82978f; padding:8px 12px; font-weight:600;
}
QPushButton#authTabButton:hover { color:#d5e4dc; }
QPushButton#authTabButton:checked {
  background:#12251e; border-color:#29483d; color:#63e6b0;
}
QLabel#authError, QLabel#inlineError {
  background:#281316; border:1px solid #6e2d35; border-radius:7px;
  color:#f3b4bc; padding:9px 12px; font-size:11px;
}
QLabel#authDivider { color:#6f857c; font-size:10px; font-weight:600; letter-spacing:1px; }
QFrame#authDividerLine { background:#20352f; max-height:1px; border:0; }
QLabel#authHint { color:#6f857c; font-size:10px; }
QPushButton#authToggleButton {
  background:#091410; border:1px solid #29483d; border-radius:7px;
  color:#82978f; padding:0 10px; font-size:11px; font-weight:600;
}
QPushButton#authToggleButton:hover { border-color:#477661; color:#edf6f2; }
QPushButton#authToggleButton:checked { border-color:#315b4b; color:#63e6b0; }
QLabel#brandMark { background:#11251d; border:1px solid #63e6b0; border-radius:9px; color:#63e6b0; font-size:20px; font-weight:700; }
QLabel#brandName { color:#edf6f2; font-size:16px; font-weight:700; }
QLabel#eyebrow { color:#63e6b0; font-family:"Consolas"; font-size:9px; font-weight:700; letter-spacing:1px; }
QLabel#pageTitle { color:#edf6f2; font-size:26px; font-weight:650; }
QLabel#pageSubtitle, QLabel#panelSubtitle, QLabel#metricNote, QLabel#mutedText { color:#82978f; }
QLabel#panelTitle { color:#edf6f2; font-size:14px; font-weight:650; }
QLabel#metricLabel { color:#82978f; font-family:"Consolas"; font-size:9px; font-weight:600; letter-spacing:1px; }
QLabel#metricValue { color:#edf6f2; font-family:"Consolas"; font-size:25px; font-weight:700; }
QLabel#metricValueAccent { color:#63e6b0; font-family:"Consolas"; font-size:25px; font-weight:700; }
QLabel#metricNote { font-size:10px; }
QLabel#topbarTitle { color:#dbe8e2; font-size:13px; font-weight:600; }
QLabel#statusBadgeReady {
  background:#10251e; border:1px solid #244739; border-radius:11px;
  color:#63e6b0; font-family:"Consolas"; font-size:9px; font-weight:700; padding:4px 10px;
}
QLabel#statusBadgeScanning {
  background:#262010; border:1px solid #6b5624; border-radius:11px;
  color:#e9c46a; font-family:"Consolas"; font-size:9px; font-weight:700; padding:4px 10px;
}
QLabel#userPill {
  background:#10211b; border:1px solid #29483d; border-radius:14px;
  color:#d5e4dc; padding:5px 13px; font-weight:600;
}
QLabel#formLabel { color:#b9c9c2; font-size:11px; font-weight:600; }
QLabel#legendLabel { color:#9eb1a8; font-size:10px; }
QLabel#legendValue, QLabel#serviceCount { color:#dce9e3; font-family:"Consolas"; font-size:10px; font-weight:600; }
QFrame#serviceRow { border-bottom:1px solid #182c25; }
QLabel#safetyBanner, QLabel#authSafety { background:#10231b; border:1px solid #28483a; border-radius:7px; color:#a9c5b7; padding:11px 13px; }
QPushButton { background:#12221c; border:1px solid #29483d; border-radius:7px; color:#c8d8d0; padding:9px 14px; font-weight:600; }
QPushButton:hover { background:#182d24; border-color:#477661; color:#edf6f2; }
QPushButton:pressed { background:#0d1916; }
QPushButton:disabled { background:#0d1916; border-color:#1a2b25; color:#536860; }
QPushButton#primaryButton { background:#63e6b0; border:1px solid #63e6b0; color:#082018; }
QPushButton#primaryButton:hover { background:#82efc2; border-color:#82efc2; }
QPushButton#primaryButton:disabled { background:#275945; border-color:#275945; color:#091a14; }
QPushButton#secondaryButton { background:transparent; border:1px solid #315b4b; color:#63e6b0; }
QPushButton#secondaryButton:hover { background:#122921; border-color:#63e6b0; color:#82efc2; }
QPushButton#chipButton {
  background:#10211b; border:1px solid #29483d; border-radius:14px;
  color:#b9c9c2; padding:5px 12px; font-size:11px; font-weight:600;
}
QPushButton#chipButton:hover { background:#173127; border-color:#63e6b0; color:#edf6f2; }
QPushButton#navButton { background:transparent; border:1px solid transparent; border-radius:7px; color:#92a79e; text-align:left; padding:11px 12px; }
QPushButton#navButton:hover { background:#10211b; color:#edf6f2; }
QPushButton#navButton:checked { background:#10251f; border-color:#244739; color:#63e6b0; }
QPushButton#quietButton { background:transparent; border-color:transparent; color:#82978f; }
QLineEdit, QComboBox { background:#091410; border:1px solid #29483d; border-radius:7px; color:#edf6f2; padding:9px 12px; selection-background-color:#267a5a; }
QLineEdit:focus, QComboBox:focus { border-color:#63e6b0; }
QLineEdit::placeholder { color:#657a71; }
QTableWidget { background:transparent; border:0; color:#c5d4cd; gridline-color:#20352f; selection-background-color:#153329; selection-color:#edf6f2; outline:0; }
QHeaderView::section { background:#0d1916; border:0; border-bottom:1px solid #29483d; color:#82978f; font-family:"Consolas"; font-size:9px; font-weight:600; padding:10px 8px; }
QTableWidget::item { border-bottom:1px solid #1b3029; padding:7px; }
QTableWidget::item:hover { background:#11241d; }
QScrollArea { border:0; background:#08110f; }
QScrollBar:vertical { background:#08110f; width:10px; margin:2px; }
QScrollBar::handle:vertical { background:#1f382f; border-radius:4px; min-height:28px; }
QScrollBar::handle:vertical:hover { background:#315b4b; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background:none; }
QScrollBar:horizontal { background:#08110f; height:10px; margin:2px; }
QScrollBar::handle:horizontal { background:#1f382f; border-radius:4px; min-width:28px; }
QScrollBar::handle:horizontal:hover { background:#315b4b; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width:0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background:none; }
QProgressBar { background:#091410; border:1px solid #29483d; border-radius:5px; color:#edf6f2; text-align:center; max-height:8px; }
QProgressBar::chunk { background:#63e6b0; border-radius:4px; }
QMessageBox { background:#0d1916; }
"""


def _scroll_page(content):
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.viewport().setObjectName("pageViewport")
    scroll.viewport().setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    scroll.setWidget(content)
    return scroll


def _styled_item(value, scan_id=None, color=None, bold=False, align=None):
    item = _item(value, scan_id)
    if color:
        item.setForeground(QColor(color))
    if bold:
        font = QFont()
        font.setWeight(QFont.Weight.DemiBold)
        item.setFont(font)
    if align is not None:
        item.setTextAlignment(align)
    return item


def _chip_button(text, callback):
    button = QPushButton(text)
    button.setObjectName("chipButton")
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.clicked.connect(callback)
    return button


def _table(headers):
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setObjectName("dataTable")
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setShowGrid(False)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(39)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    return table


def _item(value, scan_id=None):
    item = QTableWidgetItem(str(value))
    if scan_id is not None:
        item.setData(Qt.ItemDataRole.UserRole, scan_id)
    return item


class MainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, store, user, parent=None):
        super().__init__(parent)
        self.store = store
        self.user = user
        self.worker = None
        self.current_scan_id = None
        self.setWindowTitle("NetSentinel")
        self.setMinimumSize(1080, 700)
        self.resize(1440, 920)
        self.setStyleSheet(APP_STYLES)

        central = QFrame()
        central.setObjectName("workspace")
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_sidebar())

        content = QFrame()
        content.setObjectName("workspace")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        content_layout.addWidget(self._build_topbar())
        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack, 1)
        root.addWidget(content, 1)
        self.setCentralWidget(central)

        self.pages = {
            "dashboard": self._build_dashboard_page(),
            "scanner": self._build_scanner_page(),
            "history": self._build_history_page(),
            "network": self._build_network_page(),
            "results": self._build_results_page(),
        }
        for page in self.pages.values():
            self.stack.addWidget(page)
        self._navigate("dashboard")

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(238)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 20, 16, 18)
        layout.setSpacing(6)

        brand = QHBoxLayout()
        mark = QLabel("N")
        mark.setObjectName("brandMark")
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setFixedSize(38, 38)
        name = QLabel("NetSentinel")
        name.setObjectName("brandName")
        brand.addWidget(mark)
        brand.addWidget(name)
        brand.addStretch(1)
        layout.addLayout(brand)
        layout.addSpacing(28)

        section = QLabel("WORKSPACE")
        section.setObjectName("eyebrow")
        section.setContentsMargins(10, 0, 0, 8)
        layout.addWidget(section)

        self.nav_buttons = {}
        for key, label in (
            ("dashboard", "◫   Overview"),
            ("scanner", "⌕   Port scanner"),
            ("history", "▤   Scan history"),
            ("network", "⌘   Network info"),
        ):
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda _checked=False, page=key: self._navigate(page))
            self.nav_buttons[key] = button
            layout.addWidget(button)

        layout.addStretch(1)
        scope = QLabel("Scanning is restricted to loopback and explicitly authorized private targets.")
        scope.setObjectName("mutedText")
        scope.setWordWrap(True)
        scope.setContentsMargins(9, 9, 9, 10)
        layout.addWidget(scope)

        operator_card = QFrame()
        operator_card.setObjectName("operatorCard")
        op_layout = QVBoxLayout(operator_card)
        op_layout.setContentsMargins(12, 10, 12, 10)
        op_layout.setSpacing(3)
        op_eyebrow = QLabel("SIGNED IN AS")
        op_eyebrow.setObjectName("eyebrow")
        op_name = QLabel(self.user["username"])
        op_name.setStyleSheet("color:#edf6f2; font-weight:650; font-size:12px;")
        op_email = QLabel(self.user.get("email", ""))
        op_email.setObjectName("mutedText")
        op_email.setStyleSheet("font-size:10px;")
        op_layout.addWidget(op_eyebrow)
        op_layout.addWidget(op_name)
        if self.user.get("email"):
            op_layout.addWidget(op_email)
        layout.addWidget(operator_card)
        layout.addSpacing(6)

        self.logout_button = QPushButton("↪   Sign out")
        self.logout_button.setObjectName("navButton")
        self.logout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_button.clicked.connect(self.logout_requested.emit)
        layout.addWidget(self.logout_button)
        return sidebar

    def _build_topbar(self):
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar.setFixedHeight(64)
        layout = QHBoxLayout(topbar)
        layout.setContentsMargins(26, 0, 26, 0)
        self.topbar_title = QLabel("Overview")
        self.topbar_title.setObjectName("topbarTitle")
        layout.addWidget(self.topbar_title)
        layout.addStretch(1)
        self.status_badge = QLabel("●  READY")
        self.status_badge.setObjectName("statusBadgeReady")
        self.status_badge.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.status_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        user = QLabel(self.user["username"])
        user.setObjectName("userPill")
        user.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout.addSpacing(10)
        layout.addWidget(user, 0, Qt.AlignmentFlag.AlignVCenter)
        return topbar

    def _page_body(self):
        body = QWidget()
        body.setObjectName("pageBody")
        body.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(28, 24, 28, 30)
        layout.setSpacing(18)
        return body, layout

    def _heading(self, layout, eyebrow, title, subtitle, action=None):
        row = QHBoxLayout()
        text = QVBoxLayout()
        text.setSpacing(5)
        overline = QLabel(eyebrow.upper())
        overline.setObjectName("eyebrow")
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        sub = QLabel(subtitle)
        sub.setObjectName("pageSubtitle")
        sub.setWordWrap(True)
        text.addWidget(overline)
        text.addWidget(heading)
        text.addWidget(sub)
        row.addLayout(text)
        row.addStretch(1)
        if action:
            row.addWidget(action, 0, Qt.AlignmentFlag.AlignBottom)
        layout.addLayout(row)
        return heading

    def _build_dashboard_page(self):
        body, layout = self._page_body()
        new_scan = QPushButton("＋  New authorized scan")
        new_scan.setObjectName("primaryButton")
        new_scan.setCursor(Qt.CursorShape.PointingHandCursor)
        new_scan.clicked.connect(lambda: self._navigate("scanner"))
        self._heading(
            layout, "Security operations / overview", "Security dashboard",
            "A clear view of authorized scan activity and observed TCP port states.",
            new_scan,
        )

        self.metric_cards = {}
        metrics = QGridLayout()
        metrics.setSpacing(12)
        definitions = [
            ("scans", "Total scans", "All-time scan records", False),
            ("targets", "Authorized targets", "Unique targets in your history", False),
            ("ports", "Ports checked", "Across all recorded scans", False),
            ("open", "Open observations", "Open results across scan history", True),
        ]
        for index, (key, label, note, accent) in enumerate(definitions):
            card = MetricCard(label, "0", note, accent)
            self.metric_cards[key] = card
            metrics.addWidget(card, 0, index)
        layout.addLayout(metrics)

        chart_row = QHBoxLayout()
        chart_row.setSpacing(12)
        trend_panel = Panel("Scan activity", "Completed scans over the last seven days")
        self.activity_chart = ActivityChart()
        trend_panel.body.addWidget(self.activity_chart)
        chart_row.addWidget(trend_panel, 3)

        status_panel = Panel("Port status", "Results across all recorded scans")
        status_content = QHBoxLayout()
        self.status_chart = StatusDonut()
        status_content.addWidget(self.status_chart, 1)
        legend = QVBoxLayout()
        legend.setSpacing(12)
        self.status_legend = {}
        for name, color in (
            ("Open", "#63e6b0"),
            ("Closed", "#567168"),
            ("Unknown", "#e9c46a"),
        ):
            row = legend_row(name, "0", color)
            self.status_legend[name] = row.itemAt(3).widget()
            legend.addLayout(row)
        status_content.addLayout(legend)
        status_panel.body.addLayout(status_content)
        chart_row.addWidget(status_panel, 2)
        layout.addLayout(chart_row)

        lower = QHBoxLayout()
        lower.setSpacing(12)
        recent_panel = Panel("Recent scans", "Double-click any scan to inspect port findings")
        self.recent_table = _table(["Target", "Date", "Ports", "Open"])
        self.recent_table.setCursor(Qt.CursorShape.PointingHandCursor)
        self.recent_table.cellDoubleClicked.connect(self._open_recent_scan)
        recent_panel.body.addWidget(self.recent_table)
        lower.addWidget(recent_panel, 3)

        services_panel = Panel("Most observed open services", "By open result count in your history")
        self.services_list = QVBoxLayout()
        self.services_list.setSpacing(0)
        services_panel.body.addLayout(self.services_list)
        services_panel.body.addStretch(1)
        scope_note = QLabel("✓   Scanning is limited to targets explicitly authorized in this installation.")
        scope_note.setObjectName("mutedText")
        scope_note.setWordWrap(True)
        services_panel.body.addWidget(scope_note)
        lower.addWidget(services_panel, 2)
        layout.addLayout(lower)
        layout.addStretch(1)
        return _scroll_page(body)

    def _build_scanner_page(self):
        body, layout = self._page_body()
        self._heading(
            layout, "Authorized TCP analysis", "Port scanner",
            "Check selected TCP ports on a target approved for this installation.",
        )

        form_panel = Panel("Configure scan", "Only loopback or explicitly allowlisted private targets are accepted.")
        self.scan_error = QLabel()
        self.scan_error.setObjectName("inlineError")
        self.scan_error.setWordWrap(True)
        self.scan_error.hide()
        form_panel.body.addWidget(self.scan_error)

        target_label = QLabel("Target host")
        target_label.setObjectName("formLabel")
        self.target_input = QLineEdit("127.0.0.1")
        self.target_input.setPlaceholderText("localhost or approved IP")
        self.target_input.setClearButtonEnabled(True)
        self.target_input.textChanged.connect(self.scan_error.hide)
        self.target_input.returnPressed.connect(self._start_scan)
        target_help = QLabel("Public and non-allowlisted targets are blocked before scanning.")
        target_help.setObjectName("mutedText")

        ports_label = QLabel("TCP ports")
        ports_label.setObjectName("formLabel")
        self.ports_input = QLineEdit("22,80,443,8080")
        self.ports_input.setPlaceholderText("22,80,443 or 20-25")
        self.ports_input.setClearButtonEnabled(True)
        self.ports_input.textChanged.connect(self.scan_error.hide)
        self.ports_input.returnPressed.connect(self._start_scan)
        ports_help = QLabel("Comma-separated ports or ranges; maximum 200 unique ports.")
        ports_help.setObjectName("mutedText")

        form = QGridLayout()
        form.setHorizontalSpacing(18)
        form.setVerticalSpacing(9)
        form.addWidget(target_label, 0, 0)
        form.addWidget(ports_label, 0, 1)
        form.addWidget(self.target_input, 1, 0)
        form.addWidget(self.ports_input, 1, 1)
        form.addWidget(target_help, 2, 0)
        form.addWidget(ports_help, 2, 1)
        form.setColumnStretch(0, 1)
        form.setColumnStretch(1, 1)
        form_panel.body.addLayout(form)

        target_chips = QHBoxLayout()
        target_chips.setSpacing(8)
        target_lbl = QLabel("Quick targets")
        target_lbl.setObjectName("mutedText")
        target_chips.addWidget(target_lbl)
        for host in ("127.0.0.1", "localhost", "::1"):
            target_chips.addWidget(_chip_button(
                host, lambda _checked=False, value=host: self.target_input.setText(value),
            ))
        target_chips.addStretch(1)
        form_panel.body.addLayout(target_chips)

        preset_row = QHBoxLayout()
        preset_row.setSpacing(8)
        preset_lbl = QLabel("Port presets")
        preset_lbl.setObjectName("mutedText")
        preset_row.addWidget(preset_lbl)
        for label, ports in (
            ("Common", "22,80,443,8080"),
            ("Web", "80,443,8000,8080,8443"),
            ("Database", "3306,5432,6379,27017"),
            ("Remote access", "22,3389,5900"),
        ):
            preset_row.addWidget(_chip_button(
                label, lambda _checked=False, value=ports: self.ports_input.setText(value),
            ))
        preset_row.addStretch(1)
        form_panel.body.addLayout(preset_row)

        action_row = QHBoxLayout()
        action_row.setSpacing(12)
        self.scan_button = QPushButton("Run authorized scan  →")
        self.scan_button.setObjectName("primaryButton")
        self.scan_button.setMinimumHeight(43)
        self.scan_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.scan_button.clicked.connect(self._start_scan)
        self.scan_status = QLabel("Results will be saved to your scan history.")
        self.scan_status.setObjectName("mutedText")
        action_row.addWidget(self.scan_button)
        action_row.addWidget(self.scan_status, 1)
        form_panel.body.addLayout(action_row)

        self.scan_progress = QProgressBar()
        self.scan_progress.setRange(0, 0)
        self.scan_progress.setTextVisible(False)
        self.scan_progress.hide()
        form_panel.body.addWidget(self.scan_progress)
        layout.addWidget(form_panel)

        safety = QLabel("Use this scanner only on systems you own or have explicit permission to assess.")
        safety.setObjectName("safetyBanner")
        safety.setWordWrap(True)
        layout.addWidget(safety)
        layout.addStretch(1)
        return _scroll_page(body)

    def _build_history_page(self):
        body, layout = self._page_body()
        new_scan = QPushButton("＋  New scan")
        new_scan.setObjectName("primaryButton")
        new_scan.setCursor(Qt.CursorShape.PointingHandCursor)
        new_scan.clicked.connect(lambda: self._navigate("scanner"))
        self._heading(
            layout, "Scan archive", "Scan history",
            "Review saved results and export reports for your authorized scans.",
            new_scan,
        )

        panel = Panel("All scans", "Search by scan ID or target host · double-click a row to inspect")
        toolbar = QHBoxLayout()
        self.history_search = QLineEdit()
        self.history_search.setPlaceholderText("Search target or scan ID")
        self.history_search.setClearButtonEnabled(True)
        self.history_search.textChanged.connect(self._filter_history)
        toolbar.addWidget(self.history_search, 1)
        open_button = QPushButton("Open details")
        open_button.setCursor(Qt.CursorShape.PointingHandCursor)
        open_button.clicked.connect(self._open_selected_history)
        export_button = QPushButton("Export PDF")
        export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        export_button.clicked.connect(self._export_selected_history)
        toolbar.addWidget(open_button)
        toolbar.addWidget(export_button)
        panel.body.addLayout(toolbar)
        self.history_table = _table(["Scan", "Target", "Date", "Ports", "Open", "Closed"])
        self.history_table.setCursor(Qt.CursorShape.PointingHandCursor)
        self.history_table.cellDoubleClicked.connect(self._open_history_row)
        panel.body.addWidget(self.history_table)
        self.history_count = QLabel("")
        self.history_count.setObjectName("mutedText")
        panel.body.addWidget(self.history_count)
        layout.addWidget(panel)
        layout.addStretch(1)
        return _scroll_page(body)

    def _build_network_page(self):
        body, layout = self._page_body()
        refresh = QPushButton("↻  Refresh details")
        refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh.clicked.connect(self._refresh_network)
        self._heading(
            layout, "Local system", "Network information",
            "Interface details detected on this machine. Addresses are shown for context only.",
            refresh,
        )

        self.network_metrics = QHBoxLayout()
        self.network_metric_cards = {}
        for key, label, note in (
            ("hostname", "Hostname", "This application host"),
            ("local_ip", "Local IPv4", "Resolved from the local hostname"),
            ("addresses", "Addresses detected", "Across available interfaces"),
        ):
            card = MetricCard(label, "—", note)
            self.network_metric_cards[key] = card
            self.network_metrics.addWidget(card)
        layout.addLayout(self.network_metrics)

        panel = Panel("Network interfaces", "IPv4 and IPv6 addresses available to the local host")
        self.interface_table = _table(["Interface", "Address family", "Address"])
        panel.body.addWidget(self.interface_table)
        layout.addWidget(panel)
        layout.addStretch(1)
        return _scroll_page(body)

    def _build_results_page(self):
        body, layout = self._page_body()
        self.results_heading = QLabel("Scan details")
        self.results_heading.setObjectName("pageTitle")
        self.results_meta = QLabel("")
        self.results_meta.setObjectName("pageSubtitle")
        title_column = QVBoxLayout()
        title_column.setSpacing(5)
        title_column.addWidget(self.results_heading)
        title_column.addWidget(self.results_meta)

        heading = QHBoxLayout()
        heading.addLayout(title_column)
        heading.addStretch(1)
        back_button = QPushButton("←  Scan history")
        back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        back_button.clicked.connect(lambda: self._navigate("history"))
        rescan_button = QPushButton("New scan")
        rescan_button.setObjectName("secondaryButton")
        rescan_button.setCursor(Qt.CursorShape.PointingHandCursor)
        rescan_button.clicked.connect(lambda: self._navigate("scanner"))
        export_button = QPushButton("Download PDF  ↓")
        export_button.setObjectName("primaryButton")
        export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        export_button.clicked.connect(self._export_current_scan)
        heading.addWidget(back_button)
        heading.addWidget(rescan_button)
        heading.addWidget(export_button)
        layout.addLayout(heading)

        self.result_metrics = QHBoxLayout()
        self.result_metric_cards = {}
        for key, label, note in (
            ("total", "Ports checked", "TCP checks in this scan"),
            ("open", "Open", "Accepting a TCP connection"),
            ("closed", "Closed", "Connection was refused"),
            ("unknown", "Unknown", "No conclusive response"),
        ):
            card = MetricCard(label, "0", note, key == "open")
            self.result_metric_cards[key] = card
            self.result_metrics.addWidget(card)
        layout.addLayout(self.result_metrics)

        panel = Panel("Port findings", "Individual TCP connection results")
        self.results_table = _table(["Port", "Protocol", "Service", "Status"])
        panel.body.addWidget(self.results_table)
        layout.addWidget(panel)
        layout.addStretch(1)
        return _scroll_page(body)

    def _navigate(self, name):
        if name not in self.pages:
            return
        self.stack.setCurrentWidget(self.pages[name])
        titles = {
            "dashboard": "Security operations / Overview",
            "scanner": "Authorized TCP analysis / Port scanner",
            "history": "Scan archive / Scan history",
            "network": "Local system / Network information",
            "results": "Scan archive / Scan details",
        }
        self.topbar_title.setText(titles.get(name, "Network security workspace"))
        for key, button in self.nav_buttons.items():
            button.setChecked(key == name)
        if name == "dashboard":
            self._refresh_dashboard()
        elif name == "history":
            self._refresh_history()
        elif name == "network":
            self._refresh_network()

    def _refresh_dashboard(self):
        data = self.store.dashboard_data(self.user["user_id"])
        totals = data["totals"]
        self.metric_cards["scans"].set_value(totals["scans"])
        self.metric_cards["targets"].set_value(totals["targets"])
        self.metric_cards["ports"].set_value(totals["total_ports"])
        self.metric_cards["open"].set_value(totals["open_ports"])
        self.activity_chart.set_data(data["activity_labels"], data["activity_values"])
        self.status_chart.set_data(data["statuses"])

        for name, value in data["statuses"].items():
            self.status_legend[name].setText(str(value))

        recent = data["recent"]
        self.recent_table.clearSpans()
        self.recent_table.clearContents()
        self.recent_table.setRowCount(max(len(recent), 1))
        if not recent:
            self.recent_table.setItem(
                0, 0, QTableWidgetItem("No scans yet — run an authorized scan to get started."),
            )
            self.recent_table.setSpan(0, 0, 1, self.recent_table.columnCount())
        for row_index, scan in enumerate(recent):
            values = (
                scan["target_ip"], scan["scan_date"],
                scan["total_ports"], scan["open_ports"],
            )
            for col_index, value in enumerate(values):
                color = "#63e6b0" if col_index == 3 and scan["open_ports"] > 0 else None
                self.recent_table.setItem(
                    row_index, col_index,
                    _styled_item(
                        value,
                        scan["scan_id"] if col_index == 0 else None,
                        color=color,
                        bold=bool(color),
                    ),
                )

        while self.services_list.count():
            item = self.services_list.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        if data["services"]:
            for service in data["services"]:
                holder = QFrame()
                holder.setObjectName("serviceRow")
                holder.setMinimumHeight(36)
                row = QHBoxLayout(holder)
                row.setContentsMargins(2, 0, 2, 0)
                name = QLabel(service["service_name"])
                count = QLabel(str(service["count"]))
                count.setObjectName("serviceCount")
                row.addWidget(name)
                row.addStretch(1)
                row.addWidget(count)
                self.services_list.addWidget(holder)
        else:
            empty = QLabel("No open service results recorded.")
            empty.setObjectName("mutedText")
            self.services_list.addWidget(empty)

    def _start_scan(self):
        self.scan_error.hide()
        target = self.target_input.text().strip()
        if not target:
            self.scan_error.setText("Enter an authorized target hostname or IP address.")
            self.scan_error.show()
            self.target_input.setFocus()
            return
        try:
            ports = parse_ports(self.ports_input.text())
        except ValueError as error:
            self.scan_error.setText(str(error))
            self.scan_error.show()
            self.ports_input.setFocus()
            return
        if not is_authorized_target(target, Config.AUTHORIZED_TARGETS):
            self.scan_error.setText(
                "Target is not in the authorized loopback/private-target allowlist."
            )
            self.scan_error.show()
            self.target_input.setFocus()
            return
        if self.worker and self.worker.isRunning():
            return

        self.scan_button.setEnabled(False)
        self.logout_button.setEnabled(False)
        self.scan_progress.show()
        self.status_badge.setObjectName("statusBadgeScanning")
        self.status_badge.setText("●  SCANNING")
        self.status_badge.style().polish(self.status_badge)
        self.scan_status.setText(f"Checking {len(ports)} TCP ports on {target}…")
        self.worker = ScanWorker(target, ports)
        self.worker.completed.connect(lambda results: self._scan_completed(target, results))
        self.worker.failed.connect(self._scan_failed)
        self.worker.finished.connect(self._scan_finished)
        self.worker.start()

    def _scan_completed(self, target, results):
        try:
            scan_id = self.store.save_scan(self.user["user_id"], target, results)
        except sqlite3.Error as error:
            self.scan_status.setText("Scan finished, but saving its results failed.")
            QMessageBox.critical(self, "Could not save scan", str(error))
            return
        self.scan_status.setText("Scan completed and saved.")
        self._refresh_dashboard()
        self._show_scan_details(scan_id)

    def _scan_failed(self, message):
        self.scan_status.setText("Scan could not be completed.")
        self.scan_error.setText(message)
        self.scan_error.show()

    def _scan_finished(self):
        self.scan_button.setEnabled(True)
        self.logout_button.setEnabled(True)
        self.scan_progress.hide()
        self.status_badge.setObjectName("statusBadgeReady")
        self.status_badge.setText("●  READY")
        self.status_badge.style().polish(self.status_badge)
        if self.worker:
            self.worker.deleteLater()
            self.worker = None

    def _refresh_history(self):
        self.history_rows = self.store.history(self.user["user_id"])
        self._filter_history(self.history_search.text())

    def _filter_history(self, query):
        query = query.strip().lower()
        rows = [
            scan for scan in getattr(self, "history_rows", [])
            if query in f"{scan['scan_id']} {scan['target_ip']} {scan['scan_date']}".lower()
        ]
        self.history_table.setRowCount(len(rows))
        for row_index, scan in enumerate(rows):
            values = (
                f"#{scan['scan_id']}", scan["target_ip"], scan["scan_date"],
                scan["total_ports"], scan["open_ports"], scan["closed_ports"],
            )
            for col_index, value in enumerate(values):
                color = "#63e6b0" if col_index == 4 and scan["open_ports"] > 0 else None
                self.history_table.setItem(
                    row_index, col_index,
                    _styled_item(
                        value,
                        scan["scan_id"] if col_index == 0 else None,
                        color=color,
                        bold=bool(color),
                    ),
                )
        self.visible_history = rows
        self.history_count.setText(f"{len(rows)} of {len(getattr(self, 'history_rows', []))} scans")

    def _selected_scan(self, table):
        selected = table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Select a scan", "Choose a scan row first.")
            return None
        return table.item(selected[0].row(), 0).data(Qt.ItemDataRole.UserRole)

    def _open_selected_history(self):
        scan_id = self._selected_scan(self.history_table)
        if scan_id is not None:
            self._show_scan_details(scan_id)

    def _open_history_row(self, row, _column):
        scan_id = self.history_table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        self._show_scan_details(scan_id)

    def _open_recent_scan(self, row, _column):
        scan_id = self.recent_table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        self._show_scan_details(scan_id)

    def _show_scan_details(self, scan_id):
        details = self.store.scan_details(self.user["user_id"], scan_id)
        if not details:
            QMessageBox.warning(self, "Scan unavailable", "This scan could not be found.")
            return
        scan, results = details
        self.current_scan_id = scan_id
        self.results_heading.setText(scan["target_ip"])
        self.results_meta.setText(f"Scan #{scan_id}  ·  {scan['scan_date']}")
        unknown = scan["total_ports"] - scan["open_ports"] - scan["closed_ports"]
        for key, value in (
            ("total", scan["total_ports"]),
            ("open", scan["open_ports"]),
            ("closed", scan["closed_ports"]),
            ("unknown", unknown),
        ):
            self.result_metric_cards[key].set_value(value)
        status_colors = {
            "Open": ("#63e6b0", True),
            "Closed": ("#789087", False),
            "Unknown": ("#e9c46a", True),
        }
        self.results_table.setRowCount(len(results))
        for row_index, result in enumerate(results):
            status = result["status"]
            for col_index, value in enumerate((
                result["port_number"], result["protocol"],
                result["service_name"], status,
            )):
                color, bold = status_colors.get(status, (None, False)) if col_index == 3 else (None, False)
                self.results_table.setItem(
                    row_index, col_index,
                    _styled_item(value, color=color, bold=bold),
                )
        self._navigate("results")

    def _refresh_network(self):
        hostname = socket.gethostname()
        try:
            local_ip = socket.gethostbyname(hostname)
        except socket.gaierror:
            local_ip = "Unavailable"

        family_labels = {
            socket.AddressFamily.AF_INET: "IPv4",
            socket.AddressFamily.AF_INET6: "IPv6",
        }
        addresses = []
        try:
            for interface, entries in psutil.net_if_addrs().items():
                for entry in entries:
                    if entry.family in family_labels:
                        addresses.append((interface, family_labels[entry.family], entry.address))
        except psutil.Error as error:
            QMessageBox.warning(self, "Network information unavailable", str(error))
            return

        self.network_metric_cards["hostname"].set_value(hostname)
        self.network_metric_cards["local_ip"].set_value(local_ip)
        self.network_metric_cards["addresses"].set_value(len(addresses))
        self.interface_table.clearSpans()
        self.interface_table.clearContents()
        self.interface_table.setRowCount(max(len(addresses), 1))
        if not addresses:
            self.interface_table.setItem(0, 0, QTableWidgetItem("No network addresses detected."))
            self.interface_table.setSpan(0, 0, 1, self.interface_table.columnCount())
        for row_index, (interface, family, address) in enumerate(addresses):
            for col_index, value in enumerate((interface, family, address)):
                self.interface_table.setItem(row_index, col_index, QTableWidgetItem(value))

    def _export_selected_history(self):
        scan_id = self._selected_scan(self.history_table)
        if scan_id is not None:
            self._export_scan(scan_id)

    def _export_current_scan(self):
        if self.current_scan_id is not None:
            self._export_scan(self.current_scan_id)

    def _export_scan(self, scan_id):
        details = self.store.scan_details(self.user["user_id"], scan_id)
        if not details:
            QMessageBox.warning(self, "Report unavailable", "This scan could not be found.")
            return
        scan, results = details
        default_name = f"NetSentinel_scan_{scan_id}.pdf"
        path, _selected_filter = QFileDialog.getSaveFileName(
            self, "Save scan report", str(Path.home() / default_name), "PDF files (*.pdf)",
        )
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        try:
            write_scan_report(path, scan, results, self.user["username"])
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "Could not create report", str(error))
            return
        QMessageBox.information(self, "Report saved", f"Scan report saved to:\n{path}")

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            QMessageBox.information(
                self, "Scan in progress",
                "Wait for the current scan to finish before closing NetSentinel.",
            )
            event.ignore()
            return
        event.accept()
