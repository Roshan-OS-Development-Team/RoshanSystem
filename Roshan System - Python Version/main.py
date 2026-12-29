from time import perf_counter

start_time = perf_counter()

from PIL import Image, ImageTk
from messagebox import MessageBoxYesNo
import customtkinter as ctk
import os
import subprocess
import json
import sys
from gui.window import WindowPackManager
from login_page import LoginPage
import importlib
from typing import TypedDict
from tkinter import Event

os.chdir(os.path.abspath(os.path.dirname(__file__)))


class Settings(TypedDict):
    background: str
    fullscreen: bool
    messagebox_shutdown: bool
    appearance_mode: str
    color_theme: str
    login_on_boot: bool


AppEntry = TypedDict(
    "AppEntry",
    {
        "name": str,
        "module": str,
        "class": str,
        "taskbar_button": bool,
        "startmenu_button": bool,
        "icon": str,
    },
)

class Apps(TypedDict):
    apps: list[AppEntry]

settings: Settings = {
    "background": "textures/background7.png",
    "fullscreen": True,
    "messagebox_shutdown": True,
    "appearance_mode": "dark",
    "color_theme": "blue",
    "login_on_boot": True
}
if os.path.exists("settings.json"):
    with open("settings.json", "r") as f:
        settings: Settings = json.load(f)

with open("apps.json", "r") as f:
    apps: Apps = json.load(f)

class InternalAppEntry(TypedDict):
    instance: WindowPackManager
    icon: str

ctk.set_appearance_mode(settings["appearance_mode"])
ctk.set_default_color_theme(settings["color_theme"])


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Roshan System")

        if settings["fullscreen"]:
            self.attributes("-fullscreen", True)
        self.geometry("1200x800")
        self.update_idletasks()

        if settings["messagebox_shutdown"]:
            self.protocol("WM_DELETE_WINDOW", self.shutdown)
        else:
            self.protocol("WM_DELETE_WINDOW", self._shutdown)

        self.backgroundimg = Image.open(settings["background"])
        self.backgroundctk = ctk.CTkImage(
            self.backgroundimg, size=(self.winfo_width(), self.winfo_height())
        )
        self.background = ctk.CTkLabel(self, text="", image=self.backgroundctk)
        self.background.pack(fill="both", side="top")
        self.bind("<Configure>", self.resize_background)
        if not os.path.exists("user_dir"):
            os.makedirs("user_dir")
        self.taskbar = ctk.CTkFrame(
            self,
            width=self.winfo_width(),
            corner_radius=50,
        )

        # Start Menu Stuff
        startbtnimg = Image.open("textures/startmenu.png")
        startbtnimgctk = ctk.CTkImage(startbtnimg, size=(70, 70))
        self.startbtn = ctk.CTkButton(
            self.taskbar,
            image=startbtnimgctk,
            text="",
            bg_color="transparent",
            fg_color="transparent",
            width=70,
            height=70,
            hover_color=("#b8b8b8", "#343435"),
            command=self.toggle_start_menu,
        )
        self.startbtn.pack(side="left")

        self.startmenu = ctk.CTkScrollableFrame(self, width=300, height=400)

        self.startmenuopened = False

        self.searchmenu = ctk.CTkScrollableFrame(self, width=300, height=400)

        self.apps: dict[str, InternalAppEntry] = {}

        self.app_search_bar = ctk.CTkEntry(
            self.taskbar, height=70, placeholder_text="Enter App Name", width=210
        )
        self.app_search_bar.pack(side="left")

        for app in apps["apps"]:
            app_module = importlib.import_module(app["module"])
            app_class = getattr(app_module, app["class"])
            app_instance = app_class(self)
            app_ico = Image.open(app["icon"])
            app_ico.thumbnail((60, 60))
            app_ico_ctk = ctk.CTkImage(app_ico, size=app_ico.size)
            if app.get("taskbar_button"):
                ctk.CTkButton(
                    self.taskbar,
                    image=app_ico_ctk,
                    text="",
                    bg_color="transparent",
                    fg_color="transparent",
                    width=70,
                    height=70,
                    hover_color=("#b8b8b8", "#343435"),
                    command=lambda app=app_instance: self.open_app(app),
                ).pack(side="left")
            if app.get("startmenu_button"):
                ctk.CTkButton(
                    self.startmenu,
                    text=app["name"],
                    image=app_ico_ctk,
                    compound="left",
                    border_spacing=5,
                    bg_color="transparent",
                    fg_color="transparent",
                    hover_color=("#b8b8b8", "#343435"),
                    command=lambda app=app_instance: self.open_app(app),
                ).pack(side="top", fill="x")

            self.apps[app["name"].lower()] = {
                "instance": app_instance,
                "icon": app["icon"],
            }

        ctrl_panel = self.create_ctrl_panel()

        self.apps["control panel"] = {
            "instance": ctrl_panel,
            "icon": "textures/ctrlpanel.png",
        }

        ctrl_panel_ico = Image.open("textures/ctrlpanel.png")
        ctrl_panel_ico.thumbnail((50, 50))
        ctrl_panel_ico_ctk = ctk.CTkImage(ctrl_panel_ico, size=ctrl_panel_ico.size)
        ctk.CTkButton(
            self.taskbar,
            text="",
            image=ctrl_panel_ico_ctk,
            border_width=0,
            fg_color="transparent",
            hover_color=("#b8b8b8", "#343435"),
            width=70,
            height=70,
            command=lambda: self.open_app(ctrl_panel),
        ).pack(side="left")

        ctk.CTkButton(
            self.startmenu,
            text="Control Panel",
            image=ctrl_panel_ico_ctk,
            fg_color="transparent",
            border_width=0,
            hover_color=("#b8b8b8", "#343435"),
            compound="left",
            border_spacing=20,
            command=lambda: self.open_app(ctrl_panel),
        ).pack(side="top", fill="x")

        shutdownimg = Image.open("textures/closeicon.png")
        shutdownimgctk = ctk.CTkImage(shutdownimg, size=(70, 70))
        self.shutdownbtn = ctk.CTkButton(
            self.taskbar,
            border_width=0,
            width=70,
            height=70,
            hover_color=("#b8b8b8", "#343435"),
            text="",
            bg_color="transparent",
            fg_color="transparent",
            image=shutdownimgctk,
        )

        self.startmenuio = ctk.CTkFrame(self, width=50, height=410)
        self.startmenuio.pack_propagate(False)

        start_shutdownimgctk = ctk.CTkImage(shutdownimg, size=(40, 40))

        self.start_shutdownbtn = ctk.CTkButton(
            self.startmenuio,
            border_width=0,
            width=50,
            height=50,
            hover_color=("#b8b8b8", "#343435"),
            text="",
            bg_color="transparent",
            fg_color="transparent",
            image=start_shutdownimgctk,
        )
        self.start_shutdownbtn.pack(side="bottom")

        if settings["messagebox_shutdown"]:
            self.shutdownbtn.configure(command=self.shutdown)
            self.start_shutdownbtn.configure(command=self.shutdown)
        if not settings["messagebox_shutdown"]:
            self.shutdownbtn.configure(command=self._shutdown)
            self.start_shutdownbtn.configure(command=self._shutdown)
        self.shutdownbtn.pack(side="left")

        if settings["appearance_mode"] == "Light":
            for btn in self.taskbar.winfo_children():
                if type(btn) == ctk.CTkButton:
                    btn.configure(hover_color="#b8b8b8")

            for btn in self.startmenu.winfo_children():
                if type(btn) == ctk.CTkButton:
                    btn.configure(hover_color="#b8b8b8")

            for btn in self.searchmenu.winfo_children():
                if type(btn) == ctk.CTkButton:
                    btn.configure(hover_color="#b8b8b8")

        self.update()
        self.update_idletasks()

        if settings["login_on_boot"]:
            self.login_page = LoginPage(self, self.winfo_width(), self.winfo_height())
            self.login_page.lift()
            self.login_page.place(x=0, y=0)

        self.app_search_bar.bind("<KeyRelease>", self.handle_search)
        self.after(200, self.change_win_ico)

    def handle_search(self, event=None):
        for widget in self.searchmenu.winfo_children():
            widget.destroy()

        for app in self.apps:
            if self.app_search_bar.get().lower() in app:
                app_img = Image.open(self.apps[app]["icon"])  # type: ignore
                app_img.thumbnail((50, 50))
                app_img_ctk = ctk.CTkImage(app_img, size=app_img.size)
                ctk.CTkButton(
                    self.searchmenu,
                    image=app_img_ctk,
                    text=app.title(),
                    hover_color=("#b8b8b8", "#343435"),
                    border_width=0,
                    fg_color="transparent",
                    compound="left",
                    border_spacing=20,
                    command=lambda app=self.apps[app]["instance"]: self.open_app(app),
                ).pack(pady=5, fill="x")

        self.searchmenu.place(x=70, y=self.winfo_height() - 480)

    @staticmethod
    def open_app(app: WindowPackManager):
        app.place(x=app.position["x"], y=app.position["y"])
        app.lift()

    def resize_background(self, event: Event):
        if event.widget == self:
            self.backgroundctk.configure(size=(self.winfo_width(), self.winfo_height()))
            self.background.configure(image=self.backgroundctk)
            self.taskbar.configure(width=self.winfo_width(), height=70)
            self.taskbar.pack_propagate(False)
            self.taskbar.place(x=0, y=self.winfo_height() - 70)

    def toggle_start_menu(self):
        if not self.startmenuopened:
            self.startmenu.place(x=50, y=self.winfo_height() - 480)
            self.startmenuio.place(x=0, y=self.winfo_height() - 480)
            self.searchmenu.place_forget()
            self.app_search_bar.set("")
            self.app_search_bar.configure(placeholder_text="Enter app name")
            self.startmenuopened = True
        else:
            self.startmenu.place_forget()
            self.startmenuio.place_forget()
            self.startmenuopened = False

    def _shutdown(self):
        with open("settings.json", "w") as f:
            json.dump(settings, f, indent=4)
        self.destroy()

    def shutdown(self):
        ShutdownMsgBox = MessageBoxYesNo(
            self,
            "Shutdown",
            "Are you sure you want to shutdown",
            self._shutdown,
            image="textures/information.png",
        )
        ShutdownMsgBox.place(x=60, y=60)

    def change_background(self, filepath: str):
        self.backgroundimg = Image.open(filepath)
        self.backgroundctk = ctk.CTkImage(
            self.backgroundimg, size=(self.winfo_width(), self.winfo_height())
        )
        settings["background"] = filepath
        self.background.configure(image=self.backgroundctk)

    def create_ctrl_panel(self) -> WindowPackManager:
        ctrl_panel = WindowPackManager(
            self, "Control Panel", (960, 480), "textures/ctrlpanel.png"
        )

        tabs = ctk.CTkTabview(ctrl_panel)

        tabs_list: list[str] = ["Personalization", "Preferences"]

        for tab in tabs_list:
            tabs.add(tab)

        personalization_tab = ctk.CTkScrollableFrame(tabs.tab("Personalization"))
        personalization_tab.pack(fill="both", expand=True)

        background_choices = None

        def _change_appearance_mode(appearance_mode: str):
            if appearance_mode == "Light":

                settings["appearance_mode"] = "Light"
                ctk.set_appearance_mode(appearance_mode)

            elif appearance_mode == "Dark":

                settings["appearance_mode"] = "Dark"
                ctk.set_appearance_mode(appearance_mode)

        def _restart_os():
            subprocess.Popen((sys.executable, "main.py"))
            self._shutdown()

        def _change_color_theme(color_theme: str):
            if color_theme == "dark-blue":
                settings["color_theme"] = "dark-blue"
                _restart_os()
            elif color_theme == "blue":
                settings["color_theme"] = "blue"
                _restart_os()
            elif color_theme == "green":
                settings["color_theme"] = "green"
                _restart_os()
            elif color_theme == "gold":
                settings["color_theme"] = "gold"
                _restart_os()

        appearance_mode_switch = ctk.CTkOptionMenu(
            master=personalization_tab,
            values=["Dark", "Light"],
            command=_change_appearance_mode,
        )
        appearance_mode_switch.pack(side="top", pady=5, padx=5)
        appearance_mode_switch.set(settings["appearance_mode"])

        color_mode_switch = ctk.CTkOptionMenu(
            personalization_tab,
            values=["dark-blue", "blue", "green", "gold"],
            command=_change_color_theme,
        )
        color_mode_switch.pack(side="top", pady=5, padx=5)

        color_mode_switch.set(settings["color_theme"])

        background_choices = ctk.CTkFrame(personalization_tab)
        background_choices.pack(side="top")

        row_num: int = 0
        column_num: int = 0
        background_num: int = 0

        for file in os.listdir("textures"):
            if "background" in file:
                file_path = f"textures/background{background_num}.png"
                img = Image.open(file_path)
                img.thumbnail(size=(100, 100))
                imgctk = ctk.CTkImage(img, size=img.size)
                ctk.CTkButton(
                    background_choices,
                    text="",
                    fg_color="transparent",
                    hover_color=("#b8b8b8", "#343435"),
                    image=imgctk,
                    width=100,
                    height=100,
                    command=lambda background=file_path: self.change_background(
                        background
                    ),
                ).grid(row=row_num, column=column_num)
                column_num += 1
                background_num += 1
            if column_num == 5:
                row_num += 1
                column_num = 0

        preferences_frame = ctk.CTkScrollableFrame(tabs.tab("Preferences"))
        preferences_frame.pack(fill="both", expand=True)

        shutdown_var = ctk.BooleanVar(value=False)

        def _messagebox_shutdown():
            if shutdown_var.get():
                self.shutdownbtn.configure(command=self.shutdown)
                self.protocol("WM_DELETE_WINDOW", self.shutdown)
                settings["messagebox_shutdown"] = True
            elif not shutdown_var.get():
                self.shutdownbtn.configure(command=self._shutdown)
                self.protocol("WM_DELETE_WINDOW", self._shutdown)
                settings["messagebox_shutdown"] = False

        messagebox_shutdown_switch = ctk.CTkSwitch(
            preferences_frame,
            text="Toggle Messagebox Shutdown",
            variable=shutdown_var,
            command=_messagebox_shutdown,
        )
        if settings["messagebox_shutdown"]:
            messagebox_shutdown_switch.select()

        messagebox_shutdown_switch.pack(side="top")

        fullscreen_var = ctk.BooleanVar(value=False)

        def _fullscreen():
            if not fullscreen_var.get():
                self.attributes("-fullscreen", False)
                settings["fullscreen"] = False
            elif fullscreen_var.get():
                self.attributes("-fullscreen", True)
                settings["fullscreen"] = True

        fullscreen_switch = ctk.CTkSwitch(
            preferences_frame,
            text="Toggle Fullscreen",
            variable=fullscreen_var,
            command=_fullscreen,
        )

        if settings["fullscreen"]:
            fullscreen_switch.select()

        fullscreen_switch.pack(side="top")

        login_on_boot_var = ctk.BooleanVar(value=False)

        def _login_on_boot():
            if login_on_boot_var.get():
                settings["login_on_boot"] = False
            elif not login_on_boot_var.get():
                settings["login_on_boot"] = True

        login_on_boot_switch = ctk.CTkSwitch(
            preferences_frame,
            text="Toggle login on boot",
            variable=login_on_boot_var,
            command=_login_on_boot
        )

        if settings["login_on_boot"]:
            login_on_boot_switch.select()

        login_on_boot_switch.pack(side="top")

        tabs.pack(fill="both", expand=True)

        return ctrl_panel

    def change_win_ico(self):
        winico = Image.open("textures/startmenu.png")
        winicotitle = ImageTk.PhotoImage(winico.resize((16, 16)))
        self.iconphoto(False, winicotitle)  # type: ignore


if __name__ == "__main__":
    root = App()
    end_time = perf_counter()
    print(f"Startup time: {end_time - start_time:.2f}s")
    root.mainloop()
