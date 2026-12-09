# ============================================================
# fine.py
# E-Library System
# Student-wise Fine Management
# MongoDB Version
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date

from database import get_connection


# ============================================================
# SETTINGS
# ============================================================

FINE_PER_DAY = 2


# ============================================================
# FINE MANAGEMENT
# ============================================================

class FineManagement:

    def __init__(self, parent):

        self.parent = parent
        self.selected_record = None
        self.current_student = None

        # ---------------- MongoDB ----------------
        try:
            self.db = get_connection()
            self.issue_collection = self.db["issue_records"]
            self.student_collection = self.db["students"]
            self.book_collection = self.db["books"]
        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"MongoDB connection failed:\n\n{e}"
            )
            return

        # ---------------- Variables ----------------
        self.search_var = tk.StringVar()

        # ---------------- Main frame ----------------
        self.frame = tk.Frame(
            parent,
            bg="#eef5fb"
        )
        self.frame.pack(fill="both", expand=True)

        self.create_ui()
        self.refresh_data()


    # ========================================================
    # UI
    # ========================================================

    def create_ui(self):

        # ---------------- Title ----------------

        title_frame = tk.Frame(
            self.frame,
            bg="#eef5fb"
        )
        title_frame.pack(
            fill="x",
            padx=25,
            pady=(18, 8)
        )

        tk.Label(
            title_frame,
            text="💰 Fine Management",
            font=("Segoe UI", 25, "bold"),
            bg="#eef5fb",
            fg="#073b6b"
        ).pack()


        # ---------------- Search ----------------

        search_frame = tk.Frame(
            self.frame,
            bg="#eef5fb"
        )
        search_frame.pack(
            fill="x",
            padx=25,
            pady=8
        )

        tk.Label(
            search_frame,
            text="Student Name / Mobile:",
            font=("Segoe UI", 11, "bold"),
            bg="#eef5fb",
            fg="#333333"
        ).pack(
            side="left",
            padx=(0, 8)
        )

        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=("Segoe UI", 11),
            width=32
        )
        self.search_entry.pack(
            side="left",
            ipady=6
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_student()
        )

        tk.Button(
            search_frame,
            text="🔎 Search",
            command=self.search_student,
            bg="#1976d2",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=7,
            cursor="hand2"
        ).pack(
            side="left",
            padx=8
        )

        tk.Button(
            search_frame,
            text="🔄 Refresh",
            command=self.refresh_data,
            bg="#607d8b",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=7,
            cursor="hand2"
        ).pack(side="left")


        # ---------------- Summary Cards ----------------

        cards_frame = tk.Frame(
            self.frame,
            bg="#eef5fb"
        )
        cards_frame.pack(
            fill="x",
            padx=25,
            pady=8
        )

        card1, self.total_fine_label = self.create_card(
            cards_frame,
            "Total Fine",
            "₹0.00"
        )

        card2, self.paid_fine_label = self.create_card(
            cards_frame,
            "Fine Paid",
            "₹0.00"
        )

        card3, self.pending_fine_label = self.create_card(
            cards_frame,
            "Pending Fine",
            "₹0.00"
        )

        card1.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 5)
        )

        card2.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        card3.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(5, 0)
        )


        # ---------------- Student information ----------------

        self.student_info_frame = tk.Frame(
            self.frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        self.student_info_frame.pack(
            fill="x",
            padx=25,
            pady=8
        )

        self.student_name_label = tk.Label(
            self.student_info_frame,
            text="Student: Search a student to view books and fine details",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#073b6b"
        )

        self.student_name_label.pack(
            anchor="w",
            padx=15,
            pady=12
        )


        # ---------------- Table ----------------

        self.table_frame = tk.Frame(
            self.frame,
            bg="#eef5fb"
        )

        self.table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 8)
        )

        # Keep table hidden until student is searched.
        self.table_frame.pack_forget()


        columns = (
            "id",
            "student",
            "book",
            "author",
            "category",
            "issue_date",
            "due_date",
            "return_date",
            "status",
            "days_late",
            "fine",
            "paid",
            "pending"
        )


        # ====================================================
        # TABLE STYLE
        # ====================================================

        style = ttk.Style()

        # Use clam theme because it gives better control
        # over borders and table appearance.
        try:
            style.theme_use("clam")
        except Exception:
            pass


        # Main table style
        style.configure(
            "Fine.Treeview",
            background="white",
            foreground="#222222",
            fieldbackground="white",
            font=("Segoe UI", 10),
            rowheight=28,
            borderwidth=1,
            relief="solid"
        )


        # Selected row
        style.map(
            "Fine.Treeview",
            background=[
                ("selected", "#dbeafe")
            ],
            foreground=[
                ("selected", "#000000")
            ]
        )


        # Table heading
        style.configure(
            "Fine.Treeview.Heading",
            background="#e8eef5",
            foreground="#222222",
            font=("Segoe UI", 10, "bold"),
            relief="solid",
            borderwidth=1,
            padding=(5, 6)
        )


        self.tree = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="Fine.Treeview"
        )


        headings = {
            "id": "ID",
            "student": "Student",
            "book": "Book",
            "author": "Author",
            "category": "Category",
            "issue_date": "Issue Date",
            "due_date": "Due Date",
            "return_date": "Return Date",
            "status": "Status",
            "days_late": "Days Late",
            "fine": "Fine",
            "paid": "Paid",
            "pending": "Pending"
        }


        widths = {
            "id": 110,
            "student": 130,
            "book": 190,
            "author": 150,
            "category": 130,
            "issue_date": 105,
            "due_date": 105,
            "return_date": 110,
            "status": 90,
            "days_late": 80,
            "fine": 90,
            "paid": 90,
            "pending": 95
        }


        for col in columns:

            self.tree.heading(
                col,
                text=headings[col]
            )

            self.tree.column(
                col,
                width=widths[col],
                anchor="center",
                minwidth=60,
                stretch=False
            )


        # ---------------- Row colors ----------------

        self.tree.tag_configure(
            "evenrow",
            background="#ffffff",
            foreground="#222222"
        )

        self.tree.tag_configure(
            "oddrow",
            background="#f7f9fc",
            foreground="#222222"
        )


        # ---------------- Scrollbars ----------------

        scroll_y = ttk.Scrollbar(
            self.table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        scroll_x = ttk.Scrollbar(
            self.table_frame,
            orient="horizontal",
            command=self.tree.xview
        )


        self.tree.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )


        self.tree.pack(
            side="left",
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


        self.tree.bind(
            "<<TreeviewSelect>>",
            self.on_record_select
        )


        # ---------------- Buttons ----------------

        button_frame = tk.Frame(
            self.frame,
            bg="#eef5fb"
        )

        button_frame.pack(
            fill="x",
            padx=25,
            pady=(0, 12)
        )


        self.manage_student_button = tk.Button(
            button_frame,
            text="👤 Student Fine Manage",
            command=self.manage_student_fine,
            bg="#6a1b9a",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=8,
            cursor="hand2",
            state="disabled"
        )

        self.manage_student_button.pack(
            side="left",
            padx=(0, 8)
        )


        tk.Button(
            button_frame,
            text="➖ Reduce Fine",
            command=self.reduce_fine,
            bg="#f57c00",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(
            side="left",
            padx=(0, 8)
        )


        tk.Button(
            button_frame,
            text="☑ Mark Paid",
            command=self.mark_paid,
            bg="#388e3c",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(
            side="left",
            padx=8
        )


        tk.Button(
            button_frame,
            text="🔄 Refresh",
            command=self.refresh_data,
            bg="#607d8b",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(
            side="left",
            padx=8
        )


    # ========================================================
    # CARD
    # ========================================================

    def create_card(self, parent, title, value):

        card = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief="solid",
            height=95
        )

        card.pack_propagate(False)


        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#555555"
        ).pack(
            pady=(12, 2)
        )


        value_label = tk.Label(
            card,
            text=value,
            font=("Segoe UI", 20, "bold"),
            bg="white",
            fg="#073b6b"
        )

        value_label.pack()


        return card, value_label


    # ========================================================
    # HELPERS
    # ========================================================

    def get_value(self, document, *keys):

        if not document:
            return ""

        for key in keys:

            if key in document and document.get(key) is not None:
                return document.get(key)

        return ""


    def normalize(self, value):

        if value is None:
            return ""

        return str(value).strip().lower()


    def convert_date(self, value):

        if value is None or value == "":
            return None


        if isinstance(value, datetime):
            return value


        if isinstance(value, date):

            return datetime.combine(
                value,
                datetime.min.time()
            )


        if isinstance(value, str):

            formats = (
                "%Y-%m-%d",
                "%d-%m-%Y",
                "%d/%m/%Y",
                "%Y/%m/%d",
                "%Y-%m-%d %H:%M:%S",
                "%d-%m-%Y %H:%M:%S",
                "%d/%m/%Y %H:%M:%S"
            )


            for fmt in formats:

                try:

                    return datetime.strptime(
                        value.strip(),
                        fmt
                    )

                except ValueError:
                    continue


        return None


    def format_date(self, value):

        dt = self.convert_date(value)

        if dt:
            return dt.strftime("%d-%m-%Y")

        return "-"


    def id_text(self, value):

        if value is None:
            return ""

        return str(value)


    # ========================================================
    # STUDENT HELPERS
    # ========================================================

    def student_name(self, student):

        return (
            self.get_value(
                student,
                "name",
                "student_name",
                "studentName",
                "full_name"
            )
            or "Unknown Student"
        )


    def student_mobile(self, student):

        return self.get_value(
            student,
            "mobile",
            "phone",
            "contact",
            "mobile_number"
        )


    def find_student(self, text):

        text = text.strip()

        if not text:
            return None


        # First MongoDB regex search
        try:

            student = self.student_collection.find_one(
                {
                    "$or": [
                        {
                            "name": {
                                "$regex": text,
                                "$options": "i"
                            }
                        },
                        {
                            "student_name": {
                                "$regex": text,
                                "$options": "i"
                            }
                        },
                        {
                            "studentName": {
                                "$regex": text,
                                "$options": "i"
                            }
                        },
                        {
                            "mobile": {
                                "$regex": text,
                                "$options": "i"
                            }
                        },
                        {
                            "phone": {
                                "$regex": text,
                                "$options": "i"
                            }
                        }
                    ]
                }
            )


            if student:
                return student


        except Exception:
            pass


        # Fallback search
        try:

            for student in self.student_collection.find():

                name = self.normalize(
                    self.student_name(student)
                )

                mobile = self.normalize(
                    self.student_mobile(student)
                )


                if (
                    self.normalize(text) in name
                    or self.normalize(text) in mobile
                ):
                    return student


        except Exception:
            pass


        return None


    # ========================================================
    # BOOK HELPERS
    # ========================================================

    def get_book(self, record):

        book_id = self.get_value(
            record,
            "book_id",
            "bookId",
            "bookID"
        )


        if book_id not in ("", None):

            try:

                book = self.book_collection.find_one(
                    {"_id": book_id}
                )

                if book:
                    return book

            except Exception:
                pass


            try:

                from bson.objectid import ObjectId

                if isinstance(book_id, str):

                    book = self.book_collection.find_one(
                        {
                            "_id": ObjectId(book_id)
                        }
                    )

                    if book:
                        return book

            except Exception:
                pass


            try:

                book = self.book_collection.find_one(
                    {
                        "book_id": book_id
                    }
                )

                if book:
                    return book

            except Exception:
                pass


        book_name = self.get_value(
            record,
            "book_name",
            "bookName",
            "title"
        )


        if book_name:

            try:

                book = self.book_collection.find_one(
                    {
                        "$or": [
                            {
                                "book_name": book_name
                            },
                            {
                                "title": book_name
                            },
                            {
                                "name": book_name
                            }
                        ]
                    }
                )

                if book:
                    return book

            except Exception:
                pass


        return {}


    def get_book_name(self, record):

        book = self.get_book(record)


        name = self.get_value(
            book,
            "book_name",
            "title",
            "name"
        )


        if name:
            return name


        return (
            self.get_value(
                record,
                "book_name",
                "bookName",
                "title",
                "book"
            )
            or "Unknown Book"
        )


    def get_author(self, record):

        book = self.get_book(record)


        return (
            self.get_value(
                book,
                "author",
                "author_name",
                "authorName"
            )
            or self.get_value(
                record,
                "author",
                "author_name"
            )
            or "-"
        )


    def get_category(self, record):

        book = self.get_book(record)


        return (
            self.get_value(
                book,
                "category",
                "category_name",
                "categoryName"
            )
            or self.get_value(
                record,
                "category",
                "category_name"
            )
            or "-"
        )


    # ========================================================
    # RECORD -> STUDENT MATCHING
    # ========================================================

    def record_matches_student(self, record, student):

        if not student:
            return False


        student_ids = []


        for key in (
            "_id",
            "student_id",
            "studentId",
            "id"
        ):

            value = student.get(key)

            if value not in ("", None):
                student_ids.append(value)


        record_ids = []


        for key in (
            "student_id",
            "studentId",
            "studentID",
            "student"
        ):

            value = record.get(key)

            if value not in ("", None):
                record_ids.append(value)


        for sid in student_ids:

            for rid in record_ids:

                if str(sid) == str(rid):
                    return True


        student_name = self.normalize(
            self.student_name(student)
        )


        for key in (
            "student_name",
            "studentName",
            "name"
        ):

            value = record.get(key)

            if value not in ("", None):

                if self.normalize(value) == student_name:
                    return True


        if record.get("student") not in ("", None):

            if self.normalize(
                record.get("student")
            ) == student_name:

                return True


        return False


    # ========================================================
    # DATE / FINE CALCULATION
    # ========================================================

    def days_late(self, record):

        due_value = self.get_value(
            record,
            "due_date",
            "dueDate",
            "return_due_date"
        )


        due_date = self.convert_date(
            due_value
        )


        if not due_date:
            return 0


        return_value = self.get_value(
            record,
            "return_date",
            "returnDate"
        )


        return_date = self.convert_date(
            return_value
        )


        if return_date:
            end_date = return_date
        else:
            end_date = datetime.now()


        days = (
            end_date.date()
            - due_date.date()
        ).days


        return max(days, 0)


    def original_fine(self, record):

        stored = self.get_value(
            record,
            "original_fine",
            "calculated_fine"
        )


        try:

            if stored not in ("", None):

                stored = float(stored)

                if stored > 0:
                    return stored

        except Exception:
            pass


        return self.days_late(
            record
        ) * FINE_PER_DAY


    def reduction(self, record):

        value = self.get_value(
            record,
            "fine_reduction",
            "fine_adjustment",
            "discount",
            "fine_discount"
        )


        try:
            return max(
                float(value or 0),
                0
            )

        except Exception:
            return 0


    def paid(self, record):

        value = self.get_value(
            record,
            "fine_paid",
            "paid_fine",
            "paid"
        )


        try:

            return max(
                float(value or 0),
                0
            )

        except Exception:
            return 0


    def fine_data(self, record):

        days = self.days_late(record)

        original = self.original_fine(record)

        reduction = self.reduction(record)

        paid = self.paid(record)


        adjusted = max(
            original - reduction,
            0
        )


        pending = max(
            adjusted - paid,
            0
        )


        return {
            "days": days,
            "original": original,
            "reduction": reduction,
            "adjusted": adjusted,
            "paid": paid,
            "pending": pending
        }


    # ========================================================
    # REFRESH
    # ========================================================

    def refresh_data(self):

        self.search_var.set("")

        self.current_student = None

        self.selected_record = None


        self.student_name_label.config(
            text="Student: Search a student to view books and fine details"
        )


        self.total_fine_label.config(
            text="₹0.00"
        )

        self.paid_fine_label.config(
            text="₹0.00"
        )

        self.pending_fine_label.config(
            text="₹0.00"
        )


        if hasattr(
            self,
            "manage_student_button"
        ):

            self.manage_student_button.config(
                state="disabled"
            )


        if hasattr(
            self,
            "table_frame"
        ):

            self.table_frame.pack_forget()


        for item in self.tree.get_children():

            self.tree.delete(item)


    # ========================================================
    # SEARCH STUDENT
    # ========================================================

    def search_student(self):

        text = self.search_var.get().strip()


        if not text:

            messagebox.showwarning(
                "Search",
                "Please enter Student Name or Mobile."
            )

            return


        student = self.find_student(
            text
        )


        if not student:

            messagebox.showinfo(
                "Student Not Found",
                "Student not found.\n\n"
                "Please enter a correct Student Name or Mobile number."
            )

            return


        self.current_student = student

        self.selected_record = None


        self.student_name_label.config(
            text=f"Student: {self.student_name(student)}"
        )


        if hasattr(
            self,
            "manage_student_button"
        ):

            self.manage_student_button.config(
                state="normal"
            )


        self.load_records(
            student
        )


    # ========================================================
    # LOAD ALL RECORDS
    # ========================================================

    def load_records(self, student=None):

        if student is None:

            if hasattr(
                self,
                "table_frame"
            ):

                self.table_frame.pack_forget()

            return


        if hasattr(
            self,
            "table_frame"
        ):

            self.table_frame.pack(
                fill="both",
                expand=True,
                padx=25,
                pady=(5, 8)
            )


        for item in self.tree.get_children():

            self.tree.delete(item)


        self.selected_record = None


        total_fine = 0

        total_paid = 0

        total_pending = 0

        displayed = 0


        try:

            records = list(
                self.issue_collection.find().sort(
                    "_id",
                    -1
                )
            )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                f"Unable to load issue records:\n\n{e}"
            )

            return


        if student is not None:

            records = [
                record
                for record in records
                if self.record_matches_student(
                    record,
                    student
                )
            ]


        for record in records:

            data = self.fine_data(
                record
            )


            student_name = (
                self.student_name(student)
                if student is not None
                else self.get_record_student_name(
                    record
                )
            )


            book_name = self.get_book_name(
                record
            )

            author = self.get_author(
                record
            )

            category = self.get_category(
                record
            )


            issue_date = self.format_date(
                self.get_value(
                    record,
                    "issue_date",
                    "issueDate",
                    "issued_date"
                )
            )


            due_date = self.format_date(
                self.get_value(
                    record,
                    "due_date",
                    "dueDate",
                    "return_due_date"
                )
            )


            return_date = self.format_date(
                self.get_value(
                    record,
                    "return_date",
                    "returnDate"
                )
            )


            status = (
                self.get_value(
                    record,
                    "status"
                )
                or "Issued"
            )


            values = (
                self.id_text(
                    record.get("_id", "")
                ),
                student_name,
                book_name,
                author,
                category,
                issue_date,
                due_date,
                return_date,
                status,
                data["days"],
                f"₹{data['adjusted']:.2f}",
                f"₹{data['paid']:.2f}",
                f"₹{data['pending']:.2f}"
            )


            # ------------------------------------------------
            # Insert row with table style
            # ------------------------------------------------

            item_id = self.tree.insert(
                "",
                "end",
                values=values,
                tags=(
                    "evenrow"
                    if displayed % 2 == 0
                    else "oddrow",
                )
            )


            displayed += 1


            total_fine += data["adjusted"]

            total_paid += data["paid"]

            total_pending += data["pending"]


        # ---------------- Cards ----------------

        self.total_fine_label.config(
            text=f"₹{total_fine:.2f}"
        )


        self.paid_fine_label.config(
            text=f"₹{total_paid:.2f}"
        )


        self.pending_fine_label.config(
            text=f"₹{total_pending:.2f}"
        )


        # ---------------- Empty result ----------------

        if displayed == 0:

            if student is not None:

                message = (
                    "No books / issue records found "
                    "for this student."
                )

            else:

                message = "No issue records found."


            self.tree.insert(
                "",
                "end",
                values=(
                    "",
                    message,
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    "",
                    ""
                ),
                tags=("evenrow",)
            )


    # ========================================================
    # RECORD STUDENT NAME
    # ========================================================

    def get_record_student_name(self, record):

        name = self.get_value(
            record,
            "student_name",
            "studentName"
        )


        if name:
            return name


        student_value = record.get(
            "student"
        )


        if student_value:
            return str(student_value)


        student_id = self.get_value(
            record,
            "student_id",
            "studentId"
        )


        if student_id:

            try:

                student = self.student_collection.find_one(
                    {
                        "_id": student_id
                    }
                )


                if student:
                    return self.student_name(
                        student
                    )

            except Exception:
                pass


        return "Unknown Student"


    # ========================================================
    # SELECT RECORD
    # ========================================================

    def on_record_select(self, event=None):

        selection = self.tree.selection()


        if not selection:

            self.selected_record = None

            return


        item = selection[0]


        values = self.tree.item(
            item,
            "values"
        )


        if not values:

            self.selected_record = None

            return


        record_id = values[0]


        if not record_id:

            self.selected_record = None

            return


        try:

            from bson.objectid import ObjectId

            record = self.issue_collection.find_one(
                {
                    "_id": ObjectId(record_id)
                }
            )


            self.selected_record = record


        except Exception:

            try:

                self.selected_record = (
                    self.issue_collection.find_one(
                        {
                            "_id": record_id
                        }
                    )
                )

            except Exception:

                self.selected_record = None


    # ========================================================
    # STUDENT FINE MANAGEMENT
    # ========================================================

    def manage_student_fine(self):

        if not self.current_student:

            messagebox.showwarning(
                "Student Search",
                "Please search for a student first."
            )

            return


        try:

            records = [
                record
                for record in self.issue_collection.find()
                if self.record_matches_student(
                    record,
                    self.current_student
                )
            ]

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                f"Unable to load student records:\n\n{e}"
            )

            return


        total = 0.0

        paid = 0.0

        pending = 0.0


        for record in records:

            data = self.fine_data(
                record
            )

            total += data["adjusted"]

            paid += data["paid"]

            pending += data["pending"]


        win = tk.Toplevel(
            self.parent
        )

        win.title(
            "Student Fine Management"
        )

        win.geometry(
            "520x470"
        )

        win.resizable(
            False,
            False
        )

        win.configure(
            bg="#eef5fb"
        )

        win.transient(
            self.parent
        )

        win.grab_set()


        tk.Label(
            win,
            text="👤 Student Fine Management",
            font=("Segoe UI", 18, "bold"),
            bg="#eef5fb",
            fg="#073b6b"
        ).pack(
            pady=(18, 5)
        )


        tk.Label(
            win,
            text=f"Student: {self.student_name(self.current_student)}",
            font=("Segoe UI", 12, "bold"),
            bg="#eef5fb",
            fg="#333333"
        ).pack(
            pady=5
        )


        summary = tk.Frame(
            win,
            bg="white",
            bd=1,
            relief="solid"
        )

        summary.pack(
            fill="x",
            padx=25,
            pady=12
        )


        tk.Label(
            summary,
            text=f"Total Fine: ₹{total:.2f}",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#073b6b"
        ).pack(
            pady=(12, 4)
        )


        tk.Label(
            summary,
            text=f"Paid: ₹{paid:.2f}",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#388e3c"
        ).pack(
            pady=4
        )


        tk.Label(
            summary,
            text=f"Pending: ₹{pending:.2f}",
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg="#d32f2f"
        ).pack(
            pady=(4, 12)
        )


        # ---------------- Student-level reduction ----------------

        def reduce_student_fine():

            if pending <= 0:

                messagebox.showinfo(
                    "No Pending Fine",
                    "This student has no pending fine.",
                    parent=win
                )

                return


            amount = simpledialog.askfloat(
                "Reduce Student Fine",
                f"The student's total pending fine is ₹{pending:.2f}.\nHow much fine would you like to reduce?",
                minvalue=0.01,
                maxvalue=pending,
                parent=win
            )


            if amount is None:
                return


            remaining_reduce = float(
                amount
            )


            for record in records:

                if remaining_reduce <= 0:
                    break


                data = self.fine_data(
                    record
                )


                record_pending = data["pending"]


                if record_pending <= 0:
                    continue


                reduce_amount = min(
                    remaining_reduce,
                    record_pending
                )


                new_reduction = (
                    data["reduction"]
                    + reduce_amount
                )


                new_adjusted = max(
                    data["original"]
                    - new_reduction,
                    0
                )


                new_pending = max(
                    new_adjusted
                    - data["paid"],
                    0
                )


                try:

                    self.issue_collection.update_one(
                        {
                            "_id": record["_id"]
                        },
                        {
                            "$set": {
                                "original_fine":
                                    data["original"],

                                "fine_reduction":
                                    new_reduction,

                                "fine_adjustment":
                                    new_reduction,

                                "fine":
                                    new_pending,

                                "fine_remaining":
                                    new_pending,

                                "fine_status":
                                    (
                                        "Paid"
                                        if new_pending <= 0
                                        else "Pending"
                                    ),

                                "fine_updated_at":
                                    datetime.now(),

                                "fine_reason":
                                    "Student-level fine reduction"
                            }
                        }
                    )

                except Exception as e:

                    messagebox.showerror(
                        "Database Error",
                        f"Fine update failed:\n\n{e}",
                        parent=win
                    )

                    return


                remaining_reduce -= reduce_amount


            messagebox.showinfo(
                "Success",
                f"₹{amount:.2f} has been reduced from the student fine.",
                parent=win
            )


            win.destroy()

            self.load_records(
                self.current_student
            )

            self.manage_student_fine()


        # ---------------- Mark all paid ----------------

        def mark_all_paid():

            if pending <= 0:

                messagebox.showinfo(
                    "Already Paid",
                    "This student has no pending fine.",
                    parent=win
                )

                return


            confirm = messagebox.askyesno(
                "Confirm Payment",
                f"Student: {self.student_name(self.current_student)}\n\nPending Fine: ₹{pending:.2f}\n\nDo you want to mark the entire pending fine as Paid?",
                parent=win
            )


            if not confirm:
                return


            try:

                for record in records:

                    data = self.fine_data(
                        record
                    )


                    if data["pending"] <= 0:
                        continue


                    new_paid = (
                        data["paid"]
                        + data["pending"]
                    )


                    self.issue_collection.update_one(
                        {
                            "_id": record["_id"]
                        },
                        {
                            "$set": {
                                "original_fine":
                                    data["original"],

                                "fine_reduction":
                                    data["reduction"],

                                "fine_adjustment":
                                    data["reduction"],

                                "fine_paid":
                                    new_paid,

                                "paid_fine":
                                    new_paid,

                                "fine":
                                    0,

                                "fine_remaining":
                                    0,

                                "fine_status":
                                    "Paid",

                                "fine_paid_at":
                                    datetime.now()
                            }
                        }
                    )


                messagebox.showinfo(
                    "Payment Successful",
                    f"The entire student fine of ₹{pending:.2f} has been marked as Paid.",
                    parent=win
                )


                win.destroy()

                self.load_records(
                    self.current_student
                )


            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    f"Payment update failed:\n\n{e}",
                    parent=win
                )


        # ---------------- Buttons ----------------

        tk.Button(
            win,
            text="➖ Reduce Student Fine",
            command=reduce_student_fine,
            bg="#f57c00",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2"
        ).pack(
            pady=(12, 7)
        )


        tk.Button(
            win,
            text="☑ Mark All Fine Paid",
            command=mark_all_paid,
            bg="#388e3c",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2"
        ).pack(
            pady=7
        )


        tk.Button(
            win,
            text="Close",
            command=win.destroy,
            bg="#607d8b",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=25,
            pady=7,
            cursor="hand2"
        ).pack(
            pady=12
        )


    # ========================================================
    # REDUCE FINE
    # ========================================================

    def reduce_fine(self):

        if not self.selected_record:

            messagebox.showwarning(
                "Select Record",
                "Please select a book record from the table first."
            )

            return


        data = self.fine_data(
            self.selected_record
        )


        pending = data["pending"]


        if pending <= 0:

            messagebox.showinfo(
                "No Pending Fine",
                "This book has no pending fine."
            )

            return


        window = tk.Toplevel(
            self.parent
        )

        window.title(
            "Reduce Fine"
        )

        window.geometry(
            "430x330"
        )

        window.resizable(
            False,
            False
        )

        window.configure(
            bg="#eef5fb"
        )

        window.transient(
            self.parent
        )

        window.grab_set()


        tk.Label(
            window,
            text="➖ Reduce Fine",
            font=("Segoe UI", 18, "bold"),
            bg="#eef5fb",
            fg="#073b6b"
        ).pack(
            pady=15
        )


        tk.Label(
            window,
            text=f"Student: {self.get_record_student_name(self.selected_record)}",
            font=("Segoe UI", 11, "bold"),
            bg="#eef5fb"
        ).pack(
            pady=3
        )


        tk.Label(
            window,
            text=f"Book: {self.get_book_name(self.selected_record)}",
            font=("Segoe UI", 10),
            bg="#eef5fb"
        ).pack(
            pady=3
        )


        tk.Label(
            window,
            text=f"Current Pending Fine: ₹{pending:.2f}",
            font=("Segoe UI", 11),
            bg="#eef5fb",
            fg="#d32f2f"
        ).pack(
            pady=3
        )


        tk.Label(
            window,
            text="Reduce Amount:",
            font=("Segoe UI", 10, "bold"),
            bg="#eef5fb"
        ).pack(
            pady=(12, 5)
        )


        amount_entry = tk.Entry(
            window,
            font=("Segoe UI", 12),
            width=25
        )

        amount_entry.pack(
            ipady=5
        )


        tk.Label(
            window,
            text="Reason:",
            font=("Segoe UI", 10, "bold"),
            bg="#eef5fb"
        ).pack(
            pady=(10, 5)
        )


        reason_entry = tk.Entry(
            window,
            font=("Segoe UI", 11),
            width=30
        )

        reason_entry.pack(
            ipady=5
        )


        def apply_reduction():

            try:

                amount = float(
                    amount_entry.get().strip()
                )

            except ValueError:

                messagebox.showerror(
                    "Invalid Amount",
                    "Please enter a valid amount.",
                    parent=window
                )

                return


            if amount <= 0:

                messagebox.showerror(
                    "Invalid Amount",
                    "The amount must be greater than 0.",
                    parent=window
                )

                return


            if amount > pending:

                messagebox.showerror(
                    "Invalid Amount",
                    f"You can reduce a maximum of ₹{pending:.2f}.",
                    parent=window
                )

                return


            reason = reason_entry.get().strip()


            if not reason:
                reason = "Fine concession"


            old_reduction = data["reduction"]


            new_reduction = (
                old_reduction
                + amount
            )


            new_adjusted = max(
                data["original"]
                - new_reduction,
                0
            )


            new_pending = max(
                new_adjusted
                - data["paid"],
                0
            )


            try:

                self.issue_collection.update_one(
                    {
                        "_id":
                            self.selected_record["_id"]
                    },
                    {
                        "$set": {
                            "original_fine":
                                data["original"],

                            "fine_reduction":
                                new_reduction,

                            "fine_adjustment":
                                new_reduction,

                            "fine":
                                new_pending,

                            "fine_remaining":
                                new_pending,

                            "fine_reason":
                                reason,

                            "fine_updated_at":
                                datetime.now(),

                            "fine_status":
                                (
                                    "Paid"
                                    if new_pending <= 0
                                    else "Pending"
                                )
                        }
                    }
                )


                messagebox.showinfo(
                    "Success",
                    f"₹{amount:.2f} fine reduced successfully.",
                    parent=window
                )


                window.destroy()


                self.load_records(
                    self.current_student
                )


            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    f"Fine update failed:\n\n{e}",
                    parent=window
                )


        tk.Button(
            window,
            text="Apply Reduction",
            command=apply_reduction,
            bg="#f57c00",
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=20,
            pady=8,
            cursor="hand2"
        ).pack(
            pady=18
        )


    # ========================================================
    # MARK PAID
    # ========================================================

    def mark_paid(self):

        if not self.selected_record:

            messagebox.showwarning(
                "Select Record",
                "Please select a book record from the table first."
            )

            return


        data = self.fine_data(
            self.selected_record
        )


        pending = data["pending"]


        if pending <= 0:

            messagebox.showinfo(
                "Already Paid",
                "This book has no pending fine."
            )

            return


        student_name = self.get_record_student_name(
            self.selected_record
        )


        book_name = self.get_book_name(
            self.selected_record
        )


        confirm = messagebox.askyesno(
            "Confirm Payment",
            f"Student: {student_name}\n"
            f"Book: {book_name}\n\n"
            f"Pending Fine: ₹{pending:.2f}\n\n"
            f"Do you want to mark this entire fine as Paid?"
        )


        if not confirm:
            return


        try:

            new_paid = (
                data["paid"]
                + pending
            )


            self.issue_collection.update_one(
                {
                    "_id":
                        self.selected_record["_id"]
                },
                {
                    "$set": {
                        "original_fine":
                            data["original"],

                        "fine_reduction":
                            data["reduction"],

                        "fine_adjustment":
                            data["reduction"],

                        "fine_paid":
                            new_paid,

                        "paid_fine":
                            new_paid,

                        "fine":
                            0,

                        "fine_remaining":
                            0,

                        "fine_status":
                            "Paid",

                        "fine_paid_at":
                            datetime.now()
                    }
                }
            )


            messagebox.showinfo(
                "Payment Successful",
                f"₹{pending:.2f} fine marked as Paid."
            )


            self.load_records(
                self.current_student
            )


        except Exception as e:

            messagebox.showerror(
                "Database Error",
                f"Payment update failed:\n\n{e}"
            )


# ============================================================
# END OF FILE
# ============================================================