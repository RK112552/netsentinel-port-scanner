from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QButtonGroup, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from .database import EMAIL_PATTERN


class AuthDialog(QDialog):
    """Modal operator sign-in and account registration dialog."""

    def __init__(self, store, parent=None):
        super().__init__(parent)
        self.store = store
        self.user = None
        self.setWindowTitle("NetSentinel · Operator access")
        self.setMinimumSize(460, 660)
        self.resize(476, 690)
        self.setModal(True)

        root = QVBoxLayout(self)
        root.setContentsMargins(32, 26, 32, 26)
        root.setSpacing(14)

        brand = QHBoxLayout()
        brand.setSpacing(10)
        mark = QLabel("N")
        mark.setObjectName("brandMark")
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setFixedSize(40, 40)
        name = QLabel("NetSentinel")
        name.setObjectName("brandName")
        brand.addWidget(mark)
        brand.addWidget(name)
        brand.addStretch(1)
        badge = QLabel("LOCAL WORKSPACE")
        badge.setObjectName("statusBadgeReady")
        brand.addWidget(badge)
        root.addLayout(brand)

        header = QVBoxLayout()
        header.setSpacing(4)
        eyebrow = QLabel("NETWORK VISIBILITY · WITHIN SCOPE")
        eyebrow.setObjectName("eyebrow")
        title = QLabel("Your local security workspace")
        title.setObjectName("authTitle")
        title.setWordWrap(True)
        subtitle = QLabel("Sign in to review authorized scans or create an operator account.")
        subtitle.setObjectName("mutedText")
        subtitle.setWordWrap(True)
        header.addWidget(eyebrow)
        header.addWidget(title)
        header.addWidget(subtitle)
        root.addLayout(header)

        card = QFrame()
        card.setObjectName("authCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 20)
        card_layout.setSpacing(14)

        tab_bar = QFrame()
        tab_bar.setObjectName("authTabBar")
        tab_row = QHBoxLayout(tab_bar)
        tab_row.setContentsMargins(4, 4, 4, 4)
        tab_row.setSpacing(4)

        self.tab_group = QButtonGroup(self)
        self.tab_group.setExclusive(True)
        self.sign_in_tab_button = self._tab_button("Sign in", True)
        self.register_tab_button = self._tab_button("Create account", False)
        self.tab_group.addButton(self.sign_in_tab_button, 0)
        self.tab_group.addButton(self.register_tab_button, 1)
        tab_row.addWidget(self.sign_in_tab_button, 1)
        tab_row.addWidget(self.register_tab_button, 1)
        card_layout.addWidget(tab_bar)

        self.error_banner = QLabel()
        self.error_banner.setObjectName("authError")
        self.error_banner.setWordWrap(True)
        self.error_banner.hide()
        card_layout.addWidget(self.error_banner)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_login_page())
        self.pages.addWidget(self._build_register_page())
        card_layout.addWidget(self.pages, 1)

        root.addWidget(card, 1)

        safety = QLabel("Only scan systems you own or have explicit permission to assess.")
        safety.setObjectName("authSafety")
        safety.setWordWrap(True)
        root.addWidget(safety)

        self.tab_group.idClicked.connect(self.set_mode)
        self.set_mode(0)

    def _tab_button(self, text, checked):
        button = QPushButton(text)
        button.setObjectName("authTabButton")
        button.setCheckable(True)
        button.setChecked(checked)
        button.setAutoDefault(False)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def _labeled_input(self, parent_layout, label_text, placeholder, *, password=False):
        label = QLabel(label_text)
        label.setObjectName("formLabel")
        parent_layout.addWidget(label)

        field = QLineEdit()
        field.setObjectName("authInput")
        field.setPlaceholderText(placeholder)
        field.setMinimumHeight(40)
        field.textChanged.connect(self._clear_error)

        if not password:
            field.setClearButtonEnabled(True)
            parent_layout.addWidget(field)
            return field

        field.setEchoMode(QLineEdit.EchoMode.Password)
        toggle = QPushButton("Show")
        toggle.setObjectName("authToggleButton")
        toggle.setCheckable(True)
        toggle.setAutoDefault(False)
        toggle.setFixedSize(58, 40)
        toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle.toggled.connect(
            lambda visible, target=field, btn=toggle: self._toggle_password(target, btn, visible)
        )

        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(field, 1)
        row.addWidget(toggle)
        parent_layout.addLayout(row)
        field.toggle_button = toggle
        return field

    @staticmethod
    def _toggle_password(field, button, visible):
        field.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)
        button.setText("Hide" if visible else "Show")

    def _build_login_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 2, 0, 0)
        layout.setSpacing(10)

        self.login_email = self._labeled_input(layout, "Email address", "you@example.com")
        self.login_password = self._labeled_input(
            layout, "Password", "Enter your password", password=True,
        )
        self.login_email.returnPressed.connect(self._advance_login_focus)
        self.login_password.returnPressed.connect(self._sign_in)

        layout.addSpacing(6)
        self.sign_in_button = QPushButton("Sign in")
        self.sign_in_button.setObjectName("primaryButton")
        self.sign_in_button.setMinimumHeight(42)
        self.sign_in_button.setAutoDefault(True)
        self.sign_in_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sign_in_button.clicked.connect(self._sign_in)
        layout.addWidget(self.sign_in_button)

        layout.addSpacing(2)
        layout.addLayout(self._build_divider("OR"))
        layout.addSpacing(2)

        self.demo_button = QPushButton("Open demo workspace")
        self.demo_button.setObjectName("secondaryButton")
        self.demo_button.setMinimumHeight(40)
        self.demo_button.setAutoDefault(False)
        self.demo_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.demo_button.clicked.connect(self._open_demo)
        layout.addWidget(self.demo_button)

        demo_hint = QLabel("Instant access as demo@example.com with local sample history.")
        demo_hint.setObjectName("authHint")
        demo_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        demo_hint.setWordWrap(True)
        layout.addWidget(demo_hint)

        layout.addStretch(1)
        return page

    def _build_register_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 2, 0, 0)
        layout.setSpacing(9)

        self.register_username = self._labeled_input(layout, "Username", "Your display name")
        self.register_email = self._labeled_input(layout, "Email address", "you@example.com")
        self.register_password = self._labeled_input(
            layout, "Password", "At least 8 characters", password=True,
        )
        self.password_hint = QLabel("Use at least 8 characters.")
        self.password_hint.setObjectName("authHint")
        layout.addWidget(self.password_hint)
        self.register_password.textChanged.connect(self._update_password_hint)

        self.register_confirm_password = self._labeled_input(
            layout, "Confirm password", "Re-enter your password", password=True,
        )

        self.register_username.returnPressed.connect(self.register_email.setFocus)
        self.register_email.returnPressed.connect(self.register_password.setFocus)
        self.register_password.returnPressed.connect(self.register_confirm_password.setFocus)
        self.register_confirm_password.returnPressed.connect(self._register)

        layout.addSpacing(6)
        self.create_button = QPushButton("Create account")
        self.create_button.setObjectName("primaryButton")
        self.create_button.setMinimumHeight(42)
        self.create_button.setAutoDefault(True)
        self.create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.create_button.clicked.connect(self._register)
        layout.addWidget(self.create_button)
        layout.addStretch(1)
        return page

    @staticmethod
    def _build_divider(label_text):
        row = QHBoxLayout()
        row.setSpacing(10)
        left = QFrame()
        left.setObjectName("authDividerLine")
        right = QFrame()
        right.setObjectName("authDividerLine")
        label = QLabel(label_text)
        label.setObjectName("authDivider")
        row.addWidget(left, 1)
        row.addWidget(label)
        row.addWidget(right, 1)
        return row

    def set_mode(self, index):
        """Switch between Sign in (0) and Create account (1) and manage focus."""
        self._clear_error()
        self.pages.setCurrentIndex(index)
        if index == 0:
            self.sign_in_tab_button.setChecked(True)
            self.sign_in_button.setDefault(True)
            self.create_button.setDefault(False)
            target = self.login_password if self.login_email.text().strip() else self.login_email
        else:
            self.register_tab_button.setChecked(True)
            self.create_button.setDefault(True)
            self.sign_in_button.setDefault(False)
            target = self.register_username
        target.setFocus()

    def _show_error(self, message, focus_widget=None):
        self.error_banner.setText(message)
        self.error_banner.show()
        if focus_widget is not None:
            focus_widget.setFocus()

    def _clear_error(self):
        if self.error_banner.isVisible():
            self.error_banner.clear()
            self.error_banner.hide()

    def _update_password_hint(self, text):
        if not text:
            self.password_hint.setText("Use at least 8 characters.")
            self.password_hint.setStyleSheet("")
        elif len(text) >= 8 and text.strip():
            self.password_hint.setText(f"✓  {len(text)} characters · meets minimum length")
            self.password_hint.setStyleSheet("color:#63e6b0; font-size:10px;")
        else:
            remaining = 8 - len(text)
            self.password_hint.setText(f"{len(text)}/8 characters · add {remaining} more")
            self.password_hint.setStyleSheet("color:#e9c46a; font-size:10px;")

    def _advance_login_focus(self):
        if self.login_password.text():
            self._sign_in()
        else:
            self.login_password.setFocus()

    def _sign_in(self):
        email = self.login_email.text().strip().lower()
        password = self.login_password.text()
        if not email:
            self._show_error("Enter your email address.", self.login_email)
            return
        if not EMAIL_PATTERN.match(email):
            self._show_error("Enter a valid email address.", self.login_email)
            return
        if not password:
            self._show_error("Enter your password.", self.login_password)
            return

        user = self.store.authenticate(email, password)
        if not user:
            self._show_error(
                "Incorrect email or password. Try again or use the demo workspace.",
                self.login_password,
            )
            self.login_password.selectAll()
            return
        self.user = user
        self.accept()

    def _open_demo(self):
        user = self.store.demo_user()
        if not user:
            self._show_error("The demo account could not be loaded.")
            return
        self.user = user
        self.accept()

    def _register(self):
        username = self.register_username.text().strip()
        email = self.register_email.text().strip().lower()
        password = self.register_password.text()
        confirm = self.register_confirm_password.text()

        if not username:
            self._show_error("Enter a username.", self.register_username)
            return
        if not email:
            self._show_error("Enter an email address.", self.register_email)
            return
        if not EMAIL_PATTERN.match(email):
            self._show_error("Enter a valid email address.", self.register_email)
            return
        if len(password) < 8 or not password.strip():
            self._show_error("Password must be at least 8 characters.", self.register_password)
            return
        if password != confirm:
            self._show_error(
                "Passwords do not match. Check both fields and try again.",
                self.register_confirm_password,
            )
            self.register_confirm_password.selectAll()
            return

        try:
            self.user = self.store.register(username, email, password)
        except ValueError as error:
            message = str(error)
            lowered = message.lower()
            if "email" in lowered:
                target = self.register_email
            elif "password" in lowered:
                target = self.register_password
            else:
                target = self.register_username
            self._show_error(message, target)
            return
        self.accept()
