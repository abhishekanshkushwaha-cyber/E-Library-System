# ==========================================
# notifications.py
# E-Library System
# Notification (Tkinter + MongoDB)
# ==========================================

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from bson import ObjectId
from bson.errors import InvalidId
from database import get_connection

# ---------------- DATABASE ---------------- #

db = get_connection()

# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Library Notifications")
root.geometry("900x550")
root.configure(bg="white")

title_var = tk.StringVar()
date_var = tk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
search_var = tk.StringVar()

selected_id = ""

# ---------------- FUNCTIONS ---------------- #

def to_object_id(value):
  try:
        return ObjectId(str(value))
  except (InvalidId, TypeError):
   return None


def clear():
 global selected_id
 selected_id = ""

 title_var.set("")
 date_var.set(datetime.now().strftime("%d-%m-%Y"))
 message_text.delete("1.0", tk.END)
 search_var.set("")


def load_data():

 tree.delete(*tree.get_children())

 rows = db.notifications.find().sort("_id", -1)

 for row in rows:
  tree.insert(
 "", tk.END,
 values=(
 str(row["_id"]),
 row.get("title", ""),
 row.get("message", ""),
 row.get("notify_date", ""),
 ),
 )


def add_notification():

 if title_var.get() == "":
  messagebox.showerror("Error", "Enter Notification Title")
 return

 message = message_text.get("1.0", tk.END).strip()

 db.notifications.insert_one({
 "title": title_var.get(),
 "message": message,
 "notify_date": date_var.get(),
 })

 messagebox.showinfo(
 "Success",
 "Notification Saved Successfully"
 )

 clear()
 load_data()


def select_data(event):

 global selected_id

 row = tree.focus()

 values = tree.item(row)["values"]

 if values:

  selected_id = values[0]

 title_var.set(values[1])
 message_text.delete("1.0", tk.END)
 message_text.insert(tk.END, values[2])
 date_var.set(values[3])


def delete_notification():

 global selected_id

 if selected_id == "":
  messagebox.showerror("Error", "Select Notification")
 return

 db.notifications.delete_one({"_id": to_object_id(selected_id)})

 messagebox.showinfo(
 "Success",
 "Notification Deleted"
 )

 clear()
 load_data()


def search_notification():

 tree.delete(*tree.get_children())

 rows = db.notifications.find(
 {"title": {"$regex": search_var.get(), "$options": "i"}}
 )

 for row in rows:
  tree.insert(
 "", tk.END,
 values=(
 str(row["_id"]),
 row.get("title", ""),
 row.get("message", ""),
 row.get("notify_date", ""),
 ),
 )


# ---------------- TITLE ---------------- #

tk.Label(
 root,
 text="Library Notifications",
 bg="#003366",
 fg="white",
 font=("Arial",18,"bold"),
 pady=10
).pack(fill="x")

# ---------------- LEFT FRAME ---------------- #

left = tk.Frame(root)
left.pack(side="left", padx=20, pady=20)

tk.Label(left, text="Title").grid(row=0, column=0, pady=8)
tk.Entry(left, textvariable=title_var, width=30).grid(row=0, column=1)

tk.Label(left, text="Date").grid(row=1, column=0, pady=8)
tk.Entry(left, textvariable=date_var, width=30).grid(row=1, column=1)

tk.Label(left, text="Message").grid(row=2, column=0, pady=8)

message_text = tk.Text(left, width=30, height=8)
message_text.grid(row=2, column=1)

tk.Button(
 left,
 text="Save",
 bg="green",
 fg="white",
 width=12,
 command=add_notification
).grid(row=3, column=0, pady=10)

tk.Button(
 left,
 text="Delete",
 bg="red",
 fg="white",
 width=12,
 command=delete_notification
).grid(row=3, column=1)

tk.Button(
 left,
 text="Clear",
 width=12,
 command=clear
).grid(row=4, column=0, columnspan=2)

# ---------------- RIGHT FRAME ---------------- #

right = tk.Frame(root)
right.pack(side="right", padx=20, pady=20)

tk.Entry(
 right,
 textvariable=search_var,
 width=30
).pack(pady=5)

tk.Button(
 right,
 text="Search",
 command=search_notification
).pack()

columns = (
 "ID",
 "Title",
 "Message",
 "Date"
)

tree = ttk.Treeview(
 right,
 columns=columns,
 show="headings",
 height=18
)

for col in columns:
 tree.heading(col, text=col)
 tree.column(col, width=200 if col == "ID" else 150)

tree.pack()

tree.bind("<ButtonRelease-1>", select_data)

load_data()

root.mainloop()