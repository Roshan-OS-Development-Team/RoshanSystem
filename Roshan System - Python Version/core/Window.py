import customtkinter as ctk
import tkinter as tk

from PySide6.QtCore import QRectF, Qt, QUrl, QTimer
from PySide6.QtGui import (
    QColor,
    QImage,
    QMouseEvent,
    QPainter,
    QPainterPath,
    QPaintEvent,
    QPixmap,
    QWindow,
)
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsBlurEffect,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QLabel,
    QPushButton,
    QWidget,
)
from typing import TypedDict

from .styling import get_qss_styles

style: dict[str, str] = get_qss_styles("styling/window")

window_style = style["window"]

close_btn_style = style["window_close_btn"]

minimize_btn_style = style["window_minimize_btn"]

class Vec2(TypedDict):
    x: int
    y: int

class Window(QWidget):
    """
    The window class for Roshan OS. 
    Title is the window title. 
    Size is a tuple of 2 ints representing width and height. 
    Icon is the icon for the window
    """
    def __init__(
        self,
            master: QWidget | None = None,
            title: str = "ROSW",
            size: tuple[int, int] | None = None,
            icon: str = "textures/generic app.png",
    ) -> None:
        super().__init__(master)
        if type(size) == tuple:
            self.resize(size[0], size[1])


        self.background = QWidget(self)
        self.background.setGeometry(0, 0, self.width(), self.height())
        self.background.setStyleSheet(
            "QWidget {"
            "   border: 2px solid white;"
            "   border-radius: 10px;"
            "}"
        )

        self.background.lower()

        self.titlebar = QWidget(self)
        self.titlebar.setGeometry(0, 0, self.width(), 35)

        self.win_ico = QPixmap(icon).scaled(
            20,
            20,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.icolabel = QLabel(self)
        self.icolabel.setPixmap(self.win_ico)
        self.icolabel.move(10, 10)

        self.titlelabel = QLabel(self)
        self.titlelabel.setText(title)
        self.titlelabel.move(60, 10)

        self.minimize_btn = QPushButton(self)
        self.minimize_btn.setStyleSheet(minimize_btn_style)
        self.minimize_btn.setText("-")
        self.minimize_btn.clicked.connect(self.hide)
        self.minimize_btn.setGeometry(self.width() - 60, 10, 20, 20)

        def delApp():
            if not getattr(master, "cached_apps", None):
                return
            if master.cached_apps.get(self.__class__.__name__) is None:
                return
            del master.cached_apps[self.__class__.__name__]

        self.destroyed.connect(delApp)
        
        self.close_btn = QPushButton(self)
        self.close_btn.setStyleSheet(close_btn_style)
        self.close_btn.setText("X")
        self.close_btn.clicked.connect(self.deleteLater)
        self.close_btn.setGeometry(self.width() - 30, 10, 20, 20)

        self.position: Vec2 = {"x": 0, "y": 0} # wow position tracking

        self.setMouseTracking(True)

        self.startX: int = 0
        self.startY: int = 0

        self._blurDirty = True
        self._blurredBg = None

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.position().y() <= 35:
            self.startX = int(event.position().x())
            self.startY = int(event.position().y())
            self.raise_()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() & Qt.MouseButton.LeftButton:
            if event.position().y() <= 35:
                x = self.x() + int(event.position().x()) - self.startX
                y = self.y() + int(event.position().y()) - self.startY
                self.position["x"] = x
                self.position["y"] = y
                self.move(x, y)
                self._blurDirty = True
        super().mouseMoveEvent(event)

    def paintEvent(self, event: QPaintEvent):
        painter: QPainter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        clipPath: QPainterPath = QPainterPath()
        clipPath.addRoundedRect(self.rect(), 10, 10)
        painter.setClipPath(clipPath)

        if self.parentWidget():

            if self._blurDirty or self._blurredBg is None:

                self.hide()

                background: QPixmap = self.parentWidget().grab(self.geometry()) # type: ignore

                self.show()

                blur: QGraphicsBlurEffect = QGraphicsBlurEffect(self)
                blur.setBlurRadius(15)
                blur.setBlurHints(QGraphicsBlurEffect.BlurHint.PerformanceHint)

                scene: QGraphicsScene = QGraphicsScene()
                item: QGraphicsPixmapItem = QGraphicsPixmapItem()
                item.setPixmap(background)
                item.setGraphicsEffect(blur)
                scene.addItem(item)

                self._blurredBg: QImage | None = QImage(self.size(), QImage.Format.Format_ARGB32_Premultiplied)
                self._blurredBg.fill(Qt.GlobalColor.transparent)

                imagePainter: QPainter = QPainter(self._blurredBg)

                scene.render(imagePainter, QRectF(), QRectF(0, 0, self.width(), self.height()))

                imagePainter.end()

                self._blurDirty = False

            painter.drawImage(0, 0, self._blurredBg)

        painter.setBrush(QColor(0, 0, 0, 140))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRect(self.rect())

        super().paintEvent(event)

class WebEnginePage(QWebEnginePage):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
    def javaScriptConsoleMessage(self, level: QWebEnginePage.JavaScriptConsoleMessageLevel, message: str, lineNumber: int, sourceID: str, /) -> None:
        if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel:
            print(f"[ERROR] at Line: {lineNumber} at {sourceID}: {message}")
        elif level == QWebEnginePage.JavaScriptConsoleMessageLevel.WarningMessageLevel:
            print(f"[WARNING] at Line: {lineNumber} at {sourceID}: {message}")
        else:
            print(f"[LOG] at Line: {lineNumber} at {sourceID}: {message}")

class WebWindow(Window):
    """
    The web window class for Roshan OS. 
    Title is the window title. 
    html_str is the html code to render in the web window.
    Size is a tuple of 2 ints representing width and height. 
    Icon is the icon for the window.
    You could skip html code then do self.webview.load(URL)
    """
    def __init__(
        self,
        master: QWidget | None = None,
        title: str = "ROSW",
        html_str: str = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Roshan OS Website</title>
    <style>
        html, body {
            background-color: rgb(50, 50, 50);
        }
        h1 {
            color: white;
            font-family: "Jetbrains Mono";
        }
    </style>
</head>
<body>
    <h1>This is the default website for Roshan OS</h1>
</body>
</html>""",
        size: tuple[int, int] | None = None,
        icon: str = "textures/generic app.png",
    ):
        super().__init__(master, title, size, icon)

        self.webview = QWebEngineView(self)
        self.webview.settings().setAttribute(
            QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False
        )
        self.page = WebEnginePage(master)
        self.webview.setPage(self.page)
        self.webview.setHtml(html_str, QUrl("about:blank"))
        self.webview.setGeometry(0, 40, self.width(), self.height() - 40)

class WindowTk(Window):
    def __init__(
            self,
            tk_app: tk.Tk | ctk.CTk,
            master: QWidget | None = None,
            title: str = "ROSW Tk Window",
            size: tuple[int, int] | None = None,
            icon: str = "textures/generic app.png"
        ) -> None:
        super().__init__(master, title, size, icon)

        self.tk_app = tk_app
        self.tk_app.overrideredirect(True)
        self.tk_app.withdraw()
        self.tk_app.update()
        self.tk_app.deiconify()

        self.tk_container = QWidget.createWindowContainer(QWindow.fromWinId(tk_app.winfo_id()), self)
        self.tk_container.setGeometry(0, 30, self.width(), self.height() - 30)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tk_mainloop)
        self.timer.start(16)

    def tk_mainloop(self):
        try:
            self.tk_app.update()
        except tk.TclError:
            self.timer.stop()

if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    root = ctk.CTk()
    btn = ctk.CTkButton(root, text="WOW TKINTER IN QT 6.12")
    btn.pack()
    win = WindowTk(root)
    win.show()
    sys.exit(app.exec())
