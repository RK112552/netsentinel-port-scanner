import sys

from PySide6.QtWidgets import QApplication

from desktop.auth_dialog import AuthDialog
from desktop.database import ScanStore
from desktop.main_window import APP_STYLES, MainWindow


def main():
    application = QApplication(sys.argv)
    application.setApplicationName("NetSentinel")
    application.setOrganizationName("NetSentinel")
    application.setStyle("Fusion")
    application.setStyleSheet(APP_STYLES)

    store = ScanStore()
    windows = []

    def show_main_window(user):
        window = MainWindow(store, user)
        windows.append(window)
        window.logout_requested.connect(lambda current=window: sign_out(current))
        window.showMaximized()

    def sign_out(window):
        if not window.close():
            return
        if window in windows:
            windows.remove(window)
        window.deleteLater()
        dialog = AuthDialog(store)
        if dialog.exec() == AuthDialog.DialogCode.Accepted:
            show_main_window(dialog.user)
        else:
            application.quit()

    dialog = AuthDialog(store)
    if dialog.exec() != AuthDialog.DialogCode.Accepted:
        return 0

    show_main_window(dialog.user)
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
