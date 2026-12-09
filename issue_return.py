# ==========================================
# issue_return.py
# E-Library System
# Issue / Return with Department-wise Book Filtering
# ==========================================

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

from bson import ObjectId
from bson.errors import InvalidId

from database import get_connection


class IssueReturnWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Issue / Return")
        self.root.geometry("1200x650")
        self.root.configure(bg="#eef5fb")

        self.db = get_connection()

        self.selected_id = None

        # Maps: display string -> actual document
        self.student_map = {}
        self.book_map = {}

        # ==========================================
        # HEADER
        # ==========================================

        header = tk.Frame(self.root, bg="#003366", height=65)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="\U0001F4D6  Issue / Return",
            bg="#003366",
            fg="white",
            font=("Arial", 22, "bold")
        ).pack(pady=14)

        # ==========================================
        # TOP FILTER FRAME (Student / Book)
        # ==========================================

        top = tk.Frame(self.root, bg="#eef5fb")
        top.pack(fill="x", padx=15, pady=15)

        tk.Label(
            top, text="Student:", bg="#eef5fb",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, padx=(0, 8), pady=5, sticky="w")

        self.student_var = tk.StringVar()

        self.student_combo = ttk.Combobox(
            top,
            textvariable=self.student_var,
            font=("Arial", 10),
            width=28,
            state="readonly"
        )
        self.student_combo.grid(row=0, column=1, padx=(0, 25))
        self.student_combo.bind("<<ComboboxSelected>>", self.on_student_select)

        tk.Label(
            top, text="Book:", bg="#eef5fb",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=2, padx=(0, 8), sticky="w")

        self.book_var = tk.StringVar()

        self.book_combo = ttk.Combobox(
            top,
            textvariable=self.book_var,
            font=("Arial", 10),
            width=35,
            state="readonly"
        )
        self.book_combo.grid(row=0, column=3, padx=(0, 25))

        tk.Button(
            top, text="\u2795 Issue Book", bg="#0b8f2f", fg="white",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2",
            command=self.issue_book
        ).grid(row=0, column=4, padx=5)

        tk.Button(
            top, text="\u2714 Return Book", bg="#0878e8", fg="white",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2",
            command=self.return_book
        ).grid(row=0, column=5, padx=5)

        tk.Button(
            top, text="\U0001F4C5 Due Date Manage", bg="#8e44ad", fg="white",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2",
            command=self.manage_due_date
        ).grid(row=0, column=6, padx=5)

        tk.Button(
            top, text="\u21bb Clear", bg="#6c757d", fg="white",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2",
            command=self.clear
        ).grid(row=0, column=7, padx=5)

        # ==========================================
        # TABLE
        # ==========================================

        table_frame = tk.Frame(self.root, bg="white", bd=2, relief="groove")
        table_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = (
            "ID", "Student", "Book", "Issue Date",
            "Due Date", "Return Date", "Status"
        )

        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )

        widths = {
            "ID": 160, "Student": 150, "Book": 220, "Issue Date": 100,
            "Due Date": 100, "Return Date": 100, "Status": 90
        }

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=widths[col], anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<ButtonRelease-1>", self.select_data)

        # ==========================================
        # INITIAL LOAD
        # ==========================================

        self.load_students()
        self.load_data()

    # ==========================================
    # HELPERS
    # ==========================================

    def to_object_id(self, value):
        try:
            return ObjectId(str(value))
        except (InvalidId, TypeError):
            return None

    def clear(self):
        self.selected_id = None
        self.student_var.set("")
        self.book_var.set("")
        self.book_combo["values"] = []

        selected = self.tree.selection()
        if selected:
            self.tree.selection_remove(selected)

    # ==========================================
    # LOAD STUDENTS INTO COMBOBOX
    # ==========================================

    def load_students(self):

        self.student_map = {}

        try:
            students = self.db.students.find()

            display_list = []

            for s in students:
                label = f"{s.get('name', '')} ({s.get('student_id', '')})"
                self.student_map[label] = s
                display_list.append(label)

            self.student_combo["values"] = display_list

        except Exception as e:
            messagebox.showerror("Error", f"Students load nahi ho paye:\n{e}")

    # ==========================================
    # ON STUDENT SELECT -> FILTER BOOKS BY COURSE/DEPARTMENT
    # ==========================================

    def on_student_select(self, event=None):

        label = self.student_var.get()
        student = self.student_map.get(label)

        self.book_var.set("")
        self.book_map = {}

        if not student:
            self.book_combo["values"] = []
            return

        # students.py stores this as "course"
        student_dept = (student.get("course") or "").strip()

        try:
            query = {"available": {"$ne": "0"}}

            if student_dept:
                # Match book's "department" field with student's "course"
                # Books with empty/no department are treated as "General" (visible to everyone)
                query["$or"] = [
                    {"department": student_dept},
                    {"department": ""},
                    {"department": {"$exists": False}}
                ]

            books = self.db.books.find(query)

            display_list = []

            for b in books:
                label_b = f"{b.get('book_name', '')} (Available: {b.get('available', 0)}) [{b.get('department', 'General')}]"
                self.book_map[label_b] = b
                display_list.append(label_b)

            self.book_combo["values"] = display_list

            if not display_list:
                messagebox.showinfo(
                    "No Books",
                    f"'{student_dept}' department ki koi book available nahi hai."
                )

        except Exception as e:
            messagebox.showerror("Error", f"Books filter karte waqt error:\n{e}")

    # ==========================================
    # LOAD ISSUE/RETURN RECORDS
    # ==========================================

    def load_data(self):

        self.tree.delete(*self.tree.get_children())

        try:
            rows = self.db.issue_books.find()

            for row in rows:
                self.tree.insert(
                    "", tk.END,
                    values=(
                        str(row["_id"]),
                        row.get("student_name", ""),
                        row.get("book_name", ""),
                        row.get("issue_date", ""),
                        row.get("due_date", ""),
                        row.get("return_date", ""),
                        row.get("status", ""),
                    ),
                )

        except Exception as e:
            messagebox.showerror("Error", f"Records load nahi ho paye:\n{e}")

    # ==========================================
    # ISSUE BOOK
    # ==========================================

    def issue_book(self):

        student_label = self.student_var.get()
        book_label = self.book_var.get()

        if student_label == "" or book_label == "":
            messagebox.showerror("Error", "Student aur Book dono select karein")
            return

        student = self.student_map.get(student_label)
        book = self.book_map.get(book_label)

        if not student or not book:
            messagebox.showerror("Error", "Invalid selection, dobara try karein")
            return

        try:
            available = int(book.get("available", 0))
        except (ValueError, TypeError):
            available = 0

        if available <= 0:
            messagebox.showerror("Error", "Ye book abhi available nahi hai")
            return

        issue_date = datetime.now()
        due_date = issue_date + timedelta(days=14)

        try:
            self.db.issue_books.insert_one({
                "student_id": student.get("student_id", ""),
                "student_name": student.get("name", ""),
                "book_id": str(book["_id"]),
                "book_name": book.get("book_name", ""),
                "issue_date": issue_date.strftime("%d-%m-%Y"),
                "due_date": due_date.strftime("%d-%m-%Y"),
                "return_date": "",
                "status": "Issued",
            })

            # Book ki available count 1 kam karo
            self.db.books.update_one(
                {"_id": book["_id"]},
                {"$set": {"available": str(available - 1)}}
            )

            messagebox.showinfo("Success", "Book Issued Successfully!")

            self.clear()
            self.load_data()

        except Exception as e:
            messagebox.showerror("Error", f"Book issue karte waqt error:\n{e}")

    # ==========================================
    # SELECT ROW FROM TABLE
    # ==========================================

    def select_data(self, event):

        row = self.tree.focus()
        if not row:
            return

        values = self.tree.item(row)["values"]

        if values:
            self.selected_id = values[0]

    # ==========================================
    # MANAGE DUE DATE
    # ==========================================

    def manage_due_date(self):
        if not self.selected_id:
            messagebox.showerror(
                "Error",
                "Pehle table se jis student ki Due Date change karni hai, us record ko select karein."
            )
            return

        object_id = self.to_object_id(self.selected_id)

        if object_id is None:
            messagebox.showerror("Error", "Invalid Record ID")
            return

        record = self.db.issue_books.find_one({"_id": object_id})

        if not record:
            messagebox.showerror("Error", "Record nahi mila")
            return

        if record.get("status") == "Returned":
            messagebox.showinfo(
                "Info",
                "Returned book ki Due Date change nahi ki ja sakti."
            )
            return

        current_due = record.get("due_date", "")

        try:
            current_date = datetime.strptime(current_due, "%d-%m-%Y")
        except (ValueError, TypeError):
            messagebox.showerror(
                "Error",
                "Current Due Date ka format valid nahi hai."
            )
            return

        # ==========================================
        # DUE DATE MANAGE WINDOW
        # ==========================================

        win = tk.Toplevel(self.root)
        win.title("Manage Due Date")
        win.geometry("470x330")
        win.resizable(False, False)
        win.configure(bg="#eef5fb")
        win.transient(self.root)
        win.grab_set()

        tk.Label(
            win,
            text="\U0001F4C5 Manage Due Date",
            bg="#003366",
            fg="white",
            font=("Arial", 18, "bold")
        ).pack(fill="x", pady=(0, 18), ipady=8)

        info = tk.Frame(win, bg="#eef5fb")
        info.pack(fill="x", padx=25)

        tk.Label(
            info, text="Student:", bg="#eef5fb",
            font=("Arial", 11, "bold")
        ).grid(row=0, column=0, sticky="w", pady=5)

        tk.Label(
            info, text=record.get("student_name", ""),
            bg="#eef5fb", fg="#222",
            font=("Arial", 11)
        ).grid(row=0, column=1, sticky="w", pady=5, padx=10)

        tk.Label(
            info, text="Book:", bg="#eef5fb",
            font=("Arial", 11, "bold")
        ).grid(row=1, column=0, sticky="w", pady=5)

        tk.Label(
            info, text=record.get("book_name", ""),
            bg="#eef5fb", fg="#222",
            font=("Arial", 11)
        ).grid(row=1, column=1, sticky="w", pady=5, padx=10)

        tk.Label(
            info, text="Current Due Date:", bg="#eef5fb",
            font=("Arial", 11, "bold")
        ).grid(row=2, column=0, sticky="w", pady=5)

        current_label = tk.Label(
            info,
            text=current_date.strftime("%d-%m-%Y"),
            bg="#eef5fb",
            fg="#8e44ad",
            font=("Arial", 11, "bold")
        )
        current_label.grid(row=2, column=1, sticky="w", pady=5, padx=10)

        # ==========================================
        # QUICK DATE CHANGE
        # ==========================================

        control = tk.Frame(win, bg="#eef5fb")
        control.pack(pady=15)

        tk.Label(
            control,
            text="Due Date ko kitne din badalna hai?",
            bg="#eef5fb",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=0, columnspan=4, pady=(0, 8))

        def change_days(days):
            nonlocal current_date
            current_date = current_date + timedelta(days=days)
            current_label.config(text=current_date.strftime("%d-%m-%Y"))
            date_var.set(current_date.strftime("%d-%m-%Y"))

        tk.Button(
            control, text="-7 Days",
            bg="#d32f2f", fg="white",
            font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2",
            command=lambda: change_days(-7)
        ).grid(row=1, column=0, padx=4)

        tk.Button(
            control, text="-1 Day",
            bg="#e57373", fg="white",
            font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2",
            command=lambda: change_days(-1)
        ).grid(row=1, column=1, padx=4)

        tk.Button(
            control, text="+1 Day",
            bg="#66bb6a", fg="white",
            font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2",
            command=lambda: change_days(1)
        ).grid(row=1, column=2, padx=4)

        tk.Button(
            control, text="+7 Days",
            bg="#2e7d32", fg="white",
            font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2",
            command=lambda: change_days(7)
        ).grid(row=1, column=3, padx=4)

        # ==========================================
        # MANUAL DATE
        # ==========================================

        date_frame = tk.Frame(win, bg="#eef5fb")
        date_frame.pack(pady=3)

        tk.Label(
            date_frame,
            text="New Due Date (DD-MM-YYYY):",
            bg="#eef5fb",
            font=("Arial", 10, "bold")
        ).grid(row=0, column=0, padx=5)

        date_var = tk.StringVar(
            value=current_date.strftime("%d-%m-%Y")
        )

        date_entry = tk.Entry(
            date_frame,
            textvariable=date_var,
            width=15,
            font=("Arial", 10),
            justify="center"
        )
        date_entry.grid(row=0, column=1, padx=5)

        def save_due_date():
            new_text = date_var.get().strip()

            try:
                new_date = datetime.strptime(new_text, "%d-%m-%Y")
            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Date is format me enter karein: DD-MM-YYYY",
                    parent=win
                )
                return

            if new_date.date() < datetime.now().date():
                answer = messagebox.askyesno(
                    "Confirm",
                    "Aap past date ko Due Date bana rahe hain. Kya aap continue karna chahte hain?",
                    parent=win
                )
                if not answer:
                    return

            formatted_date = new_date.strftime("%d-%m-%Y")

            try:
                result = self.db.issue_books.update_one(
                    {"_id": object_id},
                    {"$set": {"due_date": formatted_date}}
                )

                if result.matched_count == 0:
                    messagebox.showerror(
                        "Error",
                        "Record update nahi ho paya.",
                        parent=win
                    )
                    return

                messagebox.showinfo(
                    "Success",
                    f"Due Date successfully update ho gayi.\n\n"
                    f"Student: {record.get('student_name', '')}\n"
                    f"Book: {record.get('book_name', '')}\n"
                    f"New Due Date: {formatted_date}",
                    parent=win
                )

                win.destroy()
                self.load_data()
                self.clear()

            except Exception as e:
                messagebox.showerror(
                    "Error",
                    f"Due Date update karte waqt error:\n{e}",
                    parent=win
                )

        button_frame = tk.Frame(win, bg="#eef5fb")
        button_frame.pack(pady=18)

        tk.Button(
            button_frame,
            text="\u2713 Update Due Date",
            bg="#1976d2",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            width=18,
            command=save_due_date
        ).pack(side="left", padx=6)

        tk.Button(
            button_frame,
            text="Cancel",
            bg="#6c757d",
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            width=10,
            command=win.destroy
        ).pack(side="left", padx=6)

    # ==========================================
    # RETURN BOOK
    # ==========================================

    def return_book(self):

        if not self.selected_id:
            messagebox.showerror("Error", "Table se ek record select karein")
            return

        object_id = self.to_object_id(self.selected_id)

        if object_id is None:
            messagebox.showerror("Error", "Invalid Record ID")
            return

        record = self.db.issue_books.find_one({"_id": object_id})

        if not record:
            messagebox.showerror("Error", "Record nahi mila")
            return

        if record.get("status") == "Returned":
            messagebox.showinfo("Info", "Ye book pehle hi return ho chuki hai")
            return

        ret_date = datetime.now().strftime("%d-%m-%Y")

        try:
            self.db.issue_books.update_one(
                {"_id": object_id},
                {"$set": {"return_date": ret_date, "status": "Returned"}}
            )

            # Book ki available count wapas 1 badhao
            book_id = self.to_object_id(record.get("book_id"))

            if book_id:
                book = self.db.books.find_one({"_id": book_id})

                if book:
                    try:
                        available = int(book.get("available", 0))
                    except (ValueError, TypeError):
                        available = 0

                    self.db.books.update_one(
                        {"_id": book_id},
                        {"$set": {"available": str(available + 1)}}
                    )

            messagebox.showinfo("Success", "Book Returned Successfully!")

            self.clear()
            self.load_data()

        except Exception as e:
            messagebox.showerror("Error", f"Book return karte waqt error:\n{e}")


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()
    IssueReturnWindow(root)
    root.mainloop()