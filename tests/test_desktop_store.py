import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLineEdit

from desktop.auth_dialog import AuthDialog
from desktop.database import ScanStore, default_database_path
from desktop.main_window import MainWindow


class DesktopStoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.store = ScanStore(Path(self.temp_directory.name) / "desktop-test.db")
        self.user = self.store.demo_user()

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_demo_login_and_account_registration(self):
        authenticated = self.store.authenticate("demo@example.com", "demopassword")
        self.assertEqual(authenticated["user_id"], self.user["user_id"])
        self.assertIsNone(self.store.authenticate("demo@example.com", "incorrect"))

        registered = self.store.register("operator", "operator@example.com", "long-password")
        self.assertEqual(registered["username"], "operator")

    def test_saved_scan_updates_desktop_dashboard_aggregates(self):
        results = [
            {"port_number": 443, "protocol": "TCP", "service_name": "HTTPS", "status": "Open"},
            {"port_number": 80, "protocol": "TCP", "service_name": "HTTP", "status": "Closed"},
            {"port_number": 8080, "protocol": "TCP", "service_name": "HTTP Alternate", "status": "Unknown"},
        ]
        scan_id = self.store.save_scan(self.user["user_id"], "127.0.0.1", results)
        dashboard = self.store.dashboard_data(self.user["user_id"])
        details = self.store.scan_details(self.user["user_id"], scan_id)

        self.assertEqual(dashboard["totals"]["scans"], 1)
        self.assertEqual(dashboard["statuses"], {"Open": 1, "Closed": 1, "Unknown": 1})
        self.assertEqual(details[0]["total_ports"], 3)
        self.assertEqual(len(details[1]), 3)

    def test_packaged_app_uses_project_database_when_next_to_executable(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            executable = project / "dist" / "NetSentinel.exe"
            executable.parent.mkdir()
            (project / "database").mkdir()

            with patch.object(sys, "frozen", True, create=True), patch.object(
                sys, "executable", str(executable)
            ):
                self.assertEqual(
                    default_database_path(),
                    project / "database" / "netsentinel.db",
                )

    def test_native_application_window_builds_without_a_browser(self):
        window = MainWindow(self.store, self.user)
        self.application.processEvents()
        self.assertEqual(window.windowTitle(), "NetSentinel")
        self.assertEqual(window.stack.count(), 5)

        # Inline scanner validation rejects unauthorized public targets cleanly
        window.show()
        window._navigate("scanner")
        window.target_input.setText("8.8.8.8")
        window.scan_button.click()
        self.assertTrue(window.scan_error.isVisible())

        # Network info maps socket families to readable labels
        window._navigate("network")
        if window.interface_table.rowCount() > 0 and window.interface_table.item(0, 1):
            self.assertIn(window.interface_table.item(0, 1).text(), ("IPv4", "IPv6"))
        window.close()

    def test_auth_validation_rejects_invalid_emails_and_whitespace_passwords(self):
        self.assertIsNone(self.store.authenticate("", ""))
        self.assertIsNone(self.store.authenticate(None, "demopassword"))
        for bad_email in ("plain", "a@b", "bad email@example.com"):
            with self.assertRaises(ValueError):
                self.store.register("validuser", bad_email, "long-password")
        with self.assertRaises(ValueError):
            self.store.register("validuser", "valid@example.com", "        ")

        self.store.register("alice", "alice@example.com", "long-password")
        with self.assertRaisesRegex(ValueError, "email"):
            self.store.register("alice2", "alice@example.com", "long-password")
        with self.assertRaisesRegex(ValueError, "username"):
            self.store.register("alice", "alice2@example.com", "long-password")

    def test_auth_dialog_inline_errors_password_toggle_and_flows(self):
        dialog = AuthDialog(self.store)
        dialog.show()
        self.application.processEvents()

        # Empty sign-in shows inline error banner without closing dialog
        dialog.sign_in_button.click()
        self.assertTrue(dialog.error_banner.isVisible())
        self.assertIsNone(dialog.user)

        # Wrong password preserves email and shows error
        dialog.login_email.setText("demo@example.com")
        dialog.login_password.setText("wrong-password")
        dialog.sign_in_button.click()
        self.assertTrue(dialog.error_banner.isVisible())
        self.assertEqual(dialog.login_email.text(), "demo@example.com")

        # Typing clears inline error
        dialog.login_password.setText("demopassword")
        self.assertFalse(dialog.error_banner.isVisible())

        # Password show/hide toggle switches echo mode
        self.assertEqual(dialog.login_password.echoMode(), QLineEdit.EchoMode.Password)
        toggle = dialog.login_password.toggle_button
        toggle.click()
        self.assertEqual(dialog.login_password.echoMode(), QLineEdit.EchoMode.Normal)
        self.assertEqual(toggle.text(), "Hide")
        toggle.click()
        self.assertEqual(dialog.login_password.echoMode(), QLineEdit.EchoMode.Password)
        self.assertEqual(toggle.text(), "Show")

        # Successful sign-in sets user and accepts
        dialog.sign_in_button.click()
        self.assertEqual(dialog.result(), AuthDialog.DialogCode.Accepted)
        self.assertEqual(dialog.user["email"], "demo@example.com")
        dialog.close()

        # Registration checks password confirmation before creating account
        register_dialog = AuthDialog(self.store)
        register_dialog.show()
        register_dialog.set_mode(1)
        register_dialog.register_username.setText("newop")
        register_dialog.register_email.setText("newop@example.com")
        register_dialog.register_password.setText("secure-pass-1")
        register_dialog.register_confirm_password.setText("secure-pass-2")
        register_dialog.create_button.click()
        self.assertTrue(register_dialog.error_banner.isVisible())
        self.assertIn("match", register_dialog.error_banner.text().lower())
        self.assertIsNone(register_dialog.user)

        # Matching passwords create account and accept
        register_dialog.register_confirm_password.setText("secure-pass-1")
        register_dialog.create_button.click()
        self.assertEqual(register_dialog.result(), AuthDialog.DialogCode.Accepted)
        self.assertEqual(register_dialog.user["username"], "newop")
        register_dialog.close()


if __name__ == "__main__":
    unittest.main()
