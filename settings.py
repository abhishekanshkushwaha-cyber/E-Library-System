# ==========================================
# settings.py
# E-Library System
# Library Settings (Tkinter + MongoDB)
# ==========================================

import tkinter as tk
from tkinter import messagebox

from database import get_connection


# ==========================================
# DATABASE
# ==========================================

db = get_connection()
settings_collection = db["settings"]


# ==========================================
# WINDOW
# ==========================================

root = tk.Tk()

root.title("Library Settings")
root.geometry("550x500")
root.configure(bg="white")
root.resizable(False, False)


# ==========================================
# VARIABLES
# ==========================================

library_name_var = tk.StringVar()
admin_email_var = tk.StringVar()
fine_per_day_var = tk.StringVar(value="5")
library_phone_var = tk.StringVar()
library_address_var = tk.StringVar()


# ==========================================
# LOAD SETTINGS
# ==========================================

def load_settings():

    try:

        data = settings_collection.find_one({
            "setting_type": "library"
        })

        if data:

            library_name_var.set(
                data.get("library_name", "")
            )

            admin_email_var.set(
                data.get("admin_email", "")
            )

            fine_per_day_var.set(
                str(data.get("fine_per_day", 5))
            )

            library_phone_var.set(
                data.get("library_phone", "")
            )

            library_address_var.set(
                data.get("library_address", "")
            )

        else:

            library_name_var.set(
                "E-Library System"
            )

            fine_per_day_var.set("5")

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            f"Settings load nahi ho paayi.\n\n{e}"
        )


# ==========================================
# SAVE SETTINGS
# ==========================================

def save_settings():

    library_name = library_name_var.get().strip()
    admin_email = admin_email_var.get().strip()
    fine_text = fine_per_day_var.get().strip()
    library_phone = library_phone_var.get().strip()
    library_address = library_address_var.get().strip()


    # --------------------------------------
    # Library Name Validation
    # --------------------------------------

    if library_name == "":

        messagebox.showerror(
            "Error",
            "Please enter Library Name."
        )

        return


    # --------------------------------------
    # Fine Validation
    # --------------------------------------

    try:

        fine_per_day = float(fine_text)

        if fine_per_day < 0:

            messagebox.showerror(
                "Error",
                "Fine amount negative nahi ho sakta."
            )

            return

    except ValueError:

        messagebox.showerror(
            "Error",
            "Fine Per Day mein valid number enter karein."
        )

        return


    # --------------------------------------
    # Save to MongoDB
    # --------------------------------------

    try:

        settings_collection.update_one(
            {
                "setting_type": "library"
            },
            {
                "$set": {
                    "setting_type": "library",
                    "library_name": library_name,
                    "admin_email": admin_email,
                    "fine_per_day": fine_per_day,
                    "library_phone": library_phone,
                    "library_address": library_address
                }
            },
            upsert=True
        )

        messagebox.showinfo(
            "Success",
            "Settings Saved Successfully."
        )

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            f"Settings save nahi ho paayi.\n\n{e}"
        )


# ==========================================
# CLEAR SETTINGS
# ==========================================

def clear_settings():

    library_name_var.set("")
    admin_email_var.set("")
    fine_per_day_var.set("5")
    library_phone_var.set("")
    library_address_var.set("")


# ==========================================
# CLOSE WINDOW
# ==========================================

def close_window():

    root.destroy()


# ==========================================
# TITLE
# ==========================================

title = tk.Label(
    root,
    text="⚙ Library Settings",
    bg="#003366",
    fg="white",
    font=("Arial", 18, "bold"),
    pady=12
)

title.pack(
    fill="x"
)


# ==========================================
# MAIN FRAME
# ==========================================

frame = tk.Frame(
    root,
    bg="white"
)

frame.pack(
    padx=30,
    pady=25
)


# ==========================================
# LIBRARY NAME
# ==========================================

tk.Label(
    frame,
    text="Library Name",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=0,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

tk.Entry(
    frame,
    textvariable=library_name_var,
    width=32
).grid(
    row=0,
    column=1,
    padx=10,
    pady=10
)


# ==========================================
# ADMIN EMAIL
# ==========================================

tk.Label(
    frame,
    text="Admin Email",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=1,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

tk.Entry(
    frame,
    textvariable=admin_email_var,
    width=32
).grid(
    row=1,
    column=1,
    padx=10,
    pady=10
)


# ==========================================
# FINE PER DAY
# ==========================================

tk.Label(
    frame,
    text="Fine Per Day (₹)",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=2,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

tk.Entry(
    frame,
    textvariable=fine_per_day_var,
    width=32
).grid(
    row=2,
    column=1,
    padx=10,
    pady=10
)


# ==========================================
# PHONE
# ==========================================

tk.Label(
    frame,
    text="Library Phone",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=3,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

tk.Entry(
    frame,
    textvariable=library_phone_var,
    width=32
).grid(
    row=3,
    column=1,
    padx=10,
    pady=10
)


# ==========================================
# ADDRESS
# ==========================================

tk.Label(
    frame,
    text="Library Address",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=4,
    column=0,
    sticky="w",
    padx=10,
    pady=10
)

tk.Entry(
    frame,
    textvariable=library_address_var,
    width=32
).grid(
    row=4,
    column=1,
    padx=10,
    pady=10
)


# ==========================================
# BUTTON FRAME
# ==========================================

button_frame = tk.Frame(
    root,
    bg="white"
)

button_frame.pack(
    pady=10
)


# ==========================================
# SAVE BUTTON
# ==========================================

tk.Button(
    button_frame,
    text="Save Settings",
    bg="green",
    fg="white",
    width=16,
    font=("Arial", 10, "bold"),
    command=save_settings
).grid(
    row=0,
    column=0,
    padx=5
)


# ==========================================
# CLEAR BUTTON
# ==========================================

tk.Button(
    button_frame,
    text="Clear",
    bg="orange",
    fg="white",
    width=12,
    font=("Arial", 10, "bold"),
    command=clear_settings
).grid(
    row=0,
    column=1,
    padx=5
)


# ==========================================
# CLOSE BUTTON
# ==========================================

tk.Button(
    button_frame,
    text="Close",
    bg="red",
    fg="white",
    width=12,
    font=("Arial", 10, "bold"),
    command=close_window
).grid(
    row=0,
    column=2,
    padx=5
)


# ==========================================
# INFORMATION
# ==========================================

tk.Label(
    root,
    text="Settings MongoDB ki 'settings' collection mein save hongi.",
    bg="white",
    fg="gray",
    font=("Arial", 9)
).pack(
    pady=15
)


# ==========================================
# LOAD EXISTING SETTINGS
# ==========================================

load_settings()


# ==========================================
# START APPLICATION
# ==========================================

root.mainloop()