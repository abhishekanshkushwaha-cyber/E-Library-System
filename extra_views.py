# ==========================================
# extra_views.py
# E-Library System
#
# Staff, Fine, Reservation, Notifications,
# Reports, Backup / Restore aur Settings
# screens - ye sab Dashboard ke andar hi
# (white content area me) khulte hain.
#
# Is file ko dashboard.py ke SAATH
# (same folder me) rakhein.
# ==========================================

import csv
import os
from datetime import datetime

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from bson.objectid import ObjectId
from bson import json_util


BG = "#eef5fb"
NAVY = "#003366"
DATE_FMT = "%d-%m-%Y"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR = os.path.join(BASE_DIR, "exports")


class ExtraViewsMixin:
    """Dashboard class me mix hoti hai.
    self.db, self.content_frame, self.root, self.clear_content()
    aur self.create_card() Dashboard se aate hain."""

    # ==========================================
    # COMMON HELPERS
    # ==========================================

    def _view_title(self, text):

        tk.Label(
            self.content_frame,
            text=text,
            font=("Arial", 22, "bold"),
            bg=BG,
            fg=NAVY
        ).pack(pady=(20, 10))

    def _button_row(self, buttons, width=17):

        row = tk.Frame(self.content_frame, bg=BG)
        row.pack(pady=8)

        for text, color, command in buttons:

            tk.Button(
                row,
                text=text,
                font=("Arial", 10, "bold"),
                bg=color,
                fg="white",
                width=width,
                command=command
            ).pack(side="left", padx=4)

        return row

    def _make_tree(self, columns):
        """columns = [(key, heading, width), ...]"""

        frame = tk.Frame(self.content_frame, bg=BG)

        frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        tree = ttk.Treeview(
            frame,
            columns=[c[0] for c in columns],
            show="headings"
        )

        for key, text, width in columns:

            tree.heading(key, text=text)

            tree.column(
                key,
                width=width,
                anchor="center" if key == "id" else "w"
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return tree

    @staticmethod
    def _short_id(value):

        return str(value)[:9].upper()

    @staticmethod
    def _parse_date(text):

        try:
            return datetime.strptime(text, DATE_FMT)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _clean_number(value):

        try:
            value = float(value)
        except (TypeError, ValueError):
            return value

        return int(value) if value.is_integer() else value

    def _start_dir(self):

        return EXPORT_DIR if os.path.isdir(EXPORT_DIR) else BASE_DIR

    def _name_maps(self):

        students = {
            s["_id"]: s.get("name", "")
            for s in self.db["students"].find()
        }

        books = {
            b["_id"]: b.get("book_name", "")
            for b in self.db["books"].find()
        }

        return students, books

    def get_fine_per_day(self):
        """Settings screen me set kiya hua fine (default 5)."""

        try:

            data = self.db["settings"].find_one({
                "setting_type": "library"
            })

            if data:
                return self._clean_number(
                    data.get("fine_per_day", 5)
                )

        except Exception:
            pass

        return 5

    def _overdue_records(self):
        """Issued books jinki due date nikal chuki hai."""

        today = datetime.now()
        result = []

        for record in self.db["issue_records"].find({
            "status": "Issued"
        }):

            due = self._parse_date(record.get("due_date"))

            if due and (today - due).days > 0:
                result.append((record, (today - due).days))

        return result

    def _fine_rows(self):
        """Fine wali saari records.
        Return: (rows, collected, pending)
        rows = [(values, tag), ...]"""

        per_day = self.get_fine_per_day()
        students, books = self._name_maps()

        rows = []
        collected = 0
        pending = 0

        for record in self.db["issue_records"].find().sort("_id", -1):

            status = record.get("status", "")
            due = self._parse_date(record.get("due_date"))

            student = students.get(record.get("student_id"), "")
            book = books.get(record.get("book_id"), "")

            if status == "Returned":

                try:
                    fine = float(record.get("fine", 0) or 0)
                except (TypeError, ValueError):
                    fine = 0

                if fine <= 0:
                    continue

                returned = self._parse_date(record.get("return_date"))

                days = (
                    (returned - due).days
                    if returned and due else ""
                )

                collected += fine

                rows.append((
                    (
                        self._short_id(record["_id"]),
                        student,
                        book,
                        record.get("due_date", ""),
                        record.get("return_date", ""),
                        "Returned (Fine Paid)",
                        days,
                        f"₹ {fine:.2f}"
                    ),
                    "paid"
                ))

            elif status == "Issued" and due:

                days = (datetime.now() - due).days

                if days <= 0:
                    continue

                fine = days * float(per_day)
                pending += fine

                rows.append((
                    (
                        self._short_id(record["_id"]),
                        student,
                        book,
                        record.get("due_date", ""),
                        "",
                        "Overdue (Not Returned)",
                        days,
                        f"₹ {fine:.2f}"
                    ),
                    "overdue"
                ))

        return rows, collected, pending

    # ==========================================
    # STAFF
    # ==========================================

    def show_staff(self):

        self.clear_content()
        self._view_title("👨‍💼 Staff")

        selected = {"id": None}

        form = tk.Frame(self.content_frame, bg=BG)
        form.pack(padx=25)

        def validate_mobile(value):
            return value == "" or (value.isdigit() and len(value) <= 10)

        mobile_check = (self.root.register(validate_mobile), "%P")

        tk.Label(form, text="Name:", bg=BG).grid(
            row=0, column=0, padx=5, pady=5, sticky="e"
        )
        name_entry = tk.Entry(form, width=24)
        name_entry.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Role:", bg=BG).grid(
            row=0, column=2, padx=5, sticky="e"
        )
        role_combo = ttk.Combobox(
            form,
            width=22,
            state="readonly",
            values=[
                "Librarian",
                "Assistant Librarian",
                "Clerk",
                "Computer Operator",
                "Peon",
                "Other"
            ]
        )
        role_combo.grid(row=0, column=3, padx=5)

        tk.Label(form, text="Mobile:", bg=BG).grid(
            row=1, column=0, padx=5, pady=5, sticky="e"
        )
        mobile_entry = tk.Entry(
            form,
            width=24,
            validate="key",
            validatecommand=mobile_check
        )
        mobile_entry.grid(row=1, column=1, padx=5)

        tk.Label(form, text="Email:", bg=BG).grid(
            row=1, column=2, padx=5, sticky="e"
        )
        email_entry = tk.Entry(form, width=25)
        email_entry.grid(row=1, column=3, padx=5)

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                for s in self.db["staff"].find().sort("_id", -1):

                    tree.insert(
                        "",
                        "end",
                        iid=str(s["_id"]),
                        values=(
                            self._short_id(s["_id"]),
                            s.get("name", ""),
                            s.get("role", ""),
                            s.get("mobile", ""),
                            s.get("email", "")
                        )
                    )

            except Exception as e:
                messagebox.showerror("Database Error", str(e))

        def clear_form():

            selected["id"] = None
            name_entry.delete(0, tk.END)
            mobile_entry.delete(0, tk.END)
            email_entry.delete(0, tk.END)
            role_combo.set("")

            for item in tree.selection():
                tree.selection_remove(item)

            name_entry.focus()

        def read_form():
            """Form validate karke data return karta hai (ya None)."""

            name = name_entry.get().strip()
            role = role_combo.get().strip()
            mobile = mobile_entry.get().strip()
            email = email_entry.get().strip()

            if not name:
                messagebox.showwarning("Warning", "Staff ka naam enter karein.")
                name_entry.focus()
                return None

            if not role:
                messagebox.showwarning("Warning", "Role select karein.")
                return None

            if len(mobile) != 10:
                messagebox.showerror(
                    "Invalid Mobile",
                    "Mobile number exactly 10 digits ka hona chahiye."
                )
                mobile_entry.focus()
                return None

            if email and ("@" not in email or "." not in email):
                messagebox.showerror(
                    "Invalid Email",
                    "Valid email enter karein."
                )
                email_entry.focus()
                return None

            return {
                "name": name,
                "role": role,
                "mobile": mobile,
                "email": email
            }

        def add_staff():

            data = read_form()

            if not data:
                return

            try:

                data["created_at"] = datetime.now()
                self.db["staff"].insert_one(data)

                load()
                clear_form()

                messagebox.showinfo("Success", "Staff successfully add ho gaya.")

            except Exception as e:
                messagebox.showerror("Add Staff Error", str(e))

        def update_staff():

            if not selected["id"]:
                messagebox.showwarning(
                    "Warning",
                    "Update karne ke liye pehle staff select karein."
                )
                return

            data = read_form()

            if not data:
                return

            try:

                self.db["staff"].update_one(
                    {"_id": ObjectId(selected["id"])},
                    {"$set": data}
                )

                load()
                clear_form()

                messagebox.showinfo("Success", "Staff successfully update ho gaya.")

            except Exception as e:
                messagebox.showerror("Update Staff Error", str(e))

        def delete_staff():

            if not selected["id"]:
                messagebox.showwarning(
                    "Warning",
                    "Delete karne ke liye pehle staff select karein."
                )
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Kya aap '{name_entry.get()}' ko delete karna chahte hain?"
            ):
                return

            try:

                self.db["staff"].delete_one({
                    "_id": ObjectId(selected["id"])
                })

                load()
                clear_form()

                messagebox.showinfo("Success", "Staff successfully delete ho gaya.")

            except Exception as e:
                messagebox.showerror("Delete Staff Error", str(e))

        def on_select(event=None):

            sel = tree.selection()

            if not sel:
                return

            values = tree.item(sel[0]).get("values", [])

            if not values:
                return

            selected["id"] = sel[0]

            name_entry.delete(0, tk.END)
            name_entry.insert(0, values[1])

            role_combo.set(values[2])

            mobile_entry.delete(0, tk.END)
            mobile_entry.insert(0, str(values[3]))

            email_entry.delete(0, tk.END)
            email_entry.insert(0, values[4])

        self._button_row([
            ("➕ Add Staff", "#1976d2", add_staff),
            ("✏ Update Staff", "#f57c00", update_staff),
            ("🗑 Delete Staff", "#d32f2f", delete_staff),
            ("🔄 Clear", "#607d8b", clear_form)
        ])

        tree = self._make_tree([
            ("id", "id", 100),
            ("name", "Name", 180),
            ("role", "Role", 170),
            ("mobile", "Mobile", 120),
            ("email", "Email", 220)
        ])

        tree.bind("<<TreeviewSelect>>", on_select)

        load()

    # ==========================================
    # FINE
    # ==========================================

    def show_fine(self):
        """Open the new Student-wise Fine Management screen."""

        self.clear_content()

        try:
            from modules.fine import FineManagement
            FineManagement(self.content_frame)
        except Exception as e:
            messagebox.showerror(
                "Fine Module Error",
                f"Fine page open nahi ho pa raha.\n\n{e}"
            )

    # ==========================================
    # RESERVATION
    # ==========================================

    def show_reservation(self):

        self.clear_content()
        self._view_title("📚 Reservation")

        student_map = {}
        book_map = {}

        form = tk.Frame(self.content_frame, bg=BG)
        form.pack(fill="x", padx=25)

        tk.Label(form, text="Student:", bg=BG).grid(row=0, column=0, padx=5, pady=5)
        student_combo = ttk.Combobox(form, width=28, state="readonly")
        student_combo.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Book:", bg=BG).grid(row=0, column=2, padx=5)
        book_combo = ttk.Combobox(form, width=34, state="readonly")
        book_combo.grid(row=0, column=3, padx=5)

        def refresh_dropdowns():

            student_map.clear()
            book_map.clear()

            for s in self.db["students"].find():
                label = f'{s.get("name", "")} ({self._short_id(s["_id"])})'
                student_map[label] = s["_id"]

            student_combo["values"] = list(student_map.keys())

            for b in self.db["books"].find():

                try:
                    available = int(b.get("available", 0))
                except (TypeError, ValueError):
                    available = 0

                label = (
                    f'{b.get("book_name", "")} '
                    f'(Available: {available}) '
                    f'({self._short_id(b["_id"])})'
                )
                book_map[label] = b["_id"]

            book_combo["values"] = list(book_map.keys())

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                students, books = self._name_maps()

                for r in self.db["reservations"].find().sort("_id", -1):

                    tree.insert(
                        "",
                        "end",
                        iid=str(r["_id"]),
                        values=(
                            self._short_id(r["_id"]),
                            books.get(r.get("book_id"), ""),
                            students.get(r.get("student_id"), ""),
                            r.get("reservation_date", ""),
                            r.get("status", "")
                        )
                    )

            except Exception as e:
                messagebox.showerror("Database Error", str(e))

        def reserve():

            student_label = student_combo.get()
            book_label = book_combo.get()

            if student_label not in student_map:
                messagebox.showwarning("Warning", "Student select karein.")
                return

            if book_label not in book_map:
                messagebox.showwarning("Warning", "Book select karein.")
                return

            student_id = student_map[student_label]
            book_id = book_map[book_label]

            try:

                if self.db["reservations"].find_one({
                    "student_id": student_id,
                    "book_id": book_id,
                    "status": "Reserved"
                }):
                    messagebox.showwarning(
                        "Already Reserved",
                        "Is student ne ye book pehle se reserve ki hui hai."
                    )
                    return

                self.db["reservations"].insert_one({
                    "student_id": student_id,
                    "book_id": book_id,
                    "reservation_date": datetime.now().strftime(DATE_FMT),
                    "status": "Reserved",
                    "created_at": datetime.now()
                })

                load()

                messagebox.showinfo("Success", "Book reserve ho gayi.")

            except Exception as e:
                messagebox.showerror("Reservation Error", str(e))

        def change_status(new_status):

            sel = tree.selection()

            if not sel:
                messagebox.showwarning(
                    "Warning",
                    "Pehle table se reservation select karein."
                )
                return

            try:

                record = self.db["reservations"].find_one({
                    "_id": ObjectId(sel[0])
                })

                if not record:
                    return

                if record.get("status") != "Reserved":
                    messagebox.showinfo(
                        "Info",
                        "Sirf 'Reserved' status wali reservation badal sakte hain."
                    )
                    return

                self.db["reservations"].update_one(
                    {"_id": record["_id"]},
                    {"$set": {"status": new_status}}
                )

                load()

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def delete_record():

            sel = tree.selection()

            if not sel:
                messagebox.showwarning(
                    "Warning",
                    "Delete karne ke liye pehle reservation select karein."
                )
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                "Kya aap ye reservation delete karna chahte hain?"
            ):
                return

            try:

                self.db["reservations"].delete_one({
                    "_id": ObjectId(sel[0])
                })

                load()

            except Exception as e:
                messagebox.showerror("Delete Error", str(e))

        self._button_row([
            ("📌 Reserve Book", "#1976d2", reserve),
            ("✅ Mark Completed", "#2e7d32", lambda: change_status("Completed")),
            ("❌ Cancel Reservation", "#f57c00", lambda: change_status("Cancelled")),
            ("🗑 Delete Record", "#d32f2f", delete_record),
            ("🔄 Refresh", "#607d8b", lambda: (refresh_dropdowns(), load()))
        ], width=18)

        tree = self._make_tree([
            ("id", "id", 90),
            ("book", "Book", 230),
            ("student", "Student", 170),
            ("date", "Reservation Date", 130),
            ("status", "Status", 100)
        ])

        refresh_dropdowns()
        load()

    # ==========================================
    # NOTIFICATIONS
    # ==========================================

    def show_notifications(self):

        self.clear_content()
        self._view_title("🔔 Notifications")

        form = tk.Frame(self.content_frame, bg=BG)
        form.pack(padx=25)

        tk.Label(form, text="Title:", bg=BG).grid(
            row=0, column=0, padx=5, pady=5, sticky="e"
        )
        title_entry = tk.Entry(form, width=45)
        title_entry.grid(row=0, column=1, padx=5, sticky="w")

        tk.Label(form, text="Message:", bg=BG).grid(
            row=1, column=0, padx=5, pady=5, sticky="e"
        )
        message_entry = tk.Entry(form, width=70)
        message_entry.grid(row=1, column=1, padx=5, sticky="w")

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                for n in self.db["notifications"].find().sort("_id", -1):

                    created = n.get("created_at", "")

                    if isinstance(created, datetime):
                        created = created.strftime("%d-%m-%Y %H:%M")

                    is_read = bool(n.get("is_read", False))

                    tree.insert(
                        "",
                        "end",
                        iid=str(n["_id"]),
                        values=(
                            self._short_id(n["_id"]),
                            n.get("title", ""),
                            n.get("message", ""),
                            created,
                            "Read" if is_read else "Unread"
                        ),
                        tags=(() if is_read else ("unread",))
                    )

            except Exception as e:
                messagebox.showerror("Database Error", str(e))

        def add_notification():

            title = title_entry.get().strip()
            message = message_entry.get().strip()

            if not title:
                messagebox.showwarning("Warning", "Title enter karein.")
                title_entry.focus()
                return

            if not message:
                messagebox.showwarning("Warning", "Message enter karein.")
                message_entry.focus()
                return

            try:

                self.db["notifications"].insert_one({
                    "title": title,
                    "message": message,
                    "is_read": False,
                    "created_at": datetime.now()
                })

                title_entry.delete(0, tk.END)
                message_entry.delete(0, tk.END)

                load()

            except Exception as e:
                messagebox.showerror("Notification Error", str(e))

        def mark_read():

            sel = tree.selection()

            if not sel:
                messagebox.showwarning(
                    "Warning",
                    "Pehle notification select karein."
                )
                return

            try:

                self.db["notifications"].update_one(
                    {"_id": ObjectId(sel[0])},
                    {"$set": {"is_read": True}}
                )

                load()

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def delete_notification():

            sel = tree.selection()

            if not sel:
                messagebox.showwarning(
                    "Warning",
                    "Delete karne ke liye pehle notification select karein."
                )
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                "Kya aap ye notification delete karna chahte hain?"
            ):
                return

            try:

                self.db["notifications"].delete_one({
                    "_id": ObjectId(sel[0])
                })

                load()

            except Exception as e:
                messagebox.showerror("Delete Error", str(e))

        def overdue_alerts():
            """Har overdue book ke liye ek notification banata hai
            (same record ke liye dobara nahi banata)."""

            try:

                students, books = self._name_maps()
                created = 0

                for record, days_late in self._overdue_records():

                    if self.db["notifications"].find_one({
                        "record_id": record["_id"]
                    }):
                        continue

                    self.db["notifications"].insert_one({
                        "title": "Overdue Book",
                        "message": (
                            f'{students.get(record.get("student_id"), "Student")} ne '
                            f'"{books.get(record.get("book_id"), "Book")}" '
                            f'return nahi ki. Due date: {record.get("due_date", "")} '
                            f'({days_late} din late).'
                        ),
                        "is_read": False,
                        "record_id": record["_id"],
                        "created_at": datetime.now()
                    })

                    created += 1

                load()

                if created:
                    messagebox.showinfo(
                        "Overdue Alerts",
                        f"{created} nayi overdue notification ban gayi."
                    )
                else:
                    messagebox.showinfo(
                        "Overdue Alerts",
                        "Koi nayi overdue book nahi mili."
                    )

            except Exception as e:
                messagebox.showerror("Overdue Alerts Error", str(e))

        self._button_row([
            ("➕ Add Notification", "#1976d2", add_notification),
            ("👁 Mark as Read", "#2e7d32", mark_read),
            ("⏰ Overdue Alerts", "#f57c00", overdue_alerts),
            ("🗑 Delete", "#d32f2f", delete_notification),
            ("🔄 Refresh", "#607d8b", load)
        ], width=16)

        tree = self._make_tree([
            ("id", "id", 90),
            ("title", "Title", 150),
            ("message", "Message", 340),
            ("date", "Date", 120),
            ("status", "Status", 70)
        ])

        tree.tag_configure("unread", font=("Arial", 10, "bold"))

        load()

    # ==========================================
    # REPORTS
    # ==========================================

    def _report_data(self, name):
        """Return: (headers, rows)"""

        students, books = self._name_maps()
        per_day = float(self.get_fine_per_day())

        if name == "All Books":

            headers = [
                "Book Title", "Author", "Publisher",
                "Category", "Department", "Quantity", "Available"
            ]

            rows = [
                (
                    b.get("book_name", ""),
                    b.get("author", ""),
                    b.get("publisher", ""),
                    b.get("category", ""),
                    b.get("department", ""),
                    b.get("quantity", ""),
                    b.get("available", "")
                )
                for b in self.db["books"].find().sort("book_name", 1)
            ]

        elif name == "Issued Books":

            headers = ["Student", "Book", "Issue Date", "Due Date"]

            rows = [
                (
                    students.get(r.get("student_id"), ""),
                    books.get(r.get("book_id"), ""),
                    r.get("issue_date", ""),
                    r.get("due_date", "")
                )
                for r in self.db["issue_records"].find({
                    "status": "Issued"
                }).sort("_id", -1)
            ]

        elif name == "Overdue Books":

            headers = [
                "Student", "Book", "Due Date", "Days Late", "Fine (₹)"
            ]

            rows = [
                (
                    students.get(r.get("student_id"), ""),
                    books.get(r.get("book_id"), ""),
                    r.get("due_date", ""),
                    days,
                    f"{days * per_day:.2f}"
                )
                for r, days in self._overdue_records()
            ]

        elif name == "Students List":

            headers = [
                "Name", "Mobile", "Email", "Department", "Course"
            ]

            rows = [
                (
                    s.get("name", ""),
                    s.get("mobile", ""),
                    s.get("email", ""),
                    s.get("department", ""),
                    s.get("course", "")
                )
                for s in self.db["students"].find().sort("name", 1)
            ]

        else:  # Fine Report

            headers = [
                "Student", "Book", "Due Date", "Return Date",
                "Status", "Days Late", "Fine"
            ]

            fine_rows, _, _ = self._fine_rows()

            rows = [values[1:] for values, _tag in fine_rows]

        return headers, rows

    def show_reports(self):

        self.clear_content()
        self._view_title("📊 Reports")

        state = {"headers": [], "rows": [], "name": ""}

        top = tk.Frame(self.content_frame, bg=BG)
        top.pack()

        tk.Label(
            top,
            text="Report:",
            font=("Arial", 11, "bold"),
            bg=BG
        ).pack(side="left", padx=5)

        report_combo = ttk.Combobox(
            top,
            width=24,
            state="readonly",
            values=[
                "All Books",
                "Issued Books",
                "Overdue Books",
                "Students List",
                "Fine Report"
            ]
        )
        report_combo.pack(side="left", padx=5)
        report_combo.current(0)

        count_label = tk.Label(
            self.content_frame,
            text="",
            font=("Arial", 10, "bold"),
            bg=BG,
            fg=NAVY
        )

        # Report table area.  Every cell is a real Tkinter Label with
        # a border, so every row and every column is shown as a separate box.
        table_frame = tk.Frame(
            self.content_frame,
            bg="white",
            bd=0,
            relief="flat"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        canvas = tk.Canvas(
            table_frame,
            bg="white",
            highlightthickness=0
        )

        scroll_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=canvas.yview
        )

        canvas.configure(yscrollcommand=scroll_y.set)

        inner = tk.Frame(canvas, bg="white")
        window_id = canvas.create_window(
            (0, 0),
            window=inner,
            anchor="nw"
        )

        def on_inner_configure(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def on_canvas_configure(event):
            # Canvas ki poori available width inner table ko do,
            # taaki table ki last vertical line bhi poori width tak aaye.
            canvas.itemconfigure(window_id, width=event.width)
            inner.configure(width=max(event.width, 1))

        inner.bind("<Configure>", on_inner_configure)
        canvas.bind("<Configure>", on_canvas_configure)

        canvas.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        def clear_table():
            for widget in inner.winfo_children():
                widget.destroy()

        def make_cell(parent, text, row, column, width, header=False):
            # Har cell ko apna complete box/border diya gaya hai.
            # Isse kisi bhi row ya column ka border aadha nahi dikhega.
            cell = tk.Label(
                parent,
                text=str(text),
                bg="#d9eaf7" if header else "white",
                fg="black",
                font=("Arial", 10, "bold" if header else "normal"),
                bd=1,
                relief="solid",
                highlightthickness=0,
                padx=6,
                pady=5,
                anchor="center" if header else "w"
            )
            cell.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=0,
                pady=0,
                ipadx=0,
                ipady=0
            )
            return cell

        def generate():

            name = report_combo.get()

            try:
                headers, rows = self._report_data(name)
            except Exception as e:
                messagebox.showerror("Report Error", str(e))
                return

            state["headers"] = headers
            state["rows"] = rows
            state["name"] = name

            clear_table()

            # Table ki available width ko saare columns me equally baantna hai.
            # Isse har row ki horizontal line aur har column ki vertical line
            # poori table width tak continuous rahegi.
            available_width = max(canvas.winfo_width() - 2, 400)
            col_width = max(100, available_width // max(len(headers), 1))
            col_widths = [col_width for _ in headers]

            for column, width in enumerate(col_widths):
                inner.grid_columnconfigure(column, minsize=width, weight=1)

            # Header row aur har data row ki full height/width rakhi gayi hai.
            for column in range(len(headers)):
                inner.grid_columnconfigure(
                    column,
                    minsize=col_widths[column],
                    weight=1,
                    uniform="report_columns"
                )

            inner.grid_rowconfigure(0, minsize=30, weight=0)

            for column, header in enumerate(headers):
                make_cell(
                    inner,
                    header,
                    0,
                    column,
                    col_widths[column],
                    header=True
                )

            for row_index, row in enumerate(rows, start=1):
                inner.grid_rowconfigure(row_index, minsize=29, weight=0)

                # Header jitne columns hain utne hi cells har row me banao.
                # Missing value ho to bhi blank cell banega, isliye border
                # poori row me continuous rahega.
                for column in range(len(headers)):
                    value = row[column] if column < len(row) else ""
                    make_cell(
                        inner,
                        value,
                        row_index,
                        column,
                        col_widths[column],
                        header=False
                    )

            count_label.config(text=f"Total records: {len(rows)}")
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))

        def export_csv():

            if not state["rows"]:
                messagebox.showinfo(
                    "Info",
                    "Please click 'Show Report' first to generate the report."
                )
                return

            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name = state["name"].lower().replace(" ", "_")

            path = filedialog.asksaveasfilename(
                title="Save Report",
                defaultextension=".csv",
                initialdir=self._start_dir(),
                initialfile=f"{file_name}_{stamp}.csv",
                filetypes=[("CSV File", "*.csv")]
            )

            if not path:
                return

            try:

                with open(path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(state["headers"])
                    writer.writerows(state["rows"])

                messagebox.showinfo(
                    "Success",
                    f"Report saved successfully:\n\n{path}"
                )

            except Exception as e:
                messagebox.showerror("Export Error", str(e))

        self._button_row([
            ("📊 Show Report", "#1976d2", generate),
            ("📁 Export CSV", "#2e7d32", export_csv)
        ])

        count_label.pack()

        # Keep the table empty until the user clicks Show Report.
        # The selected report is NOT generated automatically.

    # ==========================================
    # BACKUP / RESTORE
    # ==========================================

    def _dump_all(self, path):
        """Saari collections ko ek JSON file me save karta hai."""

        data = {}

        for name in self.db.list_collection_names():

            if name.startswith("system."):
                continue

            data[name] = list(self.db[name].find())

        with open(path, "w", encoding="utf-8") as f:
            f.write(json_util.dumps(data, indent=2))

        return sum(len(docs) for docs in data.values())

    def show_backup_restore(self):

        self.clear_content()
        self._view_title("💾 Backup / Restore")

        def load():

            for item in tree.get_children():
                tree.delete(item)

            try:

                for name in sorted(self.db.list_collection_names()):

                    if name.startswith("system."):
                        continue

                    tree.insert(
                        "",
                        "end",
                        values=(
                            name,
                            self.db[name].count_documents({})
                        )
                    )

            except Exception as e:
                messagebox.showerror("Database Error", str(e))

        def backup():

            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            path = filedialog.asksaveasfilename(
                title="Backup Save Karein",
                defaultextension=".json",
                initialdir=self._start_dir(),
                initialfile=f"library_backup_{stamp}.json",
                filetypes=[("JSON Backup", "*.json")]
            )

            if not path:
                return

            try:

                total = self._dump_all(path)

                messagebox.showinfo(
                    "Backup Successful",
                    f"{total} records ka backup ban gaya:\n\n{path}"
                )

            except Exception as e:
                messagebox.showerror("Backup Error", str(e))

        def restore():

            path = filedialog.askopenfilename(
                title="Backup File Chunein",
                initialdir=self._start_dir(),
                filetypes=[("JSON Backup", "*.json")]
            )

            if not path:
                return

            try:

                with open(path, "r", encoding="utf-8") as f:
                    data = json_util.loads(f.read())

                if not isinstance(data, dict) or not all(
                    isinstance(v, list) for v in data.values()
                ):
                    messagebox.showerror(
                        "Invalid File",
                        "Ye file valid library backup nahi hai."
                    )
                    return

            except Exception as e:
                messagebox.showerror("Restore Error", f"File padh nahi paayi.\n\n{e}")
                return

            if not messagebox.askyesno(
                "Confirm Restore",
                "Restore karne par maujooda data replace ho jayega.\n\n"
                "(Restore se pehle current data ka automatic backup "
                "bhi ban jayega.)\n\nKya aap aage badhna chahte hain?",
                icon="warning"
            ):
                return

            try:

                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

                safety_path = os.path.join(
                    self._start_dir(),
                    f"auto_backup_before_restore_{stamp}.json"
                )

                self._dump_all(safety_path)

                for name, docs in data.items():

                    if name.startswith("system."):
                        continue

                    self.db[name].delete_many({})

                    if docs:
                        self.db[name].insert_many(docs)

                load()

                messagebox.showinfo(
                    "Restore Successful",
                    "Data restore ho gaya.\n\n"
                    f"Purana data yahan save hai:\n{safety_path}"
                )

            except Exception as e:
                messagebox.showerror("Restore Error", str(e))

        self._button_row([
            ("💾 Backup Now", "#1976d2", backup),
            ("♻ Restore Backup", "#f57c00", restore),
            ("🔄 Refresh", "#607d8b", load)
        ])

        tk.Label(
            self.content_frame,
            text=(
                "Backup me saari collections (Books, Students, Issue records, "
                "Staff, Settings...) ek .json file me save hoti hain."
            ),
            font=("Arial", 10),
            bg=BG,
            fg="#555555"
        ).pack()

        tree = self._make_tree([
            ("name", "Collection", 260),
            ("count", "Documents", 120)
        ])

        load()

    # ==========================================
    # SETTINGS
    # ==========================================

    def show_settings(self):

        self.clear_content()
        self._view_title("⚙ Settings")

        fields = [
            ("Library Name", "library_name"),
            ("Admin Email", "admin_email"),
            ("Fine Per Day (₹)", "fine_per_day"),
            ("Library Phone", "library_phone"),
            ("Library Address", "library_address")
        ]

        defaults = {
            "library_name": "E-Library System",
            "fine_per_day": "5"
        }

        variables = {key: tk.StringVar() for _, key in fields}

        card = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        card.pack(padx=30, pady=10)

        for row, (label, key) in enumerate(fields):

            tk.Label(
                card,
                text=label,
                font=("Arial", 11, "bold"),
                bg="white"
            ).grid(row=row, column=0, sticky="w", padx=25, pady=10)

            tk.Entry(
                card,
                textvariable=variables[key],
                width=40,
                font=("Arial", 11)
            ).grid(row=row, column=1, padx=25, pady=10)

        def load():

            try:
                data = self.db["settings"].find_one({
                    "setting_type": "library"
                }) or {}
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
                data = {}

            for _, key in fields:

                value = data.get(key, defaults.get(key, ""))

                if key == "fine_per_day":
                    value = self._clean_number(value)

                variables[key].set(str(value))

        def reset_form():

            for _, key in fields:
                variables[key].set(defaults.get(key, ""))

        def save():

            values = {
                key: variables[key].get().strip()
                for _, key in fields
            }

            if not values["library_name"]:
                messagebox.showerror("Error", "Library Name enter karein.")
                return

            email = values["admin_email"]

            if email and ("@" not in email or "." not in email):
                messagebox.showerror("Error", "Valid Admin Email enter karein.")
                return

            try:
                fine = float(values["fine_per_day"])
            except ValueError:
                messagebox.showerror(
                    "Error",
                    "Fine Per Day me valid number enter karein."
                )
                return

            if fine < 0:
                messagebox.showerror(
                    "Error",
                    "Fine amount negative nahi ho sakta."
                )
                return

            values["fine_per_day"] = fine
            values["setting_type"] = "library"

            try:

                self.db["settings"].update_one(
                    {"setting_type": "library"},
                    {"$set": values},
                    upsert=True
                )

                messagebox.showinfo(
                    "Success",
                    "Settings successfully save ho gayi."
                )

            except Exception as e:
                messagebox.showerror("Settings Error", str(e))

        buttons = tk.Frame(self.content_frame, bg=BG)
        buttons.pack(pady=10)

        for text, color, command in [
            ("💾 Save Settings", "#2e7d32", save),
            ("↩ Reset", "#f57c00", reset_form),
            ("🔄 Reload", "#607d8b", load)
        ]:

            tk.Button(
                buttons,
                text=text,
                font=("Arial", 11, "bold"),
                bg=color,
                fg="white",
                width=16,
                command=command
            ).pack(side="left", padx=6)

        tk.Label(
            self.content_frame,
            text="Settings MongoDB ki 'settings' collection me save hoti hain.",
            font=("Arial", 9),
            bg=BG,
            fg="gray"
        ).pack(pady=5)

        load()