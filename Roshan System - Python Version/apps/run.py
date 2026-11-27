import importlib
import json
from typing import TypedDict
import sys

from PySide6.QtWidgets import QApplication, QLineEdit, QMainWindow, QPushButton

import core

style = core.get_qss_styles("styling/run")


class AppEntry(TypedDict):
    module: str
    class_or_func: str

class Run(core.Window):
    def __init__(self, master):
        super().__init__(master, "Run", (600, 300), "textures/run.png")
        self.master = master

        with open("run_apps/run_apps.json", "r") as f:
            apps: dict[str, AppEntry] = json.load(f)

        self.apps_ref: dict[str, type[core.Window]] = {}
        self.cached_apps: dict[str, core.Window] = {}

        for key, value in apps.items(): 
            if sys.modules.get(value["module"]):
                app_module = sys.modules[value["module"]]
            else:
                app_module = importlib.import_module(
                    value["module"]
                )

            app_ref = getattr(app_module, value["class_or_func"])
            master.apps_ref[key.replace(" ", "")] = app_ref

        self.app_entry = QLineEdit(self)
        self.app_entry.setStyleSheet(style["app_entry"])
        self.app_entry.returnPressed.connect(
            lambda checked=False: self.openApp(self.app_entry.text())
        )
        self.app_entry.setGeometry(10, 50, self.width() - 20, 50)

        self.cancel_btn = QPushButton(self)
        self.cancel_btn.setText("Cancel")
        self.cancel_btn.setStyleSheet(style["button"])
        self.cancel_btn.clicked.connect(self.hide)
        self.cancel_btn.move(200, 150)

        self.ok_btn = QPushButton(self)
        self.ok_btn.setText("Ok")
        self.ok_btn.setStyleSheet(style["button"])
        self.ok_btn.clicked.connect(
            lambda checked=False: self.openApp(self.app_entry.text().lower())
        )
        self.ok_btn.move(300, 150)

    def openApp(self, app: str):
        if self.master.cached_apps.get(app.capitalize()) is not None:
            _app = self.master.cached_apps[app.capitalize()]
        else:
            if self.master.apps_ref.get(app.capitalize()) is not None:
                _app = self.master.apps_ref[app.capitalize()](self.master)
                self.master.cached_apps[app.capitalize()] = _app
            else:
                self.app_entry.setText("App not found")
                return

        _app.show()
        _app.move(_app.position["x"], _app.position["y"])

if __name__ == "__main__":
    app = QApplication(["--style=fusion"])
    win = QMainWindow()
    win.resize(600, 300)
    win.setWindowTitle("Run -- Testing Enviroment NOT FOR END USER --")
    Run(win).show()
    win.show()
    app.exec()
