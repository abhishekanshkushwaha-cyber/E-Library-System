# ==========================================
# staff.py
# E-Library System
# Staff (Tkinter + MongoDB)
# ==========================================

import os
import sys
import tkinter as tk

from tkinter import messagebox, ttk

from bson.objectid import ObjectId
from bson.errors import InvalidId

# ==========================================
# PROJECT ROOT PATH
# ==========================================

sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

from database import get_connection


# ==========================================
# MONGODB DATABASE CONNECTION
# ==========================================

try:

    db = get_connection()

    staff_collection = db["staff"]

except Exception as e:

    messagebox.showerror(
        "Database Error",
        f"MongoDB connection failed.\n\n{e}"
    )

    sys.exit()


# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()

root.title("Staff")

root.geometry("950x550")

root.configure(
    bg="white"
)

root.resizable(
    False,
    False
)


# ==========================================
# VARIABLES
# ==========================================

staff_id = ""

name_var = tk.StringVar()
designation_var = tk.StringVar()
mobile_var = tk.StringVar()
email_var = tk.StringVar()
address_var = tk.StringVar()
search_var = tk.StringVar()


# ==========================================
# OBJECT ID HELPER
# ==========================================

def to_object_id(value):

    try:

        return ObjectId(
            str(value)
        )

    except (
        InvalidId,
        TypeError
    ):

        return None


# ==========================================
# CLEAR DATA
# ==========================================

def clear():

    global staff_id

    staff_id = ""

    name_var.set("")
    designation_var.set("")
    mobile_var.set("")
    email_var.set("")
    address_var.set("")

    selected = tree.selection()

    if selected:

        tree.selection_remove(
            selected
        )


# ==========================================
# LOAD STAFF DATA
# ==========================================

def load_data():

    try:

        tree.delete(
            *tree.get_children()
        )

        documents = staff_collection.find().sort(
            "_id",
            -1
        )

        for doc in documents:

            tree.insert(
                "",
                tk.END,
                values=(
                    str(doc["_id"]),
                    doc.get(
                        "name",
                        ""
                    ),
                    doc.get(
                        "designation",
                        ""
                    ),
                    doc.get(
                        "mobile",
                        ""
                    ),
                    doc.get(
                        "email",
                        ""
                    ),
                    doc.get(
                        "address",
                        ""
                    )
                )
            )

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            f"Staff data load nahi ho pa raha.\n\n{e}"
        )


# ==========================================
# ADD STAFF
# ==========================================

def add_staff():

    name = name_var.get().strip()

    if name == "":

        messagebox.showerror(
            "Error",
            "Enter Staff Name"
        )

        return

    staff_data = {
        "name": name,
        "designation": designation_var.get().strip(),
        "mobile": mobile_var.get().strip(),
        "email": email_var.get().strip(),
        "address": address_var.get().strip()
    }

    try:

        staff_collection.insert_one(
            staff_data
        )

        messagebox.showinfo(
            "Success",
            "Staff Added Successfully"
        )

        clear()

        load_data()

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )


# ==========================================
# SELECT STAFF
# ==========================================

def select_data(event):

    global staff_id

    row = tree.focus()

    if not row:

        return

    data = tree.item(
        row
    )

    values = data.get(
        "values",
        []
    )

    if values:

        staff_id = values[0]

        name_var.set(
            values[1]
        )

        designation_var.set(
            values[2]
        )

        mobile_var.set(
            values[3]
        )

        email_var.set(
            values[4]
        )

        address_var.set(
            values[5]
        )


# ==========================================
# UPDATE STAFF
# ==========================================

def update_staff():

    global staff_id

    if staff_id == "":

        messagebox.showerror(
            "Error",
            "Select Staff from list"
        )

        return

    name = name_var.get().strip()

    if name == "":

        messagebox.showerror(
            "Error",
            "Enter Staff Name"
        )

        return

    object_id = to_object_id(
        staff_id
    )

    if object_id is None:

        messagebox.showerror(
            "Error",
            "Invalid Staff ID"
        )

        return

    try:

        result = staff_collection.update_one(
            {
                "_id": object_id
            },
            {
                "$set": {
                    "name": name,
                    "designation": designation_var.get().strip(),
                    "mobile": mobile_var.get().strip(),
                    "email": email_var.get().strip(),
                    "address": address_var.get().strip()
                }
            }
        )

        if result.matched_count == 0:

            messagebox.showerror(
                "Error",
                "Staff not found"
            )

            return

        messagebox.showinfo(
            "Success",
            "Staff Updated Successfully"
        )

        clear()

        load_data()

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )


# ==========================================
# DELETE STAFF
# ==========================================

def delete_staff():

    global staff_id

    if staff_id == "":

        messagebox.showerror(
            "Error",
            "Select Staff from list"
        )

        return

    answer = messagebox.askyesno(
        "Delete",
        "Delete Selected Staff?"
    )

    if not answer:

        return

    object_id = to_object_id(
        staff_id
    )

    if object_id is None:

        messagebox.showerror(
            "Error",
            "Invalid Staff ID"
        )

        return

    try:

        result = staff_collection.delete_one(
            {
                "_id": object_id
            }
        )

        if result.deleted_count == 0:

            messagebox.showerror(
                "Error",
                "Staff not found"
            )

            return

        messagebox.showinfo(
            "Success",
            "Staff Deleted Successfully"
        )

        clear()

        load_data()

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )


# ==========================================
# SEARCH STAFF
# ==========================================

def search_staff():

    query_str = search_var.get().strip()

    try:

        tree.delete(
            *tree.get_children()
        )

        if query_str == "":

            load_data()

            return

        documents = staff_collection.find(
            {
                "name": {
                    "$regex": query_str,
                    "$options": "i"
                }
            }
        )

        for doc in documents:

            tree.insert(
                "",
                tk.END,
                values=(
                    str(doc["_id"]),
                    doc.get(
                        "name",
                        ""
                    ),
                    doc.get(
                        "designation",
                        ""
                    ),
                    doc.get(
                        "mobile",
                        ""
                    ),
                    doc.get(
                        "email",
                        ""
                    ),
                    doc.get(
                        "address",
                        ""
                    )
                )
            )

    except Exception as e:

        messagebox.showerror(
            "Search Error",
            str(e)
        )


# ==========================================
# TITLE
# ==========================================

title = tk.Label(
    root,
    text="Staff",
    font=("Arial", 20, "bold"),
    bg="#003366",
    fg="white",
    pady=10
)

title.pack(
    fill="x"
)


# ==========================================
# LEFT FRAME
# ==========================================

left = tk.Frame(
    root,
    bd=2,
    relief="groove",
    bg="white"
)

left.place(
    x=10,
    y=60,
    width=360,
    height=470
)


# ==========================================
# STAFF NAME
# ==========================================

tk.Label(
    left,
    text="Staff Name",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=0,
    column=0,
    padx=10,
    pady=10
)

tk.Entry(
    left,
    textvariable=name_var,
    width=25
).grid(
    row=0,
    column=1
)


# ==========================================
# DESIGNATION
# ==========================================

tk.Label(
    left,
    text="Designation",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=1,
    column=0,
    padx=10,
    pady=10
)

tk.Entry(
    left,
    textvariable=designation_var,
    width=25
).grid(
    row=1,
    column=1
)


# ==========================================
# MOBILE
# ==========================================

tk.Label(
    left,
    text="Mobile",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=2,
    column=0,
    padx=10,
    pady=10
)

tk.Entry(
    left,
    textvariable=mobile_var,
    width=25
).grid(
    row=2,
    column=1
)


# ==========================================
# EMAIL
# ==========================================

tk.Label(
    left,
    text="Email",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=3,
    column=0,
    padx=10,
    pady=10
)

tk.Entry(
    left,
    textvariable=email_var,
    width=25
).grid(
    row=3,
    column=1
)


# ==========================================
# ADDRESS
# ==========================================

tk.Label(
    left,
    text="Address",
    bg="white",
    font=("Arial", 10, "bold")
).grid(
    row=4,
    column=0,
    padx=10,
    pady=10
)

tk.Entry(
    left,
    textvariable=address_var,
    width=25
).grid(
    row=4,
    column=1
)


# ==========================================
# ADD BUTTON
# ==========================================

tk.Button(
    left,
    text="Add",
    bg="green",
    fg="white",
    width=10,
    command=add_staff
).grid(
    row=5,
    column=0,
    pady=20
)


# ==========================================
# UPDATE BUTTON
# ==========================================

tk.Button(
    left,
    text="Update",
    bg="blue",
    fg="white",
    width=10,
    command=update_staff
).grid(
    row=5,
    column=1
)


# ==========================================
# DELETE BUTTON
# ==========================================

tk.Button(
    left,
    text="Delete",
    bg="red",
    fg="white",
    width=10,
    command=delete_staff
).grid(
    row=6,
    column=0
)


# ==========================================
# CLEAR BUTTON
# ==========================================

tk.Button(
    left,
    text="Clear",
    width=10,
    command=clear
).grid(
    row=6,
    column=1
)


# ==========================================
# RIGHT FRAME
# ==========================================

right = tk.Frame(
    root,
    bd=2,
    relief="groove",
    bg="white"
)

right.place(
    x=390,
    y=60,
    width=540,
    height=470
)


# ==========================================
# SEARCH BOX
# ==========================================

tk.Entry(
    right,
    textvariable=search_var,
    width=30
).pack(
    pady=10
)


# ==========================================
# SEARCH BUTTON
# ==========================================

tk.Button(
    right,
    text="Search",
    width=12,
    command=search_staff
).pack(
    pady=5
)


# ==========================================
# TABLE
# ==========================================

columns = (
    "ID",
    "Name",
    "Designation",
    "Mobile",
    "Email",
    "Address"
)

tree = ttk.Treeview(
    right,
    columns=columns,
    show="headings"
)


# ==========================================
# TABLE HEADINGS
# ==========================================

for col in columns:

    tree.heading(
        col,
        text=col
    )

    if col == "ID":

        tree.column(
            col,
            width=150
        )

    else:

        tree.column(
            col,
            width=90
        )


# ==========================================
# SCROLLBARS
# ==========================================

scroll_y = ttk.Scrollbar(
    right,
    orient="vertical",
    command=tree.yview
)

scroll_x = ttk.Scrollbar(
    right,
    orient="horizontal",
    command=tree.xview
)

tree.configure(
    yscrollcommand=scroll_y.set,
    xscrollcommand=scroll_x.set
)


# ==========================================
# PACK TABLE
# ==========================================

tree.pack(
    side="top",
    fill="both",
    expand=True
)

scroll_y.pack(
    side="right",
    fill="y"
)

scroll_x.pack(
    side="bottom",
    fill="x"
)


# ==========================================
# TABLE CLICK EVENT
# ==========================================

tree.bind(
    "<ButtonRelease-1>",
    select_data
)


# ==========================================
# LOAD DATA
# ==========================================

load_data()


# ==========================================
# START APPLICATION
# ==========================================

root.mainloop()