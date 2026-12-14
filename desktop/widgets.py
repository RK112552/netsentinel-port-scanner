from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class MetricCard(QFrame):
    def __init__(self, label, value, note, accent=False, parent=None):
        super().__init__(parent)
        self.setObjectName("metricCardAccent" if accent else "metricCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 15)
        layout.setSpacing(7)

        self.label = QLabel(label.upper())
        self.label.setObjectName("metricLabel")
        self.value = QLabel(str(value))
        self.value.setObjectName("metricValueAccent" if accent else "metricValue")
        self.note = QLabel(note)
        self.note.setObjectName("metricNote")
        self.note.setWordWrap(True)

        layout.addWidget(self.label)
        layout.addWidget(self.value)
        layout.addWidget(self.note)

    def set_value(self, value):
        self.value.setText(str(value))


class Panel(QFrame):
    def __init__(self, title, subtitle="", parent=None):
        super().__init__(parent)
        self.setObjectName("panel")
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(20, 18, 20, 18)
        self.body.setSpacing(14)

        header = QHBoxLayout()
        header.setSpacing(12)
        titles = QVBoxLayout()
        titles.setSpacing(3)
        title_label = QLabel(title)
        title_label.setObjectName("panelTitle")
        titles.addWidget(title_label)
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setObjectName("panelSubtitle")
            titles.addWidget(subtitle_label)
        header.addLayout(titles)
        header.addStretch(1)
        self.header = header
        self.body.addLayout(header)


class ActivityChart(QWidget):
    def __init__(self, labels=None, values=None, parent=None):
        super().__init__(parent)
        self.labels = labels or []
        self.values = values or []
        self.setMinimumHeight(230)

    def set_data(self, labels, values):
        self.labels = labels
        self.values = values
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bounds = self.rect().adjusted(42, 16, -12, -32)
        if bounds.width() < 80 or bounds.height() < 60:
            return

        maximum = max(self.values, default=0)
        scale = max(maximum, 1)
        painter.setFont(QFont("Segoe UI", 9))
        if maximum == 0:
            tick_values = [0]
        elif maximum <= 3:
            tick_values = list(range(maximum + 1))
        else:
            tick_values = sorted({round(scale * step / 3) for step in range(4)})

        for tick_value in tick_values:
            ratio = tick_value / scale if scale else 0
            y = bounds.bottom() - ratio * bounds.height()
            painter.setPen(QPen(QColor("#21382f"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(bounds.left(), int(y), bounds.right(), int(y))
            painter.setPen(QColor("#71877e"))
            painter.drawText(0, int(y) - 8, 34, 16, Qt.AlignmentFlag.AlignRight, str(tick_value))

        if not self.labels or not self.values or maximum == 0:
            painter.setPen(QColor("#82978f"))
            painter.drawText(bounds, Qt.AlignmentFlag.AlignCenter, "No scan activity in the last 7 days")
            return

        points = []
        for index, value in enumerate(self.values):
            ratio = index / max(len(self.values) - 1, 1)
            x = bounds.left() + ratio * bounds.width()
            y = bounds.bottom() - (value / scale) * bounds.height()
            points.append((x, y))

        line = QPainterPath()
        line.moveTo(*points[0])
        for point in points[1:]:
            line.lineTo(*point)

        fill = QPainterPath(line)
        fill.lineTo(points[-1][0], bounds.bottom())
        fill.lineTo(points[0][0], bounds.bottom())
        fill.closeSubpath()
        gradient = QLinearGradient(0, bounds.top(), 0, bounds.bottom())
        gradient.setColorAt(0, QColor(99, 230, 176, 54))
        gradient.setColorAt(1, QColor(99, 230, 176, 0))
        painter.fillPath(fill, gradient)

        painter.setPen(QPen(QColor("#63e6b0"), 2))
        painter.drawPath(line)
        for index, (x, y) in enumerate(points):
            painter.setBrush(QColor("#63e6b0"))
            painter.setPen(QPen(QColor("#0d1916"), 2))
            painter.drawEllipse(int(x) - 4, int(y) - 4, 8, 8)
            painter.setPen(QColor("#82978f"))
            painter.drawText(
                int(x) - 24, bounds.bottom() + 10, 48, 18,
                Qt.AlignmentFlag.AlignHCenter, self.labels[index],
            )


class StatusDonut(QWidget):
    COLORS = {
        "Open": QColor("#63e6b0"),
        "Closed": QColor("#38564b"),
        "Unknown": QColor("#e9c46a"),
    }

    def __init__(self, statuses=None, parent=None):
        super().__init__(parent)
        self.statuses = statuses or {}
        self.setMinimumSize(190, 190)

    def set_data(self, statuses):
        self.statuses = statuses
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height()) - 28
        rect = self.rect().adjusted(
            (self.width() - side) // 2,
            (self.height() - side) // 2,
            -(self.width() - side) // 2,
            -(self.height() - side) // 2,
        )
        total = sum(self.statuses.values())
        pen = QPen(QColor("#20352f"), 20, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 0, 360 * 16)

        if total:
            start = 90 * 16
            for name in ("Open", "Closed", "Unknown"):
                value = self.statuses.get(name, 0)
                if not value:
                    continue
                span = round(value / total * 360 * 16)
                painter.setPen(QPen(self.COLORS[name], 20, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                painter.drawArc(rect, start, -span)
                start -= span

        painter.setPen(QColor("#edf6f2"))
        painter.setFont(QFont("Segoe UI", 19, QFont.Weight.DemiBold))
        painter.drawText(self.rect().adjusted(0, -7, 0, -7), Qt.AlignmentFlag.AlignCenter, str(total))
        painter.setPen(QColor("#82978f"))
        painter.setFont(QFont("Segoe UI", 8))
        painter.drawText(self.rect().adjusted(0, 25, 0, 25), Qt.AlignmentFlag.AlignCenter, "PORT CHECKS")


def legend_row(name, value, color):
    row = QHBoxLayout()
    dot = QLabel()
    dot.setFixedSize(8, 8)
    dot.setStyleSheet(f"background:{color}; border-radius:4px;")
    label = QLabel(name)
    label.setObjectName("legendLabel")
    count = QLabel(str(value))
    count.setObjectName("legendValue")
    row.addWidget(dot)
    row.addWidget(label)
    row.addStretch(1)
    row.addWidget(count)
    return row
