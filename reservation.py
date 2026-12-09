# reservation.py
# Simple Book Reservation System (Tkinter + MongoDB)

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
root.title("Book Reservation")
root.geometry("850x500")

student_var = tk.StringVar()
book_var = tk.StringVar()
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
 student_var.set("")
 book_var.set("")
 search_var.set("")


def load_data():

 tree.delete(*tree.get_children())

 rows = db.reservation.find()

 for row in rows:
  tree.insert(
 "", tk.END,
 values=(
 str(row["_id"]),
 row.get("student_name", ""),
 row.get("book_name", ""),
 row.get("reservation_date", ""),
 row.get("status", ""),
 ),
 )


def reserve_book():

 if student_var.get() == "" or book_var.get() == "":
  messagebox.showerror("Error", "Enter Student Name and Book Name")
 return

 reserve_date = datetime.now().strftime("%d-%m-%Y")

 db.reservation.insert_one({
 "student_name": student_var.get(),
 "book_name": book_var.get(),
 "reservation_date": reserve_date,
 "status": "Reserved",
 })

 messagebox.showinfo("Success", "Book Reserved Successfully")

 clear()
 load_data()


def select_data(event):

 global selected_id

 row = tree.focus()
 values = tree.item(row)["values"]

 if values:
  selected_id = values[0]
 student_var.set(values[1])
 book_var.set(values[2])


def cancel_reservation():

 global selected_id

 if selected_id == "":
  messagebox.showerror("Error", "Select Reservation")
 return

 db.reservation.delete_one({"_id": to_object_id(selected_id)})

 messagebox.showinfo("Success", "Reservation Cancelled")

 clear()
 load_data()


def search_reservation():

 tree.delete(*tree.get_children())

 text = search_var.get()

 rows = db.reservation.find({
 "$or": [
 {"student_name": {"$regex": text, "$options": "i"}},
 {"book_name": {"$regex": text, "$options": "i"}},
 ]
 })

 for row in rows:
  tree.insert(
 "", tk.END,
 values=(
 str(row["_id"]),
 row.get("student_name", ""),
 row.get("book_name", ""),
 row.get("reservation_date", ""),
 row.get("status", ""),
 ),
 )


# ---------------- TITLE ---------------- #

title = tk.Label(
 root,
 text="Book Reservation",
 font=("Arial", 18, "bold"),
 bg="navy",
 fg="white"
)

title.pack(fill="x")

# ---------------- LEFT FRAME ---------------- #

left = tk.Frame(root)
left.pack(side="left", padx=20, pady=20)

tk.Label(left, text="Student Name").grid(row=0, column=0, pady=10)
tk.Entry(left, textvariable=student_var, width=30).grid(row=0, column=1)

tk.Label(left, text="Book Name").grid(row=1, column=0, pady=10)
tk.Entry(left, textvariable=book_var, width=30).grid(row=1, column=1)

tk.Button(
 left,
 text="Reserve Book",
 bg="green",
 fg="white",
 command=reserve_book
).grid(row=2, column=0, pady=20)

tk.Button(
 left,
 text="Cancel Reservation",
 bg="red",
 fg="white",
 command=cancel_reservation
).grid(row=2, column=1)

tk.Button(
 left,
 text="Clear",
 command=clear
).grid(row=3, column=0, columnspan=2)

# ---------------- RIGHT FRAME ---------------- #

right = tk.Frame(root)
right.pack(side="right", padx=20, pady=20)

tk.Entry(
 right,
 textvariable=search_var,
 width=25
).pack(pady=5)

tk.Button(
 right,
 text="Search",
 command=search_reservation
).pack()

columns = (
 "ID",
 "Student",
 "Book",
 "Reservation Date",
 "Status"
)

tree = ttk.Treeview(
 right,
 columns=columns,
 show="headings",
 height=15
)

for col in columns:
 tree.heading(col, text=col)
 tree.column(col, width=200 if col == "ID" else 120)

tree.pack()

tree.bind("<ButtonRelease-1>", select_data)

load_data()

root.mainloop()