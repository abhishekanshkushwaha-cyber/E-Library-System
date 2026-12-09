# ==========================================
# books.py
# E-Library System
# Books Management
# ==========================================

import os
import sys

# Project root path
sys.path.append(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

import tkinter as tk
from tkinter import ttk, messagebox

from bson import ObjectId
from bson.errors import InvalidId

from database import get_connection


class BookWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Books")
        self.root.geometry("1200x650")
        self.root.configure(bg="#eef5fb")

        self.selected_id = None

        # ==========================================
        # VARIABLES
        # ==========================================

        self.book_name = tk.StringVar()
        self.author = tk.StringVar()
        self.category = tk.StringVar()
        self.department = tk.StringVar()
        self.publisher = tk.StringVar()
        self.isbn = tk.StringVar()
        self.quantity = tk.StringVar()
        self.available = tk.StringVar()
        self.shelf = tk.StringVar()

        # ==========================================
        # HEADER
        # ==========================================

        header = tk.Frame(
            self.root,
            bg="#003366",
            height=65
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Books",
            bg="#003366",
            fg="white",
            font=("Arial", 22, "bold")
        ).pack(pady=14)

        # ==========================================
        # MAIN FRAME
        # ==========================================

        main = tk.Frame(
            self.root,
            bg="#eef5fb"
        )

        main.place(
            x=10,
            y=80,
            width=1180,
            height=555
        )

        # ==========================================
        # LEFT FRAME
        # ==========================================

        left = tk.Frame(
            main,
            bg="white",
            bd=2,
            relief="groove"
        )

        left.place(
            x=0,
            y=0,
            width=420,
            height=550
        )

        # ==========================================
        # LEFT TITLE
        # ==========================================

        tk.Label(
            left,
            text="Book Details",
            bg="white",
            fg="#003366",
            font=("Arial", 16, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(18, 12)
        )

        # ==========================================
        # LABELS
        # ==========================================

        labels = [
            "Book Name",
            "Author",
            "Category",
            "Department",
            "Publisher",
            "ISBN",
            "Quantity",
            "Available",
            "Shelf No"
        ]

        variables = [
            self.book_name,
            self.author,
            self.category,
            self.department,
            self.publisher,
            self.isbn,
            self.quantity,
            self.available,
            self.shelf
        ]

        for i in range(len(labels)):

            tk.Label(
                left,
                text=labels[i] + ":",
                bg="white",
                fg="#111111",
                font=("Arial", 11, "bold"),
                anchor="w"
            ).grid(
                row=i + 1,
                column=0,
                padx=(20, 10),
                pady=7,
                sticky="w"
            )

            if labels[i] == "Department":

                self.department_combo = ttk.Combobox(
                    left,
                    textvariable=self.department,
                    font=("Arial", 10),
                    width=25,
                    state="readonly"
                )

                self.department_combo.grid(
                    row=i + 1,
                    column=1,
                    padx=(5, 15),
                    pady=7,
                    ipady=3
                )

                self.load_departments()

            else:

                tk.Entry(
                    left,
                    textvariable=variables[i],
                    font=("Arial", 10),
                    width=27,
                    bd=1,
                    relief="solid"
                ).grid(
                    row=i + 1,
                    column=1,
                    padx=(5, 15),
                    pady=7,
                    ipady=5
                )

        # ==========================================
        # BUTTON FRAME
        # ==========================================

        btnFrame = tk.Frame(
            left,
            bg="white"
        )

        btnFrame.grid(
            row=11,
            column=0,
            columnspan=2,
            pady=18
        )

        # ==========================================
        # ADD BUTTON
        # ==========================================

        tk.Button(
            btnFrame,
            text="✚  Add",
            width=9,
            bg="#0b8f2f",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.add_book
        ).grid(
            row=0,
            column=0,
            padx=4
        )

        # ==========================================
        # UPDATE BUTTON
        # ==========================================

        tk.Button(
            btnFrame,
            text="✎  Update",
            width=9,
            bg="#0878e8",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.update_book
        ).grid(
            row=0,
            column=1,
            padx=4
        )

        # ==========================================
        # DELETE BUTTON
        # ==========================================

        tk.Button(
            btnFrame,
            text="▣  Delete",
            width=9,
            bg="#e32626",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.delete_book
        ).grid(
            row=0,
            column=2,
            padx=4
        )

        # ==========================================
        # CLEAR BUTTON
        # ==========================================

        tk.Button(
            btnFrame,
            text="↻  Clear",
            width=9,
            bg="#6c757d",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.clear
        ).grid(
            row=0,
            column=3,
            padx=4
        )

        # ==========================================
        # RIGHT FRAME
        # ==========================================

        right = tk.Frame(
            main,
            bg="white",
            bd=2,
            relief="groove"
        )

        right.place(
            x=435,
            y=0,
            width=745,
            height=550
        )

        # ==========================================
        # TABLE TITLE
        # ==========================================

        tk.Label(
            right,
            text="Book Records",
            bg="white",
            fg="#003366",
            font=("Arial", 16, "bold")
        ).pack(
            pady=(12, 8)
        )

        # ==========================================
        # TABLE FRAME
        # ==========================================

        tableFrame = tk.Frame(
            right,
            bg="white"
        )

        tableFrame.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(0, 8)
        )

        # ==========================================
        # TABLE COLUMNS
        # ==========================================

        columns = (
            "ID",
            "Book",
            "Author",
            "Category",
            "Department",
            "Publisher",
            "ISBN",
            "Qty",
            "Available",
            "Shelf"
        )

        self.tree = ttk.Treeview(
            tableFrame,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        # ==========================================
        # TABLE STYLE
        # ==========================================

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except:
            pass

        style.configure(
            "Treeview",
            background="white",
            foreground="#111111",
            rowheight=32,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#f1f1f1",
            foreground="#111111",
            font=("Arial", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[
                ("selected", "#cfe5ff")
            ],
            foreground=[
                ("selected", "#000000")
            ]
        )

        # ==========================================
        # COLUMN WIDTHS
        # ==========================================

        widths = {
            "ID": 85,
            "Book": 105,
            "Author": 105,
            "Category": 105,
            "Department": 125,
            "Publisher": 100,
            "ISBN": 90,
            "Qty": 55,
            "Available": 75,
            "Shelf": 65
        }

        for col in columns:

            self.tree.heading(
                col,
                text=col
            )

            self.tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        # ==========================================
        # SCROLLBAR
        # ==========================================

        scrollbar = ttk.Scrollbar(
            tableFrame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # ==========================================
        # TABLE SELECTION
        # ==========================================

        self.tree.bind(
            "<ButtonRelease-1>",
            self.get_data
        )

        # ==========================================
        # LOAD BOOKS
        # ==========================================

        self.load_books()

    # ==========================================
    # OBJECT ID
    # ==========================================

    def to_object_id(self, value):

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
    # DOCUMENT TO TABLE ROW
    # ==========================================

    def doc_to_row(self, doc):

        # ID screen par CAPITAL LETTERS me
        book_id = str(
            doc["_id"]
        ).upper()

        return (
            book_id,
            doc.get("book_name", ""),
            doc.get("author", ""),
            doc.get("category", ""),
            doc.get("department", ""),
            doc.get("publisher", ""),
            doc.get("isbn", ""),
            doc.get("quantity", ""),
            doc.get("available", ""),
            doc.get("shelf", "")
        )

    # ==========================================
    # LOAD DEPARTMENTS
    # ==========================================

    def load_departments(self):

        try:

            db = get_connection()

            departments = db.departments.find(
                {},
                {"department_name": 1}
            ).sort("department_name", 1)

            department_list = [
                row.get("department_name", "")
                for row in departments
                if row.get("department_name", "").strip()
            ]

            self.department_combo["values"] = department_list

        except Exception as e:

            self.department_combo["values"] = []

            messagebox.showerror(
                "Department Error",
                "Departments load nahi ho pa rahe hain.\n\n"
                + str(e)
            )

    # ==========================================
    # LOAD BOOKS
    # ==========================================

    def load_books(self):

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.books.find()

            for row in rows:

                self.tree.insert(
                    "",
                    tk.END,
                    values=self.doc_to_row(row)
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                "Books load nahi ho pa rahi hain.\n\n"
                + str(e)
            )

    # ==========================================
    # GET SELECTED DATA
    # ==========================================

    def get_data(self, event):

        row = self.tree.focus()

        if not row:
            return

        data = self.tree.item(row)

        values = data.get(
            "values",
            ()
        )

        if values:

            self.selected_id = values[0]

            self.book_name.set(values[1])
            self.author.set(values[2])
            self.category.set(values[3])
            self.department.set(values[4])
            self.publisher.set(values[5])
            self.isbn.set(values[6])
            self.quantity.set(values[7])
            self.available.set(values[8])
            self.shelf.set(values[9])

    # ==========================================
    # ADD BOOK
    # ==========================================

    def add_book(self):

        book_name = self.book_name.get().strip()

        if book_name == "":

            messagebox.showerror(
                "Error",
                "Book Name is required!"
            )

            return

        try:

            db = get_connection()

            db.books.insert_one({

                "book_name":
                    book_name,

                "author":
                    self.author.get().strip(),

                "category":
                    self.category.get().strip(),

                "department":
                    self.department.get().strip(),

                "publisher":
                    self.publisher.get().strip(),

                "isbn":
                    self.isbn.get().strip(),

                "quantity":
                    self.quantity.get().strip(),

                "available":
                    self.available.get().strip(),

                "shelf":
                    self.shelf.get().strip()
            })

            messagebox.showinfo(
                "Success",
                "Book Added Successfully!"
            )

            self.clear()
            self.load_books()

        except Exception as e:

            messagebox.showerror(
                "Error",
                "Error due to:\n"
                + str(e)
            )

    # ==========================================
    # UPDATE BOOK
    # ==========================================

    def update_book(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Please select a book from the table to update!"
            )

            return

        book_id = self.to_object_id(
            self.selected_id
        )

        if book_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Book ID!"
            )

            return

        book_name = self.book_name.get().strip()

        if book_name == "":

            messagebox.showerror(
                "Error",
                "Book Name is required!"
            )

            return

        try:

            db = get_connection()

            result = db.books.update_one(
                {
                    "_id": book_id
                },
                {
                    "$set": {

                        "book_name":
                            book_name,

                        "author":
                            self.author.get().strip(),

                        "category":
                            self.category.get().strip(),

                        "department":
                            self.department.get().strip(),

                        "publisher":
                            self.publisher.get().strip(),

                        "isbn":
                            self.isbn.get().strip(),

                        "quantity":
                            self.quantity.get().strip(),

                        "available":
                            self.available.get().strip(),

                        "shelf":
                            self.shelf.get().strip()
                    }
                }
            )

            if result.matched_count == 0:

                messagebox.showerror(
                    "Error",
                    "Book not found!"
                )

                return

            messagebox.showinfo(
                "Success",
                "Book Updated Successfully!"
            )

            self.clear()
            self.load_books()

        except Exception as e:

            messagebox.showerror(
                "Error",
                "Error due to:\n"
                + str(e)
            )

    # ==========================================
    # DELETE BOOK
    # ==========================================

    def delete_book(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Please select a book from the table to delete!"
            )

            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Do you really want to delete this book?"
        )

        if not confirm:
            return

        book_id = self.to_object_id(
            self.selected_id
        )

        if book_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Book ID!"
            )

            return

        try:

            db = get_connection()

            result = db.books.delete_one(
                {
                    "_id": book_id
                }
            )

            if result.deleted_count == 0:

                messagebox.showerror(
                    "Error",
                    "Book not found!"
                )

                return

            messagebox.showinfo(
                "Success",
                "Book Deleted Successfully!"
            )

            self.clear()
            self.load_books()

        except Exception as e:

            messagebox.showerror(
                "Error",
                "Error due to:\n"
                + str(e)
            )

    # ==========================================
    # CLEAR
    # ==========================================

    def clear(self):

        self.book_name.set("")
        self.author.set("")
        self.category.set("")
        self.department.set("")
        self.publisher.set("")
        self.isbn.set("")
        self.quantity.set("")
        self.available.set("")
        self.shelf.set("")

        self.selected_id = None

        selected = self.tree.selection()

        if selected:

            self.tree.selection_remove(
                selected
            )


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    BookWindow(root)

    root.mainloop()