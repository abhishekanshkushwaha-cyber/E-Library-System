# ==========================================
# categories.py
# E-Library System
# Category
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox

from bson import ObjectId
from bson.errors import InvalidId

from database import get_connection


class CategoryWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Category")
        self.root.geometry("750x500")
        self.root.configure(bg="white")

        self.selected_id = None

        # ==========================================
        # VARIABLES
        # ==========================================

        self.category_name = tk.StringVar()
        self.search_text = tk.StringVar()

        # ==========================================
        # TITLE
        # ==========================================

        title = tk.Label(
            self.root,
            text="Category",
            font=("Arial", 18, "bold"),
            bg="#003366",
            fg="white",
            pady=10
        )

        title.pack(fill="x")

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
            text="Category Name",
            font=("Arial", 12, "bold"),
            bg="white"
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        tk.Entry(
            form,
            textvariable=self.category_name,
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
            command=self.add_category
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
            command=self.update_category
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
            command=self.delete_category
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

        search_frame = tk.Frame(
            self.root,
            bg="white"
        )

        search_frame.pack(pady=15)

        tk.Entry(
            search_frame,
            textvariable=self.search_text,
            width=30
        ).grid(
            row=0,
            column=0,
            padx=10
        )

        tk.Button(
            search_frame,
            text="Search",
            command=self.search_category
        ).grid(
            row=0,
            column=1
        )

        tk.Button(
            search_frame,
            text="Show All",
            command=self.load_categories
        ).grid(
            row=0,
            column=2,
            padx=10
        )

        # ==========================================
        # TABLE
        # ==========================================

        columns = (
            "ID",
            "Category Name"
        )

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
            "Category Name",
            text="Category Name"
        )

        self.tree.column(
            "ID",
            width=220
        )

        self.tree.column(
            "Category Name",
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
        # LOAD DATA
        # ==========================================

        self.load_categories()

    # ==========================================
    # HELPER - OBJECT ID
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
    # ADD CATEGORY
    # ==========================================

    def add_category(self):

        name = self.category_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Category Name"
            )

            return

        try:

            db = get_connection()

            db.categories.insert_one({
                "category_name": name
            })

            messagebox.showinfo(
                "Success",
                "Category Added Successfully"
            )

            self.clear_data()
            self.load_categories()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # LOAD CATEGORIES
    # ==========================================

    def load_categories(self):

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.categories.find().sort(
                "_id",
                -1
            )

            for row in rows:

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        str(row["_id"]),
                        row.get(
                            "category_name",
                            ""
                        )
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # SELECT DATA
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

            self.category_name.set(
                values[1]
            )

    # ==========================================
    # UPDATE CATEGORY
    # ==========================================

    def update_category(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Category"
            )

            return

        name = self.category_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Category Name"
            )

            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Category ID"
            )

            return

        try:

            db = get_connection()

            result = db.categories.update_one(
                {
                    "_id": object_id
                },
                {
                    "$set": {
                        "category_name": name
                    }
                }
            )

            if result.matched_count == 0:

                messagebox.showerror(
                    "Error",
                    "Category not found"
                )

                return

            messagebox.showinfo(
                "Success",
                "Category Updated"
            )

            self.clear_data()
            self.load_categories()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # DELETE CATEGORY
    # ==========================================

    def delete_category(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Category"
            )

            return

        answer = messagebox.askyesno(
            "Confirm",
            "Delete Selected Category?"
        )

        if not answer:
            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Category ID"
            )

            return

        try:

            db = get_connection()

            result = db.categories.delete_one({
                "_id": object_id
            })

            if result.deleted_count == 0:

                messagebox.showerror(
                    "Error",
                    "Category not found"
                )

                return

            messagebox.showinfo(
                "Success",
                "Category Deleted"
            )

            self.clear_data()
            self.load_categories()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # SEARCH CATEGORY
    # ==========================================

    def search_category(self):

        text = self.search_text.get().strip()

        if text == "":

            self.load_categories()
            return

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.categories.find({
                "category_name": {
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
                        row.get(
                            "category_name",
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
    # CLEAR DATA
    # ==========================================

    def clear_data(self):

        self.selected_id = None

        self.category_name.set("")

        self.search_text.set("")

        selected = self.tree.selection()

        if selected:

            self.tree.selection_remove(
                selected
            )


# ==========================================
# RUN FILE
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = CategoryWindow(root)

    root.mainloop()