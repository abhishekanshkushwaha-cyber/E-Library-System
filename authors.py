# ==========================================
# authors.py
# E-Library System
# Author
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox

from bson import ObjectId
from bson.errors import InvalidId

from database import get_connection


class AuthorWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Author")
        self.root.geometry("750x500")
        self.root.configure(bg="white")

        self.selected_id = None

        # ==========================================
        # VARIABLES
        # ==========================================

        self.author_name = tk.StringVar()
        self.search_text = tk.StringVar()

        # ==========================================
        # TITLE
        # ==========================================

        tk.Label(
            self.root,
            text="Author",
            bg="#003366",
            fg="white",
            font=("Arial", 18, "bold"),
            pady=10
        ).pack(fill="x")

        # ==========================================
        # FORM
        # ==========================================

        form = tk.Frame(
            self.root,
            bg="white"
        )

        form.pack(pady=15)

        tk.Label(
            form,
            text="Author Name",
            bg="white",
            font=("Arial", 12, "bold")
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        tk.Entry(
            form,
            textvariable=self.author_name,
            width=35,
            font=("Arial", 11)
        ).grid(
            row=0,
            column=1,
            padx=10
        )

        # ==========================================
        # BUTTONS
        # ==========================================

        btn = tk.Frame(
            self.root,
            bg="white"
        )

        btn.pack()

        tk.Button(
            btn,
            text="Add",
            width=12,
            bg="green",
            fg="white",
            command=self.add_author
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        tk.Button(
            btn,
            text="Update",
            width=12,
            bg="blue",
            fg="white",
            command=self.update_author
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Button(
            btn,
            text="Delete",
            width=12,
            bg="red",
            fg="white",
            command=self.delete_author
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        tk.Button(
            btn,
            text="Clear",
            width=12,
            command=self.clear_data
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        # ==========================================
        # SEARCH
        # ==========================================

        search = tk.Frame(
            self.root,
            bg="white"
        )

        search.pack(pady=10)

        tk.Entry(
            search,
            textvariable=self.search_text,
            width=30
        ).grid(
            row=0,
            column=0,
            padx=10
        )

        tk.Button(
            search,
            text="Search",
            command=self.search_author
        ).grid(
            row=0,
            column=1
        )

        tk.Button(
            search,
            text="Show All",
            command=self.load_authors
        ).grid(
            row=0,
            column=2,
            padx=10
        )

        # ==========================================
        # TABLE
        # ==========================================

        columns = ("ID", "Author Name")

        self.tree = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings",
            height=12
        )

        self.tree.heading(
            "ID",
            text="ID"
        )

        self.tree.heading(
            "Author Name",
            text="Author Name"
        )

        self.tree.column(
            "ID",
            width=220
        )

        self.tree.column(
            "Author Name",
            width=400
        )

        self.tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.tree.bind(
            "<ButtonRelease-1>",
            self.get_data
        )

        # ==========================================
        # LOAD AUTHORS
        # ==========================================

        self.load_authors()

    # ==========================================
    # HELPER - OBJECT ID
    # ==========================================

    def to_object_id(self, value):

        try:
            return ObjectId(str(value))

        except (InvalidId, TypeError):

            return None

    # ==========================================
    # ADD AUTHOR
    # ==========================================

    def add_author(self):

        name = self.author_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Author Name"
            )

            return

        try:

            db = get_connection()

            db.authors.insert_one({
                "author_name": name
            })

            messagebox.showinfo(
                "Success",
                "Author Added"
            )

            self.clear_data()
            self.load_authors()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # ==========================================
    # LOAD AUTHORS
    # ==========================================

    def load_authors(self):

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.authors.find().sort(
                "_id",
                -1
            )

            for row in rows:

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        str(row["_id"]),
                        row.get("author_name", "")
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # SELECT AUTHOR
    # ==========================================

    def get_data(self, event):

        row = self.tree.focus()

        if not row:
            return

        values = self.tree.item(
            row,
            "values"
        )

        if values:

            self.selected_id = values[0]

            self.author_name.set(
                values[1]
            )

    # ==========================================
    # UPDATE AUTHOR
    # ==========================================

    def update_author(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Author"
            )

            return

        name = self.author_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Author Name"
            )

            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Author ID"
            )

            return

        try:

            db = get_connection()

            result = db.authors.update_one(
                {
                    "_id": object_id
                },
                {
                    "$set": {
                        "author_name": name
                    }
                }
            )

            if result.modified_count > 0:

                messagebox.showinfo(
                    "Success",
                    "Author Updated"
                )

            else:

                messagebox.showwarning(
                    "Warning",
                    "No changes made"
                )

            self.clear_data()
            self.load_authors()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # ==========================================
    # DELETE AUTHOR
    # ==========================================

    def delete_author(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Author"
            )

            return

        ans = messagebox.askyesno(
            "Confirm",
            "Delete selected author?"
        )

        if not ans:
            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Author ID"
            )

            return

        try:

            db = get_connection()

            result = db.authors.delete_one({
                "_id": object_id
            })

            if result.deleted_count > 0:

                messagebox.showinfo(
                    "Success",
                    "Author Deleted"
                )

            else:

                messagebox.showwarning(
                    "Warning",
                    "Author not found"
                )

            self.clear_data()
            self.load_authors()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

    # ==========================================
    # SEARCH AUTHOR
    # ==========================================

    def search_author(self):

        text = self.search_text.get().strip()

        if text == "":

            self.load_authors()
            return

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.authors.find({
                "author_name": {
                    "$regex": text,
                    "$options": "i"
                }
            })

            for row in rows:

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        str(row["_id"]),
                        row.get("author_name", "")
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Search Error",
                str(e)
            )

    # ==========================================
    # CLEAR DATA
    # ==========================================

    def clear_data(self):

        self.selected_id = None

        self.author_name.set("")

        self.search_text.set("")

        self.tree.selection_remove(
            self.tree.selection()
        )


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AuthorWindow(root)

    root.mainloop()