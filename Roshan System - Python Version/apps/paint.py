from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QPushButton,
    QWidget,
    QGridLayout,
    QSlider,
)
from PySide6.QtGui import (
    QPainter,
    QPen,
    QPixmap,
    QColor,
    QResizeEvent,
    QMouseEvent,
    QBrush,
    QPainterPath,
)
from PySide6.QtCore import Qt, QPoint


import core


class PaintCanvas(QWidget):
    def __init__(self, master: QWidget):
        super().__init__(master)
        self.setGeometry(0, 120, master.width(), master.height() - 120)
        self.brush_color = QColor("#000000")
        self.brush_size = 4
        self.last_point = QPoint()

        self.pixmap = QPixmap(self.width(), self.height())
        self.pixmap.fill(Qt.GlobalColor.white)

    def set_color(self, hex_color: str):
        self.brush_color = QColor(hex_color)

    def set_brush_size(self, size: int):
        self.brush_size = size

    def clear(self):
        self.pixmap.fill(Qt.GlobalColor.white)
        self.update()

    def resizeEvent(self, event: QResizeEvent):
        new_pixmap = QPixmap(self.width(), self.height())
        new_pixmap.fill(Qt.GlobalColor.white)

        painter = QPainter(new_pixmap)
        painter.drawPixmap(0, 0, new_pixmap)
        painter.end()
        self.pixmap = new_pixmap
        super().resizeEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.last_point = event.position().toPoint()

            painter = QPainter(self.pixmap)
            clipPath: QPainterPath = QPainterPath()
            clipPath.addRoundedRect(self.rect(), 10, 10)
            painter.setClipPath(clipPath)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            pen = QPen(
                self.brush_color,
                self.brush_size,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )

            painter.setPen(pen)
            painter.setBrush(QBrush(QColor(self.brush_color)))
            painter.drawEllipse(self.last_point, self.brush_size, self.brush_size)
            painter.end()
            self.update()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self.last_point = event.position().toPoint()

            painter = QPainter(self.pixmap)
            clipPath: QPainterPath = QPainterPath()
            clipPath.addRoundedRect(self.rect(), 10, 10)
            painter.setClipPath(clipPath)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            pen = QPen(
                self.brush_color,
                self.brush_size,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )

            painter.setPen(pen)
            painter.setBrush(QBrush(QColor(self.brush_color)))
            painter.drawEllipse(self.last_point, self.brush_size, self.brush_size)
            painter.end()
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.pixmap)
        painter.end()


class Paint(core.Window):
    def __init__(self, master: QWidget):
        super().__init__(master, "Pain(t)", size=(960, 480), icon="textures/paint.png")
        self.canvas = PaintCanvas(self)
        self.color_palette = QWidget(self)
        self.color_palette.setGeometry(0, 20, 200, 100)
        self.color_palette_layout = QGridLayout(self.color_palette)

        self.colors = [
            "red",
            "orange",
            "yellow",
            "green",
            "blue",
            "pink",
            "brown",
            "black",
        ]

        row: int = 0
        col: int = 0

        for color in self.colors:
            if col == 4:
                row += 1
                col = 0
            clr_btn = QPushButton(self.color_palette)
            clr_btn.setFixedSize(50, 50)
            clr_btn.setStyleSheet(f"background-color: {color}")
            clr_btn.clicked.connect(lambda checked, c=color: self.canvas.set_color(c))
            self.color_palette_layout.addWidget(clr_btn, row, col)
            col += 1


if __name__ == "__main__":
    app = QApplication(["--style=fusion"])
    win = QMainWindow()
    win.setWindowTitle("Paint -- Testing Enviroment NOT FOR END USER --")
    win.resize(960, 480)
    Paint(win).move(0, 0)
    win.show()
    app.exec()
