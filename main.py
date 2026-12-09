# ==========================================
# main.py
# E-Library System
# ==========================================

import tkinter as tk
from tkinter import messagebox

# Root level dashboard import
from dashboard import Dashboard

# modules folder ke andar se authentication import
from modules.authentication import LoginWindow


# ==========================================
# APP CONTROLLER
# ==========================================

class AppController:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("E-Library System")

        # Window screen ke center me open karne ke liye
        self.center_window(1100, 650)

        # Login screen dikhaein
        self.show_login()

    # ==========================================
    # CENTER WINDOW
    # ==========================================

    def center_window(self, width, height):

        self.root.update_idletasks()

        x = (
            self.root.winfo_screenwidth() // 2
        ) - (
            width // 2
        )

        y = (
            self.root.winfo_screenheight() // 2
        ) - (
            height // 2
        )

        self.root.geometry(
            f"{width}x{height}+{x}+{y}"
        )

    # ==========================================
    # CLEAR SCREEN
    # ==========================================

    def clear_screen(self):
        """Purani screen ke sabhi widgets ko saaf karne ke liye."""

        for widget in self.root.winfo_children():

            widget.destroy()

    # ==========================================
    # LOGIN SCREEN
    # ==========================================

    def show_login(self):

        self.clear_screen()

        # LoginWindow initialize karein
        LoginWindow(
            self.root,
            on_login_success=self.show_dashboard
        )

    # ==========================================
    # DASHBOARD
    # ==========================================

    def show_dashboard(self, role="admin"):
    
     self.clear_screen()

    # Dashboard initialize karein
     Dashboard(self.root, role=role)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    app = AppController()

    app.root.mainloop()