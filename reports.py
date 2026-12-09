# ==========================================
# reports.py
# E-Library System
# Reports Module (Tkinter + MongoDB)
# ==========================================

import os
import sys
import csv
import tkinter as tk

from tkinter import ttk, messagebox, filedialog

import openpyxl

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
# DATABASE
# ==========================================

try:

    db = get_connection()

except Exception as e:

    messagebox.showerror(
        "Database Error",
        f"MongoDB connection failed.\n\n{e}"
    )

    sys.exit()


# ==========================================
# LOAD BOOKS
# ==========================================

def load_books():

    try:

        # Clear existing rows
        tree.delete(
            *tree.get_children()
        )

        rows = db.books.find(
            {},
            {
                "book_name": 1,
                "author": 1,
                "category": 1,
                "publisher": 1,
                "quantity": 1
            }
        )

        for row in rows:

            tree.insert(
                "",
                tk.END,
                values=(
                    str(row["_id"]),
                    row.get(
                        "book_name",
                        ""
                    ),
                    row.get(
                        "author",
                        ""
                    ),
                    row.get(
                        "category",
                        ""
                    ),
                    row.get(
                        "publisher",
                        ""
                    ),
                    row.get(
                        "quantity",
                        ""
                    )
                )
            )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Books load nahi ho pa rahi hain.\n\n{e}"
        )


# ==========================================
# EXPORT CSV
# ==========================================

def export_csv():

    file = filedialog.asksaveasfilename(
        title="Save CSV Report",
        defaultextension=".csv",
        filetypes=[
            ("CSV File", "*.csv")
        ],
        initialfile="books_report.csv"
    )

    if not file:

        return

    try:

        rows = db.books.find(
            {},
            {
                "book_name": 1,
                "author": 1,
                "category": 1,
                "publisher": 1,
                "quantity": 1
            }
        )

        with open(
            file,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as f:

            writer = csv.writer(f)

            # Header
            writer.writerow([
                "ID",
                "Book Name",
                "Author",
                "Category",
                "Publisher",
                "Quantity"
            ])

            # Data
            for row in rows:

                writer.writerow([
                    str(row["_id"]),
                    row.get(
                        "book_name",
                        ""
                    ),
                    row.get(
                        "author",
                        ""
                    ),
                    row.get(
                        "category",
                        ""
                    ),
                    row.get(
                        "publisher",
                        ""
                    ),
                    row.get(
                        "quantity",
                        ""
                    )
                ])

        messagebox.showinfo(
            "Success",
            "CSV Report Exported Successfully."
        )

    except Exception as e:

        messagebox.showerror(
            "Export Error",
            f"CSV export failed.\n\n{e}"
        )


# ==========================================
# EXPORT EXCEL
# ==========================================

def export_excel():

    file = filedialog.asksaveasfilename(
        title="Save Excel Report",
        defaultextension=".xlsx",
        filetypes=[
            ("Excel File", "*.xlsx")
        ],
        initialfile="books_report.xlsx"
    )

    if not file:

        return

    try:

        # Create workbook
        wb = openpyxl.Workbook()

        ws = wb.active

        ws.title = "Books Report"

        # Header
        ws.append([
            "ID",
            "Book Name",
            "Author",
            "Category",
            "Publisher",
            "Quantity"
        ])

        rows = db.books.find(
            {},
            {
                "book_name": 1,
                "author": 1,
                "category": 1,
                "publisher": 1,
                "quantity": 1
            }
        )

        # Add data
        for row in rows:

            ws.append([
                str(row["_id"]),
                row.get(
                    "book_name",
                    ""
                ),
                row.get(
                    "author",
                    ""
                ),
                row.get(
                    "category",
                    ""
                ),
                row.get(
                    "publisher",
                    ""
                ),
                row.get(
                    "quantity",
                    ""
                )
            ])

        # Column widths
        ws.column_dimensions["A"].width = 28
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 22
        ws.column_dimensions["D"].width = 20
        ws.column_dimensions["E"].width = 22
        ws.column_dimensions["F"].width = 12

        # Save file
        wb.save(file)

        messagebox.showinfo(
            "Success",
            "Excel Report Exported Successfully."
        )

    except Exception as e:

        messagebox.showerror(
            "Export Error",
            f"Excel export failed.\n\n{e}"
        )


# ==========================================
# MAIN WINDOW
# ==========================================

root = tk.Tk()

root.title(
    "Library Reports"
)

root.geometry(
    "950x550"
)

root.configure(
    bg="white"
)

root.resizable(
    False,
    False
)


# ==========================================
# TITLE
# ==========================================

title = tk.Label(
    root,
    text="Library Reports",
    bg="#003366",
    fg="white",
    font=("Arial", 20, "bold"),
    pady=10
)

title.pack(
    fill="x"
)


# ==========================================
# BUTTON FRAME
# ==========================================

btn_frame = tk.Frame(
    root,
    bg="white"
)

btn_frame.pack(
    pady=10
)


# ==========================================
# REFRESH BUTTON
# ==========================================

tk.Button(
    btn_frame,
    text="Refresh",
    bg="blue",
    fg="white",
    width=15,
    font=("Arial", 10, "bold"),
    command=load_books
).grid(
    row=0,
    column=0,
    padx=10
)


# ==========================================
# EXPORT CSV BUTTON
# ==========================================

tk.Button(
    btn_frame,
    text="Export CSV",
    bg="green",
    fg="white",
    width=15,
    font=("Arial", 10, "bold"),
    command=export_csv
).grid(
    row=0,
    column=1,
    padx=10
)


# ==========================================
# EXPORT EXCEL BUTTON
# ==========================================

tk.Button(
    btn_frame,
    text="Export Excel",
    bg="orange",
    fg="white",
    width=15,
    font=("Arial", 10, "bold"),
    command=export_excel
).grid(
    row=0,
    column=2,
    padx=10
)


# ==========================================
# TREEVIEW FRAME
# ==========================================

table_frame = tk.Frame(
    root,
    bg="white"
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)


# ==========================================
# TREEVIEW COLUMNS
# ==========================================

columns = (
    "ID",
    "Book Name",
    "Author",
    "Category",
    "Publisher",
    "Quantity"
)


# ==========================================
# TREEVIEW
# ==========================================

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=18
)


# ==========================================
# TREEVIEW HEADINGS
# ==========================================

for col in columns:

    tree.heading(
        col,
        text=col
    )

    if col == "ID":

        tree.column(
            col,
            width=180,
            anchor="center"
        )

    elif col == "Quantity":

        tree.column(
            col,
            width=90,
            anchor="center"
        )

    else:

        tree.column(
            col,
            width=130,
            anchor="center"
        )


# ==========================================
# VERTICAL SCROLLBAR
# ==========================================

scroll_y = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(
    yscrollcommand=scroll_y.set
)


# ==========================================
# PACK TABLE
# ==========================================

tree.pack(
    side="left",
    fill="both",
    expand=True
)

scroll_y.pack(
    side="right",
    fill="y"
)


# ==========================================
# LOAD DATA
# ==========================================

load_books()


# ==========================================
# START APPLICATION
# ==========================================

root.mainloop()