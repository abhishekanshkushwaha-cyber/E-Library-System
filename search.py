# ==========================================
# search.py
# E-Library System
# Search Books (Tkinter + MongoDB)
# ==========================================

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox

from database import get_connection

# ---------------- DATABASE ---------------- #

db = get_connection()

# ---------------- WINDOW ---------------- #

root = tk.Tk()
root.title("Search Books")
root.geometry("900x500")
root.configure(bg="white")

search_var = tk.StringVar()

# ---------------- FUNCTIONS ---------------- #

def row_from_doc(row):
 return (
 str(row["_id"]),
 row.get("book_name", ""),
 row.get("author", ""),
 row.get("category", ""),
 row.get("publisher", ""),
 row.get("quantity", ""),
 )


def load_books():

 tree.delete(*tree.get_children())

 rows = db.books.find()

 for row in rows:
  tree.insert("", tk.END, values=row_from_doc(row))


def search_book():

 keyword = search_var.get().strip()

 tree.delete(*tree.get_children())

 rows = db.books.find({
 "$or": [
 {"book_name": {"$regex": keyword, "$options": "i"}},
 {"author": {"$regex": keyword, "$options": "i"}},
 {"category": {"$regex": keyword, "$options": "i"}},
 {"publisher": {"$regex": keyword, "$options": "i"}},
 ]
 })

 rows = list(rows)

 if len(rows) == 0:
  messagebox.showinfo("Search", "No Record Found")

 for row in rows:
  tree.insert("", tk.END, values=row_from_doc(row))


def refresh():

 search_var.set("")
 load_books()


# ---------------- TITLE ---------------- #

title = tk.Label(
 root,
 text="Search Books",
 bg="#003366",
 fg="white",
 font=("Arial", 18, "bold"),
 pady=10
)

title.pack(fill="x")

# ---------------- SEARCH FRAME ---------------- #

frame = tk.Frame(root, bg="white")
frame.pack(pady=15)

tk.Label(
 frame,
 text="Search",
 bg="white",
 font=("Arial", 12, "bold")
).grid(row=0, column=0, padx=10)

tk.Entry(
 frame,
 textvariable=search_var,
 width=40,
 font=("Arial", 11)
).grid(row=0, column=1)

tk.Button(
 frame,
 text="Search",
 bg="green",
 fg="white",
 width=10,
 command=search_book
).grid(row=0, column=2, padx=10)

tk.Button(
 frame,
 text="Show All",
 bg="blue",
 fg="white",
 width=10,
 command=refresh
).grid(row=0, column=3)

# ---------------- TABLE ---------------- #

columns = (
 "ID",
 "Book Name",
 "Author",
 "Category",
 "Publisher",
 "Quantity"
)

tree = ttk.Treeview(
 root,
 columns=columns,
 show="headings",
 height=18
)

for col in columns:
 tree.heading(col, text=col)
 tree.column(col, width=200 if col == "ID" else 130)

tree.pack(fill="both", padx=20, pady=10, expand=True)

load_books()

root.mainloop()