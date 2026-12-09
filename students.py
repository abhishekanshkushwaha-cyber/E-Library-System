# ==========================================
# students.py
# E-Library System
# Student with Active Search (MongoDB)
# ==========================================

import os
import sys

# Project root folder path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import messagebox, ttk

from bson.objectid import ObjectId
from bson.errors import InvalidId

from database import get_connection


# ==========================================
# MongoDB Connection
# ==========================================

db = get_connection()
students_collection = db["students"]


# ==========================================
# Student Window
# ==========================================

class StudentWindow:

    def __init__(self, root):

        self.root = root
        self.root.title("Student")
        self.root.geometry("1200x650")
        self.root.configure(bg="white")

        # ==========================================
        # Variables
        # ==========================================

        self.student_id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.roll_var = tk.StringVar()
        self.course_var = tk.StringVar()
        self.mobile_var = tk.StringVar()
        self.email_var = tk.StringVar()

        self.search_var = tk.StringVar()
        self.selected_id = None

        # ==========================================
        # Title
        # ==========================================

        tk.Label(
            self.root,
            text="Student",
            bg="#003366",
            fg="white",
            font=("Arial", 20, "bold"),
            pady=10
        ).pack(fill="x")

        # ==========================================
        # Left Frame
        # ==========================================

        left = tk.Frame(
            self.root,
            bd=2,
            relief="groove",
            bg="white"
        )

        left.place(
            x=10,
            y=60,
            width=420,
            height=570
        )

        labels = [
            "Student ID",
            "Student Name",
            "Roll Number",
            "Course",
            "Mobile",
            "Email"
        ]

        variables = [
            self.student_id_var,
            self.name_var,
            self.roll_var,
            self.course_var,
            self.mobile_var,
            self.email_var
        ]

        for i in range(len(labels)):

            tk.Label(
                left,
                text=labels[i],
                font=("Arial", 11, "bold"),
                bg="white"
            ).grid(
                row=i,
                column=0,
                padx=10,
                pady=15,
                sticky="w"
            )

            tk.Entry(
                left,
                textvariable=variables[i],
                width=25,
                font=("Arial", 11)
            ).grid(
                row=i,
                column=1,
                padx=10,
                pady=15
            )

        # ==========================================
        # Action Buttons
        # ==========================================

        btn_frame = tk.Frame(
            left,
            bg="white"
        )

        btn_frame.grid(
            row=7,
            columnspan=2,
            pady=30
        )

        tk.Button(
            btn_frame,
            text="Add",
            width=10,
            bg="green",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.add_student
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        tk.Button(
            btn_frame,
            text="Update",
            width=10,
            bg="blue",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.update_student
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Button(
            btn_frame,
            text="Delete",
            width=10,
            bg="red",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.delete_student
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        tk.Button(
            btn_frame,
            text="Clear",
            width=10,
            font=("Arial", 10, "bold"),
            command=self.clear
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        # ==========================================
        # Right Frame
        # ==========================================

        right = tk.Frame(
            self.root,
            bd=2,
            relief="groove",
            bg="white"
        )

        right.place(
            x=440,
            y=60,
            width=740,
            height=570
        )

        # ==========================================
        # Search Section
        # ==========================================

        search_frame = tk.Frame(
            right,
            bg="white",
            pady=10
        )

        search_frame.pack(fill="x")

        tk.Label(
            search_frame,
            text="Search Student Name:",
            font=("Arial", 11, "bold"),
            bg="white"
        ).pack(
            side="left",
            padx=10
        )

        tk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=25,
            font=("Arial", 11)
        ).pack(
            side="left",
            padx=10
        )

        tk.Button(
            search_frame,
            text="Search",
            bg="#003366",
            fg="white",
            width=10,
            font=("Arial", 9, "bold"),
            command=self.search_student
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            search_frame,
            text="Show All",
            bg="gray",
            fg="white",
            width=10,
            font=("Arial", 9, "bold"),
            command=self.load_students
        ).pack(
            side="left",
            padx=5
        )

        # ==========================================
        # Treeview
        # ==========================================

        columns = (
            "ID",
            "Name",
            "Roll No",
            "Course",
            "Mobile",
            "Email"
        )

        self.tree = ttk.Treeview(
            right,
            columns=columns,
            show="headings"
        )

        for col in columns:

            self.tree.heading(
                col,
                text=col
            )

            self.tree.column(
                col,
                width=110
            )

        # ==========================================
        # Scrollbar
        # ==========================================

        scrollbar = ttk.Scrollbar(
            right,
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
        # Select Row
        # ==========================================

        self.tree.bind(
            "<ButtonRelease-1>",
            self.get_data
        )

        # ==========================================
        # Load Students
        # ==========================================

        self.load_students()

    # ==========================================
    # ObjectId Helper
    # ==========================================

    def to_object_id(self, value):

        try:
            return ObjectId(str(value))

        except (InvalidId, TypeError):

            return None

    # ==========================================
    # Clear Inputs
    # ==========================================

    def clear(self):

        self.selected_id = None

        self.student_id_var.set("")
        self.name_var.set("")
        self.roll_var.set("")
        self.course_var.set("")
        self.mobile_var.set("")
        self.email_var.set("")

    # ==========================================
    # Load All Students
    # ==========================================

    def load_students(self):

        self.tree.delete(
            *self.tree.get_children()
        )

        try:

            rows = students_collection.find()

            for row in rows:

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        row.get("student_id", str(row["_id"])),
                        row.get("name", ""),
                        row.get("roll", ""),
                        row.get("course", ""),
                        row.get("mobile", ""),
                        row.get("email", "")
                    ),
                    tags=(str(row["_id"]),)
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Error loading data:\n{e}"
            )

    # ==========================================
    # Search Student
    # ==========================================

    def search_student(self):

        query = self.search_var.get().strip()

        if query == "":

            messagebox.showwarning(
                "Warning",
                "Please enter a student name to search!"
            )

            return

        self.tree.delete(
            *self.tree.get_children()
        )

        try:

            rows = students_collection.find(
                {
                    "$or": [
                        {"name": {"$regex": query, "$options": "i"}},
                        {"student_id": {"$regex": query, "$options": "i"}}
                    ]
                }
            )

            found = False

            for row in rows:

                found = True

                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        row.get("student_id", str(row["_id"])),
                        row.get("name", ""),
                        row.get("roll", ""),
                        row.get("course", ""),
                        row.get("mobile", ""),
                        row.get("email", "")
                    ),
                    tags=(str(row["_id"]),)
                )

            if not found:

                messagebox.showinfo(
                    "Not Found",
                    "No student found with this name!"
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Error during search:\n{e}"
            )

    # ==========================================
    # Get Selected Student
    # ==========================================

    def get_data(self, event):

        row = self.tree.focus()

        if not row:
            return

        data = self.tree.item(row)

        values = data.get("values", [])

        if values:

            data_tags = data.get("tags", [])
            self.selected_id = data_tags[0] if data_tags else None

            self.student_id_var.set(values[0])
            self.name_var.set(values[1])
            self.roll_var.set(values[2])
            self.course_var.set(values[3])
            self.mobile_var.set(values[4])
            self.email_var.set(values[5])

    # ==========================================
    # Add Student
    # ==========================================

    def add_student(self):

        student_id = self.student_id_var.get().strip()
        name = self.name_var.get().strip()
        roll = self.roll_var.get().strip()

        if student_id == "":
            messagebox.showerror("Error", "Student ID is required!")
            return

        if name == "" or roll == "":

            messagebox.showerror(
                "Error",
                "Student Name and Roll No are required!"
            )

            return

        try:

            existing = students_collection.find_one({"student_id": student_id})

            if existing:
                messagebox.showerror(
                    "Duplicate Student ID",
                    "This Student ID already exists. Please enter a different Student ID."
                )
                return

            student_data = {
                "student_id": student_id,
                "name": name,
                "roll": roll,
                "course": self.course_var.get().strip(),
                "mobile": self.mobile_var.get().strip(),
                "email": self.email_var.get().strip()
            }

            students_collection.insert_one(
                student_data
            )

            messagebox.showinfo(
                "Success",
                "Student Added Successfully!"
            )

            self.clear()
            self.load_students()

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Error adding student:\n{e}"
            )

    # ==========================================
    # Update Student
    # ==========================================

    def update_student(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Please select a student from the table to update!"
            )

            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Student ID!"
            )

            return

        student_id = self.student_id_var.get().strip()
        name = self.name_var.get().strip()
        roll = self.roll_var.get().strip()

        if student_id == "":
            messagebox.showerror("Error", "Student ID is required!")
            return

        if name == "" or roll == "":

            messagebox.showerror(
                "Error",
                "Student Name and Roll No are required!"
            )

            return

        try:

            duplicate = students_collection.find_one({
                "student_id": student_id,
                "_id": {"$ne": object_id}
            })

            if duplicate:
                messagebox.showerror(
                    "Duplicate Student ID",
                    "This Student ID is already assigned to another student."
                )
                return

            result = students_collection.update_one(
                {
                    "_id": object_id
                },
                {
                    "$set": {
                        "student_id": student_id,
                        "name": name,
                        "roll": roll,
                        "course": self.course_var.get().strip(),
                        "mobile": self.mobile_var.get().strip(),
                        "email": self.email_var.get().strip()
                    }
                }
            )

            if result.matched_count == 0:

                messagebox.showerror(
                    "Error",
                    "Student record not found!"
                )

                return

            messagebox.showinfo(
                "Success",
                "Student Updated Successfully!"
            )

            self.clear()
            self.load_students()

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Error updating student:\n{e}"
            )

    # ==========================================
    # Delete Student
    # ==========================================

    def delete_student(self):

        if self.selected_id is None:

            messagebox.showerror(
                "Error",
                "Please select a student from the table to delete!"
            )

            return

        answer = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this student?"
        )

        if not answer:
            return

        object_id = self.to_object_id(
            self.selected_id
        )

        if object_id is None:

            messagebox.showerror(
                "Error",
                "Invalid Student ID!"
            )

            return

        try:

            result = students_collection.delete_one(
                {
                    "_id": object_id
                }
            )

            if result.deleted_count == 0:

                messagebox.showerror(
                    "Error",
                    "Student record not found!"
                )

                return

            messagebox.showinfo(
                "Success",
                "Student Deleted Successfully!"
            )

            self.clear()
            self.load_students()

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Error deleting student:\n{e}"
            )


# ==========================================
# Main Execution
# ==========================================

if __name__ == "__main__":

    try:

        root = tk.Tk()

        app = StudentWindow(root)

        root.mainloop()

    except Exception as e:

        messagebox.showerror(
            "Application Error",
            f"Application could not be started:\n{e}"
        )