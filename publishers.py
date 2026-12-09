# ==========================================
# publishers.py
# E-Library System
# Publisher
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox

from bson import ObjectId
from bson.errors import InvalidId

from database import get_connection


class PublisherWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Publisher")
        self.root.geometry("750x500")
        self.root.configure(bg="white")

        self.selected_id = None

        # ==========================================
        # VARIABLES
        # ==========================================

        self.publisher_name = tk.StringVar()
        self.search_text = tk.StringVar()

        # ==========================================
        # TITLE
        # ==========================================

        title = tk.Label(
            self.root,
            text="Publisher",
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
            text="Publisher Name",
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
            textvariable=self.publisher_name,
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
            command=self.add_publisher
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
            command=self.update_publisher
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
            command=self.delete_publisher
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
            command=self.search_publisher
        ).grid(
            row=0,
            column=1
        )

        tk.Button(
            search,
            text="Show All",
            command=self.load_publishers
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
            "Publisher Name"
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
            "Publisher Name",
            text="Publisher Name"
        )

        self.tree.column(
            "ID",
            width=220
        )

        self.tree.column(
            "Publisher Name",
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
        # LOAD PUBLISHERS
        # ==========================================

        self.load_publishers()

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
    # ADD PUBLISHER
    # ==========================================

    def add_publisher(self):

        name = self.publisher_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Publisher Name"
            )

            return

        try:

            db = get_connection()

            db.publishers.insert_one({
                "publisher_name": name
            })

            messagebox.showinfo(
                "Success",
                "Publisher Added Successfully"
            )

            self.clear_data()
            self.load_publishers()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # LOAD PUBLISHERS
    # ==========================================

    def load_publishers(self):

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.publishers.find().sort(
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
                            "publisher_name",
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
    # SELECT ROW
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

            self.publisher_name.set(
                values[1]
            )

    # ==========================================
    # UPDATE PUBLISHER
    # ==========================================

    def update_publisher(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Publisher"
            )

            return

        name = self.publisher_name.get().strip()

        if name == "":

            messagebox.showerror(
                "Error",
                "Enter Publisher Name"
            )

            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Publisher ID"
            )

            return

        try:

            db = get_connection()

            result = db.publishers.update_one(
                {
                    "_id": object_id
                },
                {
                    "$set": {
                        "publisher_name": name
                    }
                }
            )

            if result.matched_count == 0:

                messagebox.showerror(
                    "Error",
                    "Publisher not found"
                )

                return

            messagebox.showinfo(
                "Success",
                "Publisher Updated Successfully"
            )

            self.clear_data()
            self.load_publishers()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # DELETE PUBLISHER
    # ==========================================

    def delete_publisher(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Select Publisher"
            )

            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Do you want to delete this publisher?"
        )

        if not answer:
            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Publisher ID"
            )

            return

        try:

            db = get_connection()

            result = db.publishers.delete_one({
                "_id": object_id
            })

            if result.deleted_count == 0:

                messagebox.showerror(
                    "Error",
                    "Publisher not found"
                )

                return

            messagebox.showinfo(
                "Success",
                "Publisher Deleted Successfully"
            )

            self.clear_data()
            self.load_publishers()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ==========================================
    # SEARCH PUBLISHER
    # ==========================================

    def search_publisher(self):

        text = self.search_text.get().strip()

        if text == "":

            self.load_publishers()
            return

        try:

            self.tree.delete(
                *self.tree.get_children()
            )

            db = get_connection()

            rows = db.publishers.find({
                "publisher_name": {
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
                            "publisher_name",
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

        self.publisher_name.set("")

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

    app = PublisherWindow(root)

    root.mainloop()