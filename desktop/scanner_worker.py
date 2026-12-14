from PySide6.QtCore import QThread, Signal

from scanner.scanner import scan_ports


class ScanWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, target, ports):
        super().__init__()
        self.target = target
        self.ports = ports

    def run(self):
        try:
            self.completed.emit(scan_ports(self.target, self.ports))
        except (OSError, ValueError) as error:
            self.failed.emit(str(error))
