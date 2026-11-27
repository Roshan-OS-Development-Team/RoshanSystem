# yes before you ask i do use python 3.15.2 so the lazy import syntax is normal

# ==== NORMAL IMPORTS ====

import os
import json

# ==== NORMAL IMPORTS ====

# ==== LAZY IMPORTS ====

lazy import sys
lazy import importlib
lazy from typing import TypedDict, Literal

try:
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QPixmap, QResizeEvent, QCloseEvent, QImage
    from PySide6.QtWidgets import (
        QApplication,
        QMainWindow,
        QPushButton,
        QWidget,
        QTabWidget,
        QHBoxLayout,
        QGridLayout,
        QVBoxLayout,
        QScrollArea,
        QLabel,
        QComboBox,
    )
except ModuleNotFoundError:
    os.system("pip install PySide6")
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QPixmap, QResizeEvent, QCloseEvent, QImage
    from PySide6.QtWidgets import (
        QApplication,
        QMainWindow,
        QPushButton,
        QWidget,
        QTabWidget,
        QHBoxLayout,
        QGridLayout,
        QVBoxLayout,
        QScrollArea,
        QLabel,
        QComboBox,
    )


lazy import core
lazy from login_page import LoginPage
lazy import messagebox

# ==== END OF LAZY IMPORTS ====

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ==== TYPE DEFINING ====


class SettingsJson(TypedDict):
    fullscreen: bool
    background: str
    messagebox_shutdown: bool
    taskbar_alignment: Literal["left", "center"]


class AppEntry(TypedDict):
    module: str
    class_or_func: str
    startmenu_btn: bool
    taskbar_btn: bool
    icon: str


# ==== END OF TYPE DEFINING ====

# ==== SETTINGS LOADING ====

if os.path.exists("settings.json") and os.path.getsize("settings.json") > 0:
    with open("settings.json") as f:
        settings: SettingsJson = json.load(f)
else:
    settings: SettingsJson = {
        "background": "textures/background7.png",
        "fullscreen": True,
        "messagebox_shutdown": True,
        "taskbar_alignment": "center",
    }

# ==== END OF SETTINGS LOADING ====

if not os.path.exists("packages"):
    os.mkdir("packages")
if not os.path.exists("user_dir"):
    os.mkdir("user_dir")

style: dict[str, str] = core.get_qss_styles("styling/main") | core.get_qss_styles(
    "styling/settings"
)

type dick = dict


class App(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.startmenu_visible: bool = False
        self.setWindowTitle("Roshan System")
        self.setWindowIcon(QPixmap("textures/Start.png"))

        self.apps_ref: dict[str, type[core.Window]] = {"Settings": Settings}
        self.cached_apps: dict[str, core.Window] = {}

        self.background = QImage(settings["background"])

        self.backgroundLabel = QLabel(self)
        self.backgroundLabel.setGeometry(0, 0, self.width(), self.height())

        self.taskbar = QWidget(self)
        self.taskbar.setStyleSheet(style["taskbar"])
        self.taskbarLayout = QHBoxLayout(self.taskbar)

        self.start_menu = QWidget(self)
        self.start_menu.setStyleSheet(style["startmenu"])
        self.apps_viewport = QScrollArea(self.start_menu)
        self.apps_viewport.setGeometry(50, 0, 250, 400)
        self.apps_viewport.setStyleSheet(style["scrollbar"])
        self.apps_frame = QWidget()
        self.apps_frame_layout = QVBoxLayout(self.apps_frame)
        self.apps_viewport.setWidget(self.apps_frame)
        self.apps_viewport.setWidgetResizable(True)
        self.shutdown_button = QPushButton(self.start_menu)
        self.shutdown_button.setGeometry(0, 350, 50, 50)
        self.shutdown_button.clicked.connect(
            self.shutdown if settings["messagebox_shutdown"] else self._shutdown
        )
        self.shutdown_button.setStyleSheet(style["button"])
        self.shutdown_button_ico = QPixmap("textures/close.png").scaled(
            50,
            50,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.shutdown_button.setIcon(self.shutdown_button_ico)
        self.shutdown_button.setIconSize(self.shutdown_button_ico.size())
        self.start_menu.hide()

        if settings["taskbar_alignment"].lower() == "center":
            self.taskbarLayout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        elif settings["taskbar_alignment"].lower() == "left":
            self.taskbarLayout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.load_apps()
        self.loginpage = LoginPage(self)
        self.loginpage_alive = True
        self.loginpage.destroyed.connect(
            lambda: setattr(self, "loginpage_alive", False)
        )

    def load_apps(self):
        with open("apps.json") as f:
            apps: dict[str, AppEntry] = json.load(f)

        for widget in self.taskbar.findChildren(QPushButton):
            widget.deleteLater()

        for widget in self.apps_frame.findChildren(QPushButton):
            widget.deleteLater()

        self.startmenu_btn = QPushButton(self.taskbar)
        self.startmenu_ico = QPixmap("textures/Start.png").scaled(
            70,
            70,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.startmenu_btn.setIcon(self.startmenu_ico)
        self.startmenu_btn.setIconSize(self.startmenu_ico.size())
        self.startmenu_btn.setFixedSize(70, 70)
        self.startmenu_btn.clicked.connect(self.toggle_start_menu)

        self.taskbarLayout.addWidget(self.startmenu_btn)

        for key, value in apps.items():
            app_module = importlib.import_module(value["module"])
            app_ref = getattr(app_module, value["class_or_func"])
            self.apps_ref[key.replace(" ", "")] = app_ref
            app_ico = QPixmap(value["icon"]).scaled(
                70,
                70,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

            if value["taskbar_btn"]:
                taskbar_btn = QPushButton(self.taskbar)
                taskbar_btn.setFixedSize(70, 70)
                taskbar_btn.setIcon(app_ico)
                taskbar_btn.setStyleSheet(style["button"])
                taskbar_btn.setIconSize(app_ico.size())
                taskbar_btn.clicked.connect(
                    lambda checked, app=key.replace(" ", ""): self.open_app(app)
                )
                self.taskbarLayout.addWidget(taskbar_btn)
            if value["startmenu_btn"]:
                startmenu_btn = QPushButton(self.apps_frame)
                startmenu_btn.setFixedSize(200, 80)
                startmenu_btn.setIcon(app_ico)
                startmenu_btn.setStyleSheet(style["button"])
                startmenu_btn.setIconSize(app_ico.size())
                startmenu_btn.clicked.connect(
                    lambda checked, app=key.replace(" ", ""): self.open_app(app)
                )
                startmenu_btn.setText(key)
                self.apps_frame_layout.addWidget(startmenu_btn)

        self.settings_ico = QPixmap("textures/settings.png").scaled(
            70,
            70,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.settings_taskbar_btn = QPushButton(self.taskbar)
        self.settings_taskbar_btn.setFixedSize(70, 70)
        self.settings_taskbar_btn.setIcon(self.settings_ico)
        self.settings_taskbar_btn.setStyleSheet(style["button"])
        self.settings_taskbar_btn.setIconSize(self.settings_ico.size())
        self.settings_taskbar_btn.clicked.connect(
            lambda checked, app="Settings": self.open_app(app)
        )
        self.taskbarLayout.addWidget(self.settings_taskbar_btn)

        self.settings_start_btn = QPushButton(self.apps_frame)
        self.settings_start_btn.setFixedSize(200, 80)
        self.settings_start_btn.setIcon(self.settings_ico)
        self.settings_start_btn.setStyleSheet(style["button"])
        self.settings_start_btn.setIconSize(self.settings_ico.size())
        self.settings_start_btn.clicked.connect(
            lambda checked, app="Settings": self.open_app(app)
        )
        self.settings_start_btn.setText("Settings")
        self.apps_frame_layout.addWidget(self.settings_start_btn)

    def change_background(self, filepath: str) -> None:
        self.background.load(filepath)
        self.backgroundLabel.setPixmap(
            QPixmap.fromImage(self.background).scaled(
                self.width(),
                self.height(),
                Qt.AspectRatioMode.IgnoreAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        for val in self.cached_apps.values():
            val._blurDirty = True
            val.update()
        settings["background"] = filepath

    def open_app(self, app: str) -> None:
        if app in self.cached_apps:
            _app = self.cached_apps[app]
            _app.move(_app.position["x"], _app.position["y"])
            _app.show()
        else:
            _app = self.apps_ref[app](self)
            self.cached_apps[app] = _app
            _app.move(0, 0)
            _app.show()

    def toggle_start_menu(self) -> None:
        if not self.startmenu_visible:
            self.start_menu.show()
            self.start_menu.setFixedSize(300, 400)
            if settings["taskbar_alignment"] == "center":
                self.start_menu.move(self.width() // 2 - 150, self.height() - 500)
            elif settings["taskbar_alignment"] == "left":
                self.start_menu.move(10, self.height() - 500)
        else:
            self.start_menu.hide()

        self.startmenu_visible = not self.startmenu_visible

    def _shutdown(self) -> None:
        with open("settings.json", "w") as f:
            json.dump(settings, f, indent=4)

        self.deleteLater()

    def shutdown(self) -> None:
        def handle_shutdown(shutdown_accepted: bool) -> None:
            if shutdown_accepted:
                self._shutdown()

        msg = messagebox.InfoMessageBoxYesNo(
            self,
            "Do you want to shutdown?",
            "Do you want to shutdown?",
            handle_shutdown,
        )
        msg.move(0, 0)
        msg.show()

    def closeEvent(self, event: QCloseEvent) -> None:
        with open("settings.json", "w") as f:
            json.dump(settings, f, indent=4)
        if settings["messagebox_shutdown"]:
            self.shutdown()
        else:
            self._shutdown()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)

        background = QPixmap.fromImage(self.background).scaled(
            self.width(),
            self.height(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        self.taskbar.setGeometry(0, self.height() - 80, self.width(), 80)
        self.backgroundLabel.setGeometry(0, 0, self.width(), self.height())
        self.backgroundLabel.setPixmap(background)

        if self.loginpage_alive:
            self.loginpage.setGeometry(0, 0, self.width(), self.height())


# ==== SETTINGS APP ====


class Settings(core.Window):
    def __init__(self, master: App) -> None:
        super().__init__(master, "Settings", (960, 480), "textures/settings.png")
        self.contents = QTabWidget(self)
        self.contents.setStyleSheet(style["contents"])
        self.contents.setGeometry(0, 35, 960, 445)

        self.personalization = QScrollArea()
        self.personalization.setStyleSheet(style["scrollbar"])
        self.personalization_tab = QWidget()
        self.personalization.setWidget(self.personalization_tab)
        self.personalization.setWidgetResizable(True)
        self.personalization_layout = QVBoxLayout(self.personalization_tab)
        self.personalization_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        self.backgrounds = QWidget(self.personalization_tab)
        self.backgrounds.setStyleSheet("background-color: rgba(0, 0, 0, 204)")
        self.backgrounds_layout = QGridLayout(self.backgrounds)
        self.personalization_layout.addWidget(self.backgrounds)

        row: int = 0
        col: int = 0

        with os.scandir("textures") as files:
            for file in files:
                if not "background" in file.name:
                    continue

                col += 1
                if col >= 5:
                    col = 0
                    row += 1

                bg_button = QPushButton(self.backgrounds)
                bg_button.setFixedSize(75, 75)
                img = QPixmap(file.path).scaled(
                    75,
                    75,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                bg_button.setIcon(img)
                bg_button.setIconSize(img.size())
                bg_button.setStyleSheet(style["bg_button"])
                bg_button.clicked.connect(
                    lambda checked, path=file.path: master.change_background(path)
                )
                self.backgrounds_layout.addWidget(bg_button, row, col)

        self.contents.addTab(self.personalization, "Personalization")

        self.preferences = QScrollArea()
        self.preferences.setWidgetResizable(True)
        self.preferences_widget = QWidget()
        self.preferences_layout = QVBoxLayout(self.preferences_widget)
        self.preferences.setWidget(self.preferences_widget)

        def change_fullscreen(is_fullscreen: bool) -> None:
            if is_fullscreen:
                master.showFullScreen()
            else:
                master.resize(1200, 800)
                master.showNormal()

            settings["fullscreen"] = is_fullscreen

        self.fullscreen_switch = core.HorizontalSwitch(
            self.preferences, "Fullscreen Off", "Fullscreen On", change_fullscreen
        )
        self.preferences_layout.addWidget(self.fullscreen_switch)
        if settings["fullscreen"]:
            self.fullscreen_switch.handleSwitch()

        def handle_taskbar(alignment: Literal["center", "left"]) -> None:
            if alignment == "Center":
                master.taskbarLayout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            else:
                master.taskbarLayout.setAlignment(Qt.AlignmentFlag.AlignLeft)

            settings["taskbar_alignment"] = alignment

        self.taskbar_layout_combobox = QComboBox(self.preferences_widget)
        self.taskbar_layout_combobox.addItems(["center", "left"])
        if settings["taskbar_alignment"] == "center":
            self.taskbar_layout_combobox.setCurrentIndex(0)
        else:
            self.taskbar_layout_combobox.setCurrentIndex(1)

        self.taskbar_layout_combobox.currentIndexChanged.connect(
            lambda checked: handle_taskbar(self.taskbar_layout_combobox.currentText()) # type: ignore
        )
        self.taskbar_layout_combobox.setStyleSheet(style["combox"])
        self.preferences_layout.addWidget(self.taskbar_layout_combobox)

        self.contents.addTab(self.preferences, "Preferences")  # ik ik its crazy


# ==== END OF SETTINGS APP ====


def main():
    app: QApplication = QApplication(sys.argv)
    win: App = App()
    if settings["fullscreen"]:
        win.showFullScreen()
    else:
        win.resize(1200, 800)
        win.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
