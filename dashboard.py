# ==========================================
# dashboard.py
# E-Library System
#
# NOTE: Is file ke saath extra_views.py
# (same folder me) hona zaroori hai.
# ==========================================

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
from datetime import datetime, timedelta

from database import get_connection, create_database
from extra_views import ExtraViewsMixin

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


# ==========================================
# SETTINGS
# ==========================================

DEPARTMENTS = [
    "Computer Science",
    "Information Technology",
    "Mechanical",
    "Civil",
    "Electrical",
    "Electronics",
    "Commerce",
    "Arts",
    "Science",
    "Management"
]

COURSES_BY_DEPARTMENT = {
    "Computer Science": [
        "BCA",
        "MCA",
        "B.Tech CSE",
        "M.Tech CSE"
    ],
    "Information Technology": [
        "BCA (IT)",
        "B.Tech IT",
        "MCA"
    ],
    "Mechanical": [
        "Diploma Mechanical",
        "B.Tech Mechanical",
        "M.Tech Mechanical"
    ],
    "Civil": [
        "Diploma Civil",
        "B.Tech Civil",
        "M.Tech Civil"
    ],
    "Electrical": [
        "Diploma Electrical",
        "B.Tech Electrical",
        "M.Tech Electrical"
    ],
    "Electronics": [
        "Diploma Electronics",
        "B.Tech Electronics",
        "M.Tech Electronics"
    ],
    "Commerce": [
        "B.Com",
        "M.Com",
        "BBA"
    ],
    "Arts": [
        "BA",
        "MA"
    ],
    "Science": [
        "B.Sc",
        "M.Sc"
    ],
    "Management": [
        "BBA",
        "MBA"
    ]
}

BOOKS_BY_DEPARTMENT = {
    "Computer Science": [
        ("Introduction to Algorithms", "Thomas H. Cormen", "Algorithms"),
        ("Data Structures Using C", "Yashwant Kanetkar", "Data Structures"),
        ("Operating System Concepts", "Abraham Silberschatz", "Operating Systems"),
        ("Computer Networks", "Andrew S. Tanenbaum", "Computer Networks"),
        ("Object Oriented Programming with C++", "Bjarne Stroustrup", "Object Oriented Programming"),
        ("Python Programming", "E. Balagurusamy", "Python Programming"),
        ("Database Management System", "Raghu Ramakrishnan", "Database Management"),
        ("Compiler Design", "Alfred V. Aho", "Compiler Design")
    ],
    "Information Technology": [
        ("Web Technology and Development", "Deitel & Deitel", "Web Development"),
        ("Cloud Computing Fundamentals", "Tanenbaum & Bos", "Cloud Computing"),
        ("Cyber Security Essentials", "William Stallings", "Cyber Security"),
        ("Data Structures and Algorithms in Python", "Michael T. Goodrich", "Data Structures"),
        ("Java Programming", "Herbert Schildt", "Java Programming"),
        ("Software Engineering", "Ian Sommerville", "Software Engineering"),
        ("Database Systems", "Raghu Ramakrishnan", "Database Management"),
        ("Mobile Application Development", "Barry Burd", "Mobile Development")
    ],
    "Mechanical": [
        ("Engineering Mechanics", "R. S. Khurmi", "Engineering Mechanics"),
        ("Thermodynamics", "P. K. Nag", "Thermodynamics"),
        ("Fluid Mechanics", "R. K. Rajput", "Fluid Mechanics"),
        ("Manufacturing Processes", "P. C. Sharma", "Manufacturing"),
        ("Machine Design", "V. B. Bhandari", "Machine Design"),
        ("Heat Transfer", "J. P. Holman", "Heat Transfer"),
        ("Theory of Machines", "S. S. Rattan", "Theory of Machines"),
        ("Automobile Engineering", "Kripal Singh", "Automobile Engineering")
    ],
    "Civil": [
        ("Strength of Materials", "R. K. Bansal", "Structural Engineering"),
        ("Building Materials", "S. K. Duggal", "Building Materials"),
        ("Surveying", "B. C. Punmia", "Surveying"),
        ("Concrete Technology", "M. S. Shetty", "Concrete Technology"),
        ("Fluid Mechanics", "Modi & Seth", "Fluid Mechanics"),
        ("Structural Analysis", "R. C. Hibbeler", "Structural Analysis"),
        ("Soil Mechanics", "Gopal Ranjan", "Geotechnical Engineering"),
        ("Environmental Engineering", "S. K. Garg", "Environmental Engineering")
    ],
    "Electrical": [
        ("Basic Electrical Engineering", "V. K. Mehta", "Electrical Engineering"),
        ("Electrical Machines", "P. S. Bimbhra", "Electrical Machines"),
        ("Power Systems", "C. L. Wadhwa", "Power Systems"),
        ("Control Systems", "I. J. Nagrath", "Control Systems"),
        ("Power Electronics", "P. S. Bimbhra", "Power Electronics"),
        ("Electrical Measurements", "A. K. Sawhney", "Measurements"),
        ("Network Analysis", "M. E. Van Valkenburg", "Circuit Theory"),
        ("Digital Electronics", "R. P. Jain", "Digital Electronics")
    ],
    "Electronics": [
        ("Electronic Devices and Circuits", "Salivahanan", "Electronic Devices"),
        ("Microprocessors", "Ramesh S. Gaonkar", "Microprocessors"),
        ("Digital Electronics", "M. Morris Mano", "Digital Electronics"),
        ("Communication Systems", "Simon Haykin", "Communication"),
        ("Signals and Systems", "Alan V. Oppenheim", "Signals and Systems"),
        ("Embedded Systems", "Raj Kamal", "Embedded Systems"),
        ("VLSI Design", "S. M. Sze", "VLSI"),
        ("Control Engineering", "Dorf & Bishop", "Control Systems")
    ],
    "Commerce": [
        ("Financial Accounting", "T. S. Grewal", "Accounting"),
        ("Business Economics", "H. L. Ahuja", "Economics"),
        ("Business Law", "M. C. Kuchhal", "Business Law"),
        ("Marketing Management", "Philip Kotler", "Marketing"),
        ("Financial Management", "I. M. Pandey", "Finance"),
        ("Cost Accounting", "M. N. Arora", "Cost Accounting"),
        ("Business Statistics", "S. P. Gupta", "Statistics"),
        ("Human Resource Management", "K. Aswathappa", "Human Resources")
    ],
    "Arts": [
        ("Indian History", "Bipan Chandra", "History"),
        ("Indian Political System", "M. Laxmikanth", "Political Science"),
        ("Introduction to Sociology", "Anthony Giddens", "Sociology"),
        ("Fundamentals of Psychology", "Robert Feldman", "Psychology"),
        ("Physical Geography", "Savindra Singh", "Geography"),
        ("Indian Philosophy", "S. Radhakrishnan", "Philosophy"),
        ("English Literature", "Edward Albert", "English Literature"),
        ("Public Administration", "Avasthi & Maheshwari", "Public Administration")
    ],
    "Science": [
        ("Concepts of Physics", "H. C. Verma", "Physics"),
        ("Fundamentals of Chemistry", "P. Bahadur", "Chemistry"),
        ("Higher Algebra", "Hall & Knight", "Mathematics"),
        ("Calculus", "Thomas Finney", "Mathematics"),
        ("Organic Chemistry", "Morrison & Boyd", "Organic Chemistry"),
        ("Cell Biology", "Gerald Karp", "Biology"),
        ("Classical Mechanics", "Herbert Goldstein", "Mechanics"),
        ("Environmental Science", "Erach Bharucha", "Environmental Science")
    ],
    "Management": [
        ("Principles of Management", "Harold Koontz", "Management"),
        ("Organizational Behavior", "Stephen P. Robbins", "Organizational Behavior"),
        ("Marketing Management", "Philip Kotler", "Marketing"),
        ("Human Resource Management", "Gary Dessler", "Human Resources"),
        ("Financial Management", "I. M. Pandey", "Finance"),
        ("Operations Management", "Jay Heizer", "Operations Management"),
        ("Business Research Methods", "William Zikmund", "Research Methods"),
        ("Strategic Management", "Fred R. David", "Strategic Management")
    ]
}


# ==========================================
# DEFAULT PUBLISHERS FOR ALL PREDEFINED BOOKS
# ==========================================
# BOOKS_BY_DEPARTMENT me title/author/category already defined hain.
# Neeche unhi predefined books ke liye default publisher diye gaye hain,
# taaki Book Title select karte hi Author, Category aur Publisher
# automatically fill ho jaye.

DEFAULT_PUBLISHERS = {
    # Computer Science
    "Introduction to Algorithms": "MIT Press",
    "Data Structures Using C": "BPB Publications",
    "Operating System Concepts": "Wiley",
    "Computer Networks": "Pearson",
    "Object Oriented Programming with C++": "Addison-Wesley",
    "Python Programming": "McGraw Hill",
    "Database Management System": "McGraw Hill",
    "Compiler Design": "Pearson",

    # Information Technology
    "Web Technology and Development": "Pearson",
    "Cloud Computing Fundamentals": "Pearson",
    "Cyber Security Essentials": "Wiley",
    "Data Structures and Algorithms in Python": "Wiley",
    "Java Programming": "McGraw Hill",
    "Software Engineering": "Pearson",
    "Database Systems": "McGraw Hill",
    "Mobile Application Development": "Pearson",

    # Mechanical
    "Engineering Mechanics": "S. Chand",
    "Thermodynamics": "New Age International",
    "Fluid Mechanics": "S. Chand",
    "Manufacturing Processes": "S. Chand",
    "Machine Design": "McGraw Hill",
    "Heat Transfer": "McGraw Hill",
    "Theory of Machines": "McGraw Hill",
    "Automobile Engineering": "Khanna Publishers",

    # Civil
    "Strength of Materials": "Laxmi Publications",
    "Building Materials": "New Age International",
    "Surveying": "Laxmi Publications",
    "Concrete Technology": "McGraw Hill",
    "Structural Analysis": "Pearson",
    "Soil Mechanics": "PHI Learning",
    "Environmental Engineering": "Khanna Publishers",

    # Electrical
    "Basic Electrical Engineering": "McGraw Hill",
    "Electrical Machines": "McGraw Hill",
    "Power Systems": "McGraw Hill",
    "Control Systems": "McGraw Hill",
    "Power Electronics": "McGraw Hill",
    "Electrical Measurements": "S. Chand",
    "Network Analysis": "Prentice Hall",
    "Digital Electronics": "McGraw Hill",

    # Electronics
    "Electronic Devices and Circuits": "McGraw Hill",
    "Microprocessors": "Pearson",
    "Digital Electronics": "Pearson",
    "Communication Systems": "Wiley",
    "Signals and Systems": "Pearson",
    "Embedded Systems": "McGraw Hill",
    "VLSI Design": "McGraw Hill",
    "Control Engineering": "Wiley",

    # Commerce
    "Financial Accounting": "S. Chand",
    "Business Economics": "S. Chand",
    "Business Law": "S. Chand",
    "Marketing Management": "Pearson",
    "Financial Management": "Vikas Publishing House",
    "Cost Accounting": "S. Chand",
    "Business Statistics": "S. Chand",
    "Human Resource Management": "McGraw Hill",

    # Arts
    "Indian History": "Penguin Books",
    "Indian Political System": "McGraw Hill",
    "Introduction to Sociology": "Polity Press",
    "Fundamentals of Psychology": "McGraw Hill",
    "Physical Geography": "S. Chand",
    "Indian Philosophy": "Oxford University Press",
    "English Literature": "Oxford University Press",
    "Public Administration": "Laxmi Publications",

    # Science
    "Concepts of Physics": "Bharati Bhawan",
    "Fundamentals of Chemistry": "Pearson",
    "Higher Algebra": "S. Chand",
    "Calculus": "Pearson",
    "Organic Chemistry": "Pearson",
    "Cell Biology": "Wiley",
    "Classical Mechanics": "Pearson",
    "Environmental Science": "Pearson",

    # Management
    "Principles of Management": "McGraw Hill",
    "Organizational Behavior": "Pearson",
    "Human Resource Management": "Pearson",
    "Operations Management": "Pearson",
    "Business Research Methods": "Cengage",
    "Strategic Management": "Pearson"
}


# ==========================================
# DASHBOARD
# ==========================================

class Dashboard(ExtraViewsMixin):
    
    def __init__(self, root, role="admin"):

        self.root = root

        self.user_role = role

        try:
            create_database()
            self.db = get_connection()

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Unable to connect to the database.\n\n{e}"
            )
            return

        self.root.title("E-Library System")

        # Window normal resize/minimize/maximize/restore support
        self.root.resizable(True, True)
        self.root.minsize(900, 650)

        # Normal (chhota) size
        self.normal_geometry = "1100x700+100+50"
        self.root.geometry(self.normal_geometry)

        # Windows ka native maximize use karein.
        # Isse Windows Taskbar visible rahegi aur
        # title-bar ke Minimize / Maximize / Restore / Close buttons
        # normal tarike se kaam karenge.
        self.maximize_window()

        self.root.configure(bg="#eef5fb")

        self.create_header()
        self.create_sidebar()

        # F11 dabane se window bada/chhota (fullscreen/normal) toggle hoga
        self.root.bind('<F11>', self.toggle_fullscreen)

        self.content_frame = tk.Frame(
            self.root,
            bg="#eef5fb"
        )

        self.content_frame.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_home()

    # ==========================================
    # MAXIMIZE WINDOW
    # ==========================================
    # Pehle Windows ka apna real "maximize" (state='zoomed')
    # try karte hain -- isse title bar ka icon bhi sahi (restore
    # icon) dikhega. Agar wo kaam na kare, tabhi hum khud manually
    # window ko screen jitna bada kar dete hain (fallback).

    def maximize_window(self):

        # Windows ka native maximize use karein.
        # Manual screen-size geometry use nahi kar rahe hain,
        # kyunki usse Taskbar cover ho sakti hai.
        try:
            self.root.state("zoomed")
        except tk.TclError:
            # Fallback: normal resizable window
            self.root.state("normal")
            self.root.geometry(self.normal_geometry)

        self.root.update_idletasks()
        self.is_maximized = True

    # ==========================================
    # TOGGLE FULLSCREEN (F11)
    # ==========================================

    def toggle_fullscreen(self, event=None):

        if getattr(self, "is_maximized", True):

            # Chhote (normal) size par le aayein
            try:
                self.root.state('normal')
            except tk.TclError:
                pass

            self.root.geometry(self.normal_geometry)
            self.is_maximized = False

        else:

            # Wapas maximize kar dein
            self.maximize_window()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        header = tk.Frame(
            self.root,
            bg="#003366",
            height=75
        )

        header.pack(
            side="top",
            fill="x"
        )

        header.pack_propagate(False)

        tk.Label(
            header,
            text="📚 E-Library System",
            font=("Arial", 22, "bold"),
            bg="#003366",
            fg="white"
        ).pack(
            side="left",
            padx=25
        )

    # ==========================================
    # SIDEBAR
    # ==========================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg="#102a43",
            width=220
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="MENU",
            font=("Arial", 15, "bold"),
            bg="#102a43",
            fg="white"
        ).pack(
            pady=(10, 6)
        )

        buttons = [
            ("🏠 Dashboard", self.show_home),
            ("📚 Books", self.show_books),
            ("📂 Categories", self.show_categories),
            ("✍ Authors", self.show_authors),
            ("🏢 Publishers", self.show_publishers),
            ("👨‍🎓 Students", self.show_students),
            ("📖 Issue / Return", self.show_issue_return),
            ("🔎 Search", self.show_search),

            # Naye modules (extra_views.py se)
            ("👨‍💼 Staff", self.show_staff),
            
             # NEW - Staff Account Approval
            ("✅ Staff Approval", self.show_staff_approval),

            ("💰 Fine", self.show_fine),
            ("📚 Reservation", self.show_reservation),
            ("🔔 Notifications", self.show_notifications),
            ("📊 Reports", self.show_reports),
            ("💾 Backup / Restore", self.show_backup_restore),
            ("⚙ Settings", self.show_settings),

            ("🚪 Logout", self.logout)
            
        ]
         # ==========================================
        # STAFF ACCESS PERMISSIONS
        # ==========================================

        if self.user_role == "staff":

            restricted_buttons = {
                "👨‍💼 Staff",
                "✅ Staff Approval",
                "💾 Backup / Restore",
                "⚙ Settings"
            }

            buttons = [
                (text, command)
                for text, command in buttons
                if text not in restricted_buttons
            ]

        for text, command in buttons:

            tk.Button(
                self.sidebar,
                text=text,
                font=("Arial", 10, "bold"),
                bg="#163f5f",
                fg="white",
                activebackground="#245b82",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=15,
                pady=3,
                command=command
            ).pack(
                fill="x",
                padx=10,
                pady=2
            )

    # ==========================================
    # CLEAR CONTENT
    # ==========================================

    def clear_content(self):

        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
                # ==========================================
    # ADMIN PERMISSION CHECK
    # ==========================================

    def require_admin(self):

        if self.user_role != "admin":

            messagebox.showerror(
                "Access Denied",
                "Only Admin can access this feature."
            )

            return False

        return True

    # ==========================================
    # STAFF ACCOUNT APPROVAL
    # ==========================================

    def show_staff_approval(self):

        if not self.require_admin():
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="Staff Account Approval",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        columns = (
            "name",
            "username",
            "email",
            "status"
        )

        tree = ttk.Treeview(
            self.content_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:

            tree.heading(
                column,
                text=column.title()
            )

            tree.column(
                column,
                width=160
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # ======================================
        # LOAD PENDING REQUESTS
        # ======================================

        def load_requests():

            for item in tree.get_children():
                tree.delete(item)

            try:

                accounts = self.db[
                    "staff_accounts"
                ].find({
                    "status": "pending"
                })

                for staff in accounts:

                    tree.insert(
                        "",
                        "end",
                        iid=str(staff["_id"]),
                        values=(
                            staff.get("name", ""),
                            staff.get("username", ""),
                            staff.get("email", ""),
                            staff.get("status", "")
                        )
                    )

            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        # ======================================
        # APPROVE / REJECT
        # ======================================

        def change_status(status):

            if not self.require_admin():
                return

            selected = tree.selection()

            if not selected:

                messagebox.showwarning(
                    "Warning",
                    "Please select a Staff Account."
                )

                return

            try:

                from bson import ObjectId

                account_id = ObjectId(
                    selected[0]
                )

                result = self.db[
                    "staff_accounts"
                ].update_one(
                    {
                        "_id": account_id,
                        "status": "pending"
                    },
                    {
                        "$set": {
                            "status": status
                        }
                    }
                )

                if result.modified_count:

                    messagebox.showinfo(
                        "Success",
                        f"Staff Account {status} successfully."
                    )

                else:

                    messagebox.showwarning(
                        "Information",
                        "Account is no longer pending."
                    )

                load_requests()

            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        # ======================================
        # BUTTONS
        # ======================================

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Approve",
            bg="#2e7d32",
            fg="white",
            width=15,
            command=lambda: change_status(
                "approved"
            )
        ).pack(
            side="left",
            padx=10
        )

        tk.Button(
            button_frame,
            text="Reject",
            bg="#d32f2f",
            fg="white",
            width=15,
            command=lambda: change_status(
                "rejected"
            )
        ).pack(
            side="left",
            padx=10
        )

        tk.Button(
            button_frame,
            text="Refresh",
            bg="#1976d2",
            fg="white",
            width=15,
            command=load_requests
        ).pack(
            side="left",
            padx=10
        )

        load_requests()

    # ==========================================
    # FINE - ADDITIONAL SUMMARY TABLE
    # ==========================================

    def show_fine(self):

        # Original Fine Management page.
        # No additional Fine Summary table is added.
        super().show_fine()

    # ==========================================
    # HOME
    # ==========================================

    def show_home(self):

        self.clear_content()

        if PIL_AVAILABLE:

            try:

                background_source = Image.open(
                    "assets/library_banner.png"
                )

                background_resized = background_source.resize(
                    (1100, 650)
                )

                self.home_background_photo = ImageTk.PhotoImage(
                    background_resized
                )

                background_label = tk.Label(
                    self.content_frame,
                    image=self.home_background_photo
                )

                background_label.place(
                    x=0,
                    y=0,
                    relwidth=1,
                    relheight=1
                )

            except Exception:
                pass

        try:

            total_books = 0
            total_titles = 0

            for book in self.db["books"].find():

                total_titles += 1

                try:
                    total_books += int(
                        book.get("quantity", 0)
                    )
                except (ValueError, TypeError):
                    pass

            total_students = self.db[
                "students"
            ].count_documents({})

            total_authors = self.db[
                "authors"
            ].count_documents({})

            total_publishers = self.db[
                "publishers"
            ].count_documents({})

            total_categories = self.db[
                "categories"
            ].count_documents({})

            total_staff = self.db[
                "staff"
            ].count_documents({})

            active_reservations = self.db[
                "reservations"
            ].count_documents({
                "status": "Reserved"
            })

            unread_notifications = self.db[
                "notifications"
            ].count_documents({
                "is_read": {"$ne": True}
            })

            issued_books = self.db[
                "issue_records"
            ].count_documents({
                "status": "Issued"
            })

            overdue_books = len(
                self._overdue_records()
            )

            backup_collections = len([
                name
                for name in self.db.list_collection_names()
                if not name.startswith("system.")
            ])

            fine_per_day = self.get_fine_per_day()

            fine_result = list(
                self.db["issue_records"].aggregate([
                    {
                        "$group": {
                            "_id": None,
                            "total": {
                                "$sum": "$fine"
                            }
                        }
                    }
                ])
            )

            total_fine = 0

            if fine_result:

                total_fine = (
                    fine_result[0].get(
                        "total",
                        0
                    ) or 0
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

            total_books = 0
            total_titles = 0
            total_students = 0
            total_authors = 0
            total_publishers = 0
            total_categories = 0
            total_staff = 0
            active_reservations = 0
            unread_notifications = 0
            issued_books = 0
            overdue_books = 0
            backup_collections = 0
            fine_per_day = 5
            total_fine = 0

        available_books = max(
            0,
            total_books - issued_books
        )

        tk.Label(
            self.content_frame,
            text="Dashboard",
            font=("Arial", 25, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(
            anchor="w",
            padx=30,
            pady=(18, 6)
        )

        cards_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        cards_frame.pack(
            fill="x",
            padx=20
        )

        # Har card sidebar ke ek section se juda hai.
        # Card par click karne se wahi section khulta hai.
        cards = [

            # Row 1
            ("📚 Total Books", total_books, self.show_books),
            ("✅ Available", available_books, self.show_books),
            ("📖 Issued", issued_books, self.show_issue_return),
            ("👨‍🎓 Students", total_students, self.show_students),

            # Row 2
            ("✍ Authors", total_authors, self.show_authors),
            ("🏢 Publishers", total_publishers, self.show_publishers),
            ("📂 Categories", total_categories, self.show_categories),
            ("💰 Fine Collection", f"₹ {total_fine:.2f}", self.show_fine),

            # Row 3
            ("👨‍💼 Staff", total_staff, self.show_staff),
            ("📌 Reservations", active_reservations, self.show_reservation),
            ("🔔 Unread Alerts", unread_notifications, self.show_notifications),
            ("⏰ Overdue Books", overdue_books, self.show_fine),

            # Row 4
            ("📊 Reports", "5 Types", self.show_reports),
            ("💾 Backup / Restore", f"{backup_collections} Collections", self.show_backup_restore),
            ("⚙ Settings", f"₹ {fine_per_day} / day", self.show_settings),
            ("🔎 Search Books", total_titles, self.show_search)
        ]

        for index, (title, value, command) in enumerate(cards):

            self.create_card(
                cards_frame,
                title,
                value,
                index % 4,
                row=index // 4,
                command=command,
                height=92
            )

        welcome = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        welcome.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=(8, 14)
        )

        tk.Label(
            welcome,
            text="Welcome to E-Library System",
            font=("Arial", 16, "bold"),
            bg="white",
            fg="#003366"
        ).pack(
            pady=(8, 2)
        )

        tk.Label(
            welcome,
            text=(
                "Click any box to open that section "
                "or use the left menu."
            ),
            font=("Arial", 11),
            bg="white"
        ).pack()

    # ==========================================
    # CARD
    # ==========================================

    def create_card(
        self,
        parent,
        title,
        value,
        column,
        row=0,
        command=None,
        height=110
    ):

        card = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief="solid",
            height=height
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=6,
            sticky="nsew"
        )

        card.grid_propagate(False)
        card.pack_propagate(False)

        parent.grid_columnconfigure(
            column,
            weight=1,
            uniform="cards"
        )

        title_label = tk.Label(
            card,
            text=title,
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#555555"
        )

        title_label.pack(
            pady=(16 if height >= 100 else 12, 4)
        )

        value_text = str(value)

        # Text wali value (jaise "12 Collections") ke liye chhota font,
        # sirf numbers/amount ke liye bada font
        value_size = 22 if (
            len(value_text) <= 8
            and not any(ch.isalpha() for ch in value_text)
        ) else 15

        value_label = tk.Label(
            card,
            text=value_text,
            font=("Arial", value_size, "bold"),
            bg="white",
            fg="#003366"
        )

        value_label.pack()

        if command:

            widgets = (card, title_label, value_label)

            def on_enter(event=None):
                for widget in widgets:
                    widget.configure(bg="#e6f0fa")

            def on_leave(event=None):
                for widget in widgets:
                    widget.configure(bg="white")

            for widget in widgets:

                widget.configure(cursor="hand2")

                widget.bind(
                    "<Button-1>",
                    lambda event: command()
                )

                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)

    # ==========================================
    # BACKUP / RESTORE - TABLE WITH ROWS & COLUMNS
    # ==========================================

    def show_backup_restore(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="💾 Backup / Restore",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        button_frame.pack(pady=(0, 8))

        tk.Label(
            self.content_frame,
            text="Backup me saari collections (Books, Students, Issue records, Staff, Settings...) ek .json file me save hoti hain.",
            font=("Arial", 10),
            bg="#eef5fb",
            fg="#555555"
        ).pack(
            pady=(0, 5)
        )

        # ==========================================
        # TABLE - BOX / GRID STYLE
        # ==========================================

        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        table_outer.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(8, 15)
        )

        table_canvas = tk.Canvas(
            table_outer,
            bg="white",
            highlightthickness=0
        )

        vertical_scroll = ttk.Scrollbar(
            table_outer,
            orient="vertical",
            command=table_canvas.yview
        )

        table_canvas.configure(
            yscrollcommand=vertical_scroll.set
        )

        vertical_scroll.pack(
            side="right",
            fill="y"
        )

        table_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        table_inner = tk.Frame(
            table_canvas,
            bg="white"
        )

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            width = max(event.width, 900)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        columns = [
            ("Collection", 420),
            ("Documents", 220)
        ]

        for col_index, (heading, width) in enumerate(columns):

            table_inner.grid_columnconfigure(
                col_index,
                minsize=width,
                weight=1
            )

            header = tk.Label(
                table_inner,
                text=heading,
                bg="#d9eaf7",
                fg="#222222",
                font=("Arial", 10, "bold"),
                relief="solid",
                bd=1,
                padx=5,
                pady=7,
                anchor="center"
            )

            header.grid(
                row=0,
                column=col_index,
                sticky="nsew"
            )

        def load_collections():

            for widget in table_inner.grid_slaves():
                info = widget.grid_info()
                if int(info.get("row", 0)) > 0:
                    widget.destroy()

            try:
                collections = sorted(
                    [
                        name
                        for name in self.db.list_collection_names()
                        if not name.startswith("system.")
                    ]
                )

                for row_index, collection_name in enumerate(
                    collections,
                    start=1
                ):

                    try:
                        document_count = self.db[
                            collection_name
                        ].count_documents({})
                    except Exception:
                        document_count = 0

                    values = (
                        collection_name,
                        document_count
                    )

                    for col_index, value in enumerate(values):

                        cell = tk.Label(
                            table_inner,
                            text=str(value),
                            bg="white",
                            fg="#222222",
                            font=("Arial", 10),
                            relief="solid",
                            bd=1,
                            padx=6,
                            pady=6,
                            anchor="w" if col_index == 0 else "center"
                        )

                        cell.grid(
                            row=row_index,
                            column=col_index,
                            sticky="nsew"
                        )

                table_inner.update_idletasks()
                update_table_scrollregion()

            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    f"Unable to load collections.\n\n{e}"
                )

        # ==========================================
        # BACKUP NOW
        # ==========================================

        def backup_now():

            file = filedialog.asksaveasfilename(
                title="Save Library Backup",
                defaultextension=".json",
                filetypes=[
                    ("JSON File", "*.json")
                ],
                initialfile="library_backup.json"
            )

            if not file:
                return

            try:
                from bson.json_util import dumps

                backup_data = {}

                for collection_name in self.db.list_collection_names():

                    if collection_name.startswith("system."):
                        continue

                    backup_data[collection_name] = list(
                        self.db[collection_name].find()
                    )

                with open(
                    file,
                    "w",
                    encoding="utf-8"
                ) as f:
                    f.write(
                        dumps(
                            backup_data,
                            indent=4
                        )
                    )

                messagebox.showinfo(
                    "Success",
                    "Backup created successfully."
                )

            except Exception as e:

                messagebox.showerror(
                    "Backup Error",
                    f"Backup failed.\n\n{e}"
                )

        # ==========================================
        # RESTORE BACKUP
        # ==========================================

        def restore_backup():

            file = filedialog.askopenfilename(
                title="Select Library Backup",
                filetypes=[
                    ("JSON File", "*.json")
                ]
            )

            if not file:
                return

            if not messagebox.askyesno(
                "Confirm Restore",
                "Restore backup karne se existing backup-related data replace ho sakta hai.\n\nDo you want to continue?"
            ):
                return

            try:
                from bson.json_util import loads

                with open(
                    file,
                    "r",
                    encoding="utf-8"
                ) as f:
                    backup_data = loads(f.read())

                if not isinstance(backup_data, dict):
                    raise ValueError("Invalid backup file format.")

                for collection_name, documents in backup_data.items():

                    if collection_name.startswith("system."):
                        continue

                    collection = self.db[collection_name]
                    collection.delete_many({})

                    if documents:
                        collection.insert_many(documents)

                load_collections()

                messagebox.showinfo(
                    "Success",
                    "Backup restored successfully."
                )

            except Exception as e:

                messagebox.showerror(
                    "Restore Error",
                    f"Restore failed.\n\n{e}"
                )

        # ==========================================
        # BUTTONS
        # ==========================================

        tk.Button(
            button_frame,
            text="💾 Backup Now",
            font=("Arial", 11, "bold"),
            bg="#1976d2",
            fg="white",
            width=16,
            command=backup_now
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="☁ Restore Backup",
            font=("Arial", 11, "bold"),
            bg="#ff8c00",
            fg="white",
            width=16,
            command=restore_backup
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=("Arial", 11, "bold"),
            bg="#607d8b",
            fg="white",
            width=16,
            command=load_collections
        ).pack(
            side="left",
            padx=6
        )

        load_collections()

    # ==========================================
    # BOOKS
    # ==========================================

    def show_books(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📚 Books",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=15)

        form = tk.Frame(self.content_frame, bg="#eef5fb")
        form.pack(fill="x", padx=25)

        # ==========================================
        # DEPARTMENT - FIRST
        # ==========================================

        tk.Label(form, text="Department:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )

        department_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        department_combo.grid(row=0, column=1, padx=5)

        # Departments database se load honge, agar database empty ho
        # to dashboard ke default departments use honge.
        def load_departments():
            try:
                db_departments = [
                    d.get("department_name", "").strip()
                    for d in self.db["departments"].find().sort("department_name", 1)
                    if d.get("department_name", "").strip()
                ]

                # "Search" option sabse pehle rahegi aur default selected rahegi.
                # Search selected hone par koi books table nahi dikhegi.
                values = ["Search"] + sorted(set(DEPARTMENTS) | set(db_departments))
                department_combo["values"] = values

                if values:
                    department_combo.current(0)
                    load_books_for_department()

            except Exception as e:
                department_combo["values"] = ["Search"] + DEPARTMENTS
                department_combo.current(0)
                load_books_for_department()
                messagebox.showerror(
                    "Department Error",
                    f"Unable to load departments.\n\n{e}"
                )

        # ==========================================
        # BOOK TITLE
        # ==========================================

        tk.Label(form, text="Book Title:").grid(
            row=1, column=0, padx=5, pady=5, sticky="w"
        )

        title_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        title_combo.grid(row=1, column=1, padx=5)

        # ==========================================
        # AUTHOR
        # ==========================================

        tk.Label(form, text="Author:").grid(
            row=1, column=2, padx=5
        )

        author_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        author_combo.grid(row=1, column=3, padx=5)

        # ==========================================
        # CATEGORY
        # ==========================================

        tk.Label(form, text="Category:").grid(
            row=2, column=0, padx=5, pady=8, sticky="w"
        )

        category_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        category_combo.grid(row=2, column=1, padx=5)

        # ==========================================
        # PUBLISHER
        # ==========================================

        tk.Label(form, text="Publisher:").grid(
            row=2, column=2, padx=5, pady=8
        )

        publisher_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        publisher_combo.grid(row=2, column=3, padx=5)

        def load_publishers():
            try:
                publishers = [
                    p.get("publisher_name", "").strip()
                    for p in self.db["publishers"].find().sort(
                        "publisher_name", 1
                    )
                    if p.get("publisher_name", "").strip()
                ]

                # Predefined books ke publishers bhi dropdown me available rahenge.
                all_publishers = set(publishers) | set(DEFAULT_PUBLISHERS.values())
                publisher_combo["values"] = sorted(all_publishers)

            except Exception as e:
                publisher_combo["values"] = []
                messagebox.showerror(
                    "Publisher Error",
                    f"Unable to load publishers.\n\n{e}"
                )

        # ==========================================
        # QUANTITY
        # ==========================================

        tk.Label(form, text="Quantity:").grid(
            row=3, column=0, padx=5, pady=8, sticky="w"
        )

        quantity_entry = tk.Entry(form, width=22)
        quantity_entry.insert(0, "1")
        quantity_entry.grid(row=3, column=1, padx=5)

        # ==========================================
        # GET BOOK DETAILS FROM SELECTED TITLE
        # ==========================================

        def get_book_details(title):

            # Pehle department-wise predefined 8 books check karein.
            department = department_combo.get().strip()

            for book_title, author, category in BOOKS_BY_DEPARTMENT.get(department, []):
                if book_title == title:
                    return (
                        author,
                        category,
                        DEFAULT_PUBLISHERS.get(book_title, "")
                    )

            # Agar existing MongoDB book hai to uski details lein.
            book = self.db["books"].find_one({
                "book_name": title,
                "department": department
            })

            if book:
                return (
                    book.get("author", ""),
                    book.get("category", ""),
                    book.get("publisher", "")
                )

            return "", "", ""

        # ==========================================
        # DEPARTMENT CHANGE
        # ==========================================

        def load_books_for_department(event=None):

            department = department_combo.get().strip()

            title_combo.set("")
            author_combo.set("")
            category_combo.set("")
            publisher_combo.set("")
            title_combo["values"] = []

            # Default "Search" option par books table hide rahegi.
            if department == "Search" or not department:
                table_frame.pack_forget()
                return

            # Kisi bhi actual department ko select karte hi existing table wapas dikhegi.
            table_frame.pack(
                fill="both",
                expand=True,
                padx=25,
                pady=10
            )

            try:
                # Default 8 books for selected department
                titles = [
                    item[0]
                    for item in BOOKS_BY_DEPARTMENT.get(department, [])
                ]

                # MongoDB me pehle se saved same-department books bhi add karein
                existing_titles = [
                    book.get("book_name", "")
                    for book in self.db["books"].find({
                        "department": department
                    })
                    if book.get("book_name", "")
                ]

                titles = sorted(set(titles + existing_titles))
                title_combo["values"] = titles

                # Author aur Category tabhi aayenge jab Book Title select hoga.
                author_combo["values"] = []
                category_combo["values"] = []

                # Selected department ki books table me dikhayein.
                load_books()

            except Exception as e:
                messagebox.showerror(
                    "Book Filter Error",
                    f"Unable to load books for the selected department.\n\n{e}"
                )

        department_combo.bind(
            "<<ComboboxSelected>>",
            load_books_for_department
        )

        # ==========================================
        # BOOK TITLE CHANGE
        # ==========================================

        def on_title_selected(event=None):

            title = title_combo.get().strip()

            if not title:
                return

            author, category, publisher = get_book_details(title)

            author_combo.set(author)
            category_combo.set(category)
            publisher_combo.set(publisher)

            # Database + predefined publishers dono list me rahenge.
            load_publishers()

            # Selected book ka publisher automatically select karein.
            if publisher:
                publisher_combo.set(publisher)

        title_combo.bind(
            "<<ComboboxSelected>>",
            on_title_selected
        )

        # ==========================================
        # BOOK TABLE - BOX / GRID STYLE
        # ==========================================

        # Selected row ki information
        selected_book_id = None
        selected_book_title = ""
        row_widgets = {}

        # ==========================================
        # BOOK SELECTION
        # ==========================================
        # Table me kisi book par click karne par usi existing form
        # me book ki details automatically fill hongi.

        table_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # Canvas ke andar custom grid table banaya gaya hai.
        # Isse har cell ke charo taraf proper square/box border milega.
        table_canvas = tk.Canvas(
            table_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="#9e9e9e"
        )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table_canvas.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=table_canvas.xview
        )

        table_canvas.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        table_canvas.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # "Search" default hone ki wajah se initial screen par table hidden rahegi.
        table_frame.pack_forget()

        table_inner = tk.Frame(
            table_canvas,
            bg="white"
        )

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            # Table minimum width 1180 rahegi; chhoti window me
            # horizontal scrollbar automatically available rahega.
            width = max(event.width, 1180)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        columns = [
            ("id", "id", 120),
            ("title", "Book Title", 220),
            ("author", "Author", 190),
            ("publisher", "Publisher", 190),
            ("category", "Category", 190),
            ("department", "Department", 150),
            ("quantity", "Quantity", 100)
        ]

        for col_index, (_, heading, width) in enumerate(columns):
            table_inner.grid_columnconfigure(
                col_index,
                minsize=width,
                weight=1
            )

            header = tk.Label(
                table_inner,
                text=heading,
                bg="#d9eaf7",
                fg="#1f1f1f",
                font=("Arial", 10, "bold"),
                relief="solid",
                bd=1,
                padx=5,
                pady=7,
                anchor="center"
            )
            header.grid(
                row=0,
                column=col_index,
                sticky="nsew"
            )

        def select_table_row(book_id, book_title, book_data=None):
            nonlocal selected_book_id, selected_book_title

            selected_book_id = str(book_id)
            selected_book_title = book_title

            # Pehle sab rows normal karein.
            for widgets in row_widgets.values():
                for widget in widgets:
                    widget.configure(bg="white")

            # Selected row highlight karein.
            for widget in row_widgets.get(selected_book_id, []):
                widget.configure(bg="#bcdcff")

            # Table se selected book ki details existing form me dikhayein.
            if book_data:
                department_combo.set(str(book_data.get("department", department_combo.get()) or ""))
                title_combo.set(str(book_data.get("title", "") or ""))
                author_combo.set(str(book_data.get("author", "") or ""))
                category_combo.set(str(book_data.get("category", "") or ""))
                publisher_combo.set(str(book_data.get("publisher", "") or ""))

                quantity_entry.delete(0, tk.END)
                quantity_entry.insert(0, str(book_data.get("quantity", 0) or 0))

        def load_books():

            nonlocal selected_book_id, selected_book_title

            selected_book_id = None
            selected_book_title = ""
            row_widgets.clear()
            title_combo.set("")
            author_combo.set("")
            category_combo.set("")
            publisher_combo.set("")
            quantity_entry.delete(0, tk.END)
            quantity_entry.insert(0, "1")

            # Purani rows clear karein, header (row 0) ko chhodkar.
            for widget in table_inner.grid_slaves():
                info = widget.grid_info()
                if int(info.get("row", 0)) > 0:
                    widget.destroy()

            department = department_combo.get().strip()

            if not department:
                return

            try:
                # Existing database books
                db_books = list(
                    self.db["books"].find({
                        "department": department
                    }).sort("_id", -1)
                )

                db_by_title = {
                    book.get("book_name", "").strip(): book
                    for book in db_books
                    if book.get("book_name", "").strip()
                }

                # Default + database rows
                display_rows = []
                default_books = BOOKS_BY_DEPARTMENT.get(department, [])

                for index, (title, author, category) in enumerate(
                    default_books,
                    start=1
                ):
                    db_book = db_by_title.get(title)
                    publisher = DEFAULT_PUBLISHERS.get(title, "")

                    if db_book:
                        book_id = str(db_book["_id"])
                        show_author = db_book.get("author", "") or author
                        show_category = db_book.get("category", "") or category
                        show_publisher = db_book.get("publisher", "") or publisher
                        quantity = db_book.get("quantity", 0)
                    else:
                        book_id = f"DEFAULT-{index:02d}-{department[:3].upper()}"
                        show_author = author
                        show_category = category
                        show_publisher = publisher
                        quantity = 0

                    display_rows.append((
                        book_id,
                        title,
                        show_author,
                        show_publisher,
                        show_category,
                        department,
                        quantity
                    ))

                # Database ki extra books bhi show karein.
                default_titles = {item[0] for item in default_books}

                for book in db_books:
                    title = book.get("book_name", "").strip()

                    if title and title not in default_titles:
                        display_rows.append((
                            str(book["_id"]),
                            title,
                            book.get("author", ""),
                            book.get("publisher", ""),
                            book.get("category", ""),
                            book.get("department", ""),
                            book.get("quantity", 1)
                        ))

                # ==========================================
                # HAR ROW = HAR CELL EK ALAG BOX
                # ==========================================

                for row_index, row_data in enumerate(display_rows, start=1):

                    book_id = str(row_data[0])
                    book_title = str(row_data[1])
                    row_widgets[book_id] = []

                    for col_index, value in enumerate(row_data):

                        if col_index == 0:
                            display_value = book_id[:12].upper()
                        else:
                            display_value = str(value)

                        if col_index == 6:
                            anchor = "center"
                        elif col_index in (3, 4, 5):
                            anchor = "w"
                        else:
                            anchor = "w"

                        cell = tk.Label(
                            table_inner,
                            text=display_value,
                            bg="white",
                            fg="#222222",
                            font=("Arial", 10),
                            relief="solid",
                            bd=1,
                            padx=6,
                            pady=6,
                            anchor=anchor
                        )

                        cell.grid(
                            row=row_index,
                            column=col_index,
                            sticky="nsew"
                        )

                        # Kisi bhi cell par click = poori row select.
                        # Selected row ki complete details upar dikhengi.
                        book_data = {
                            "id": book_id,
                            "title": book_title,
                            "author": row_data[2],
                            "publisher": row_data[3],
                            "category": row_data[4],
                            "department": row_data[5],
                            "quantity": row_data[6]
                        }

                        cell.bind(
                            "<Button-1>",
                            lambda event, bid=book_id, title=book_title, data=book_data:
                                select_table_row(bid, title, data)
                        )

                        # Double-click Quantity cell to edit it.
                        if col_index == 6:
                            cell.bind(
                                "<Double-Button-1>",
                                lambda event, bid=book_id, qty=value, widget=cell, r=row_index:
                                    edit_quantity(bid, qty, widget, r)
                            )

                        row_widgets[book_id].append(cell)

                table_inner.update_idletasks()
                update_table_scrollregion()

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    f"Unable to load books.\n\n{e}"
                )

        # ==========================================
        # EDIT QUANTITY
        # ==========================================

        def edit_quantity(book_id, current_value, cell, row_index):

            # Predefined rows are read-only until the book is added to MongoDB.
            if str(book_id).startswith("DEFAULT-"):
                messagebox.showinfo(
                    "Predefined Book",
                    "This predefined book is not saved in the database yet. Add the book first to edit its quantity."
                )
                return

            # Avoid opening multiple editors for the same cell.
            if hasattr(cell, "_quantity_editor") and cell._quantity_editor is not None:
                return

            old_quantity = current_value

            try:
                old_quantity = int(old_quantity)
            except (TypeError, ValueError):
                old_quantity = 0

            editor = tk.Entry(
                table_inner,
                font=("Arial", 10),
                justify="center",
                bd=1,
                relief="solid"
            )
            editor.insert(0, str(old_quantity))
            editor.select_range(0, tk.END)
            editor.focus_set()
            cell._quantity_editor = editor

            info = cell.grid_info()
            editor.grid(
                row=info["row"],
                column=info["column"],
                sticky="nsew",
                padx=1,
                pady=1
            )

            saved = {"done": False}

            def finish_save(event=None):
                if saved["done"]:
                    return
                saved["done"] = True

                value = editor.get().strip()

                try:
                    new_quantity = int(value)
                except ValueError:
                    messagebox.showerror(
                        "Invalid Quantity",
                        "Please enter a valid whole number for Quantity."
                    )
                    saved["done"] = False
                    editor.focus_set()
                    return

                if new_quantity < 0:
                    messagebox.showwarning(
                        "Invalid Quantity",
                        "Quantity cannot be negative."
                    )
                    saved["done"] = False
                    editor.focus_set()
                    return

                try:
                    from bson.objectid import ObjectId

                    book_object_id = ObjectId(str(book_id))
                    book = self.db["books"].find_one({"_id": book_object_id})

                    if not book:
                        raise ValueError("Book was not found in the database.")

                    current_total = int(book.get("quantity", 0) or 0)
                    current_available = int(book.get("available", current_total) or 0)
                    issued_count = max(0, current_total - current_available)

                    if new_quantity < issued_count:
                        messagebox.showwarning(
                            "Invalid Quantity",
                            f"Quantity cannot be less than the number of currently issued copies ({issued_count})."
                        )
                        saved["done"] = False
                        editor.focus_set()
                        return

                    new_available = min(
                        new_quantity,
                        max(0, current_available + (new_quantity - current_total))
                    )

                    self.db["books"].update_one(
                        {"_id": book_object_id},
                        {
                            "$set": {
                                "quantity": new_quantity,
                                "available": new_available
                            }
                        }
                    )

                    editor.destroy()
                    cell._quantity_editor = None
                    load_books()

                except Exception as e:
                    messagebox.showerror(
                        "Update Quantity Error",
                        f"Unable to update Quantity.\n\n{e}"
                    )
                    saved["done"] = False
                    editor.focus_set()

            def cancel_edit(event=None):
                if saved["done"]:
                    return
                saved["done"] = True
                editor.destroy()
                cell._quantity_editor = None

            editor.bind("<Return>", finish_save)
            editor.bind("<FocusOut>", finish_save)
            editor.bind("<Escape>", cancel_edit)

        # ==========================================
        # ADD BOOK
        # ==========================================

        def add_book():

            department = department_combo.get().strip()
            title = title_combo.get().strip()
            author = author_combo.get().strip()
            category = category_combo.get().strip()
            publisher = publisher_combo.get().strip()
            quantity_text = quantity_entry.get().strip()

            if not department:
                messagebox.showwarning(
                    "Warning",
                    "Please select a department first."
                )
                department_combo.focus()
                return

            if not title:
                messagebox.showwarning(
                    "Warning",
                    "Please select a book title first."
                )
                title_combo.focus()
                return

            if not author or not category:
                messagebox.showwarning(
                    "Warning",
                    "Author and Category are filled automatically after selecting a Book Title."
                )
                return

            if not publisher:
                messagebox.showwarning(
                    "Warning",
                    "Please select a publisher."
                )
                publisher_combo.focus()
                return

            try:
                quantity = int(quantity_text)
            except ValueError:
                messagebox.showerror(
                    "Error",
                    "Please enter numbers only in Quantity."
                )
                quantity_entry.focus()
                return

            if quantity <= 0:
                messagebox.showwarning(
                    "Warning",
                    "Quantity must be 1 or greater."
                )
                return

            try:
                self.db["books"].insert_one({
                    "book_name": title,
                    "author": author,
                    "publisher": publisher,
                    "category": category,
                    "department": department,
                    "quantity": quantity,
                    "available": quantity,
                    "created_at": datetime.now()
                })

                self.db["categories"].update_one(
                    {"category_name": category},
                    {"$set": {"category_name": category}},
                    upsert=True
                )

                self.db["authors"].update_one(
                    {"author_name": author},
                    {"$set": {"author_name": author}},
                    upsert=True
                )

                self.db["publishers"].update_one(
                    {"publisher_name": publisher},
                    {"$set": {"publisher_name": publisher}},
                    upsert=True
                )

                self.db["departments"].update_one(
                    {"department_name": department},
                    {"$set": {"department_name": department}},
                    upsert=True
                )

                # Department-wise table refresh karein.
                load_books_for_department()

                title_combo.set("")
                author_combo.set("")
                category_combo.set("")
                publisher_combo.set("")
                quantity_entry.delete(0, tk.END)
                quantity_entry.insert(0, "1")

                messagebox.showinfo(
                    "Success",
                    "Book added successfully."
                )

            except Exception as e:
                messagebox.showerror(
                    "Add Book Error",
                    f"Unable to add the book.\n\n{e}"
                )

        # ==========================================
        # DELETE BOOK
        # ==========================================

        def delete_book():

            if not selected_book_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a book from the table first."
                )
                return

            book_title = selected_book_title

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Do you want to delete '{book_title}'?"
            ):
                return

            try:
                # Default predefined book abhi MongoDB me save nahi hai.
                if str(selected_book_id).startswith("DEFAULT-"):
                    messagebox.showinfo(
                        "Default Book",
                        "This is a predefined book. Add it to the database first if you want to delete it."
                    )
                    return

                from bson.objectid import ObjectId

                book_object_id = ObjectId(selected_book_id)

                issue_exists = self.db["issue_records"].find_one({
                    "book_id": book_object_id
                })

                if issue_exists:
                    messagebox.showwarning(
                        "Cannot Delete",
                        "This book is used in an Issue / Return record and cannot be deleted."
                    )
                    return

                result = self.db["books"].delete_one({
                    "_id": book_object_id
                })

                if result.deleted_count == 1:
                    load_books_for_department()
                    messagebox.showinfo(
                        "Success",
                        "Book deleted successfully."
                    )

            except Exception as e:
                messagebox.showerror(
                    "Delete Book Error",
                    str(e)
                )

        # ==========================================
        # BUTTONS
        # ==========================================

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        button_frame.pack(pady=8)

        tk.Button(
            button_frame,
            text="➕ Add Book",
            font=("Arial", 11, "bold"),
            bg="#1976d2",
            fg="white",
            width=16,
            command=add_book
        ).pack(side="left", padx=6)

        tk.Button(
            button_frame,
            text="🗑 Delete Book",
            font=("Arial", 11, "bold"),
            bg="#d32f2f",
            fg="white",
            width=16,
            command=delete_book
        ).pack(side="left", padx=6)

        # Pehle departments load honge.
        # load_departments() selected department set karke
        # department-wise books table ko automatically load karega.
        load_departments()
        load_publishers()

    # ==========================================
    # CATEGORIES
    # ==========================================

    def show_categories(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📂 Categories",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        form.pack()

        entry = tk.Entry(form, width=30)
        entry.pack(side="left", padx=5)

        # =====================================================
        # VISIBLE TABLE - ROWS + COLUMNS + CELL BORDERS
        # =====================================================
        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        table_outer.pack(
            fill="both",
            expand=True,
            padx=50,
            pady=15
        )

        header = tk.Frame(table_outer, bg="white")
        header.pack(fill="x")

        body = tk.Frame(table_outer, bg="white")
        body.pack(fill="both", expand=True)

        headers = [
            ("id", 28),
            ("Category", 70)
        ]

        for col, (text, width) in enumerate(headers):
            cell = tk.Label(
                header,
                text=text,
                font=("Arial", 10, "bold"),
                bg="#d9eaf7",
                fg="#222222",
                relief="solid",
                bd=1,
                width=width,
                height=2,
                anchor="center"
            )
            cell.grid(row=0, column=col, sticky="nsew")
            header.grid_columnconfigure(col, weight=1)

        selected_category_id = [None]
        row_widgets = []

        def select_row(category_id, widgets):
            selected_category_id[0] = category_id
            for old_widgets in row_widgets:
                for widget in old_widgets:
                    widget.configure(bg="white")
            for widget in widgets:
                widget.configure(bg="#cfe8ff")

        def load():

            for widget in body.winfo_children():
                widget.destroy()
            row_widgets.clear()
            selected_category_id[0] = None

            try:
                categories = list(
                    self.db["categories"].find().sort("_id", -1)
                )

                for row_index, category in enumerate(categories):

                    category_id = str(category["_id"])
                    display_id = category_id[:9].upper()
                    category_name = category.get("category_name", "")
                    current_widgets = []

                    values = [display_id, category_name]

                    for col, value in enumerate(values):
                        cell = tk.Label(
                            body,
                            text=str(value),
                            font=("Arial", 10),
                            bg="white",
                            fg="#222222",
                            relief="solid",
                            bd=1,
                            width=headers[col][1],
                            height=1,
                            anchor="center" if col == 0 else "w",
                            padx=5
                        )
                        cell.grid(
                            row=row_index,
                            column=col,
                            sticky="nsew"
                        )
                        cell.bind(
                            "<Button-1>",
                            lambda event, cid=category_id, ws=current_widgets:
                                select_row(cid, ws)
                        )
                        current_widgets.append(cell)

                    row_widgets.append(current_widgets)

                for col in range(2):
                    body.grid_columnconfigure(
                        col,
                        weight=1
                    )

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def add():

            name = entry.get().strip()

            if not name:
                messagebox.showwarning(
                    "Warning",
                    "Please enter a category name."
                )
                return

            try:
                self.db["categories"].update_one(
                    {"category_name": name},
                    {"$set": {"category_name": name}},
                    upsert=True
                )

                entry.delete(0, tk.END)
                load()

                messagebox.showinfo(
                    "Success",
                    "Category added successfully."
                )

            except Exception as e:
                messagebox.showerror(
                    "Error",
                    str(e)
                )

        def delete_category():

            category_id = selected_category_id[0]

            if not category_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a category first to delete it."
                )
                return

            selected_name = ""
            for widgets in row_widgets:
                if widgets and widgets[0].cget("text") == category_id[:9].upper():
                    selected_name = widgets[1].cget("text")
                    break

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Do you want to delete the '{selected_name}' category?"
            ):
                return

            try:
                from bson.objectid import ObjectId

                result = self.db["categories"].delete_one({
                    "_id": ObjectId(category_id)
                })

                if result.deleted_count > 0:
                    load()
                    messagebox.showinfo(
                        "Success",
                        "Category deleted successfully."
                    )
                else:
                    messagebox.showwarning(
                        "Warning",
                        "The category could not be deleted."
                    )

            except Exception as e:
                messagebox.showerror(
                    "Delete Category Error",
                    str(e)
                )

        tk.Button(
            form,
            text="➕ Add Category",
            bg="#1976d2",
            fg="white",
            command=add
        ).pack(side="left", padx=5)

        tk.Button(
            form,
            text="🗑 Delete Category",
            bg="#d32f2f",
            fg="white",
            command=delete_category
        ).pack(side="left", padx=5)

        load()

    # ==========================================
    # AUTHORS
    # ==========================================

    def show_authors(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="✍ Authors",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(self.content_frame, bg="#eef5fb")
        form.pack()

        entry = tk.Entry(form, width=30)
        entry.pack(side="left", padx=5)

        # =====================================================
        # AUTHORS TABLE - ROWS + COLUMNS + CELL BORDERS
        # =====================================================
        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        table_outer.pack(fill="both", expand=True, padx=25, pady=15)

        header = tk.Frame(table_outer, bg="white")
        header.pack(fill="x")

        body = tk.Frame(table_outer, bg="white")
        body.pack(fill="both", expand=True)

        headers = [("id", 28), ("Author", 70)]

        for col, (text, width) in enumerate(headers):
            cell = tk.Label(
                header,
                text=text,
                font=("Arial", 10, "bold"),
                bg="#d9eaf7",
                fg="#222222",
                relief="solid",
                bd=1,
                width=width,
                height=2,
                anchor="center"
            )
            cell.grid(row=0, column=col, sticky="nsew")
            header.grid_columnconfigure(col, weight=1)

        selected_author_id = [None]
        selected_author_name = [""]
        row_widgets = []

        def select_row(author_id, author_name, widgets):
            selected_author_id[0] = author_id
            selected_author_name[0] = author_name
            for old_widgets in row_widgets:
                for widget in old_widgets:
                    widget.configure(bg="white")
            for widget in widgets:
                widget.configure(bg="#cfe8ff")

        def load():
            for widget in body.winfo_children():
                widget.destroy()
            row_widgets.clear()
            selected_author_id[0] = None
            selected_author_name[0] = ""

            try:
                authors = list(self.db["authors"].find().sort("_id", -1))
                for row_index, author in enumerate(authors):
                    author_id = str(author["_id"])
                    display_id = author_id[:9].upper()
                    author_name = author.get("author_name", "")
                    current_widgets = []

                    for col, value in enumerate((display_id, author_name)):
                        cell = tk.Label(
                            body, text=str(value), font=("Arial", 10),
                            bg="white", fg="#222222", relief="solid", bd=1,
                            width=headers[col][1], height=1,
                            anchor="center" if col == 0 else "w", padx=5
                        )
                        cell.grid(row=row_index, column=col, sticky="nsew")
                        cell.bind(
                            "<Button-1>",
                            lambda event, aid=author_id, aname=author_name, ws=current_widgets:
                                select_row(aid, aname, ws)
                        )
                        current_widgets.append(cell)
                    row_widgets.append(current_widgets)

                for col in range(2):
                    body.grid_columnconfigure(col, weight=1)
            except Exception as e:
                messagebox.showerror("Database Error", str(e))

        def add():

            name = entry.get().strip()

            if not name:

                messagebox.showwarning(
                    "Warning",
                    "Please enter an author name."
                )

                return

            try:

                self.db["authors"].update_one(
                    {"author_name": name},
                    {
                        "$set": {
                            "author_name": name
                        }
                    },
                    upsert=True
                )

                entry.delete(
                    0,
                    tk.END
                )

                load()

                messagebox.showinfo(
                    "Success",
                    "Author added successfully."
                )

            except Exception as e:

                messagebox.showerror(
                    "Error",
                    str(e)
                )

        # ==========================================
        # DELETE AUTHOR
        # ==========================================

        def delete_author():

            author_id = selected_author_id[0]

            if not author_id:

                messagebox.showwarning(
                    "Warning",
                    "Please select an author first to delete it."
                )

                return

            author_name = selected_author_name[0]

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Do you want to delete '{author_name}'?"
            ):
                return

            try:

                from bson.objectid import ObjectId

                result = self.db[
                    "authors"
                ].delete_one({
                    "_id": ObjectId(author_id)
                })

                if result.deleted_count > 0:

                    load()

                    messagebox.showinfo(
                        "Success",
                        "Author deleted successfully."
                    )

                else:

                    messagebox.showwarning(
                        "Warning",
                        "The author could not be deleted."
                    )

            except Exception as e:

                messagebox.showerror(
                    "Delete Author Error",
                    str(e)
                )

        tk.Button(
            form,
            text="➕ Add Author",
            bg="#1976d2",
            fg="white",
            command=add
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            form,
            text="🗑 Delete Author",
            bg="#d32f2f",
            fg="white",
            command=delete_author
        ).pack(
            side="left",
            padx=5
        )

        load()


    # ==========================================
    # PUBLISHERS
    # ==========================================

    def show_publishers(self):

        self.clear_content()

        tk.Label(self.content_frame, text="🏢 Publishers", font=("Arial", 22, "bold"), bg="#eef5fb", fg="#003366").pack(pady=20)

        form = tk.Frame(self.content_frame, bg="#eef5fb")
        form.pack(pady=5)

        tk.Label(form, text="Publisher Name:", font=("Arial", 11, "bold"), bg="#eef5fb").pack(side="left", padx=5)
        publisher_entry = tk.Entry(form, width=35, font=("Arial", 11))
        publisher_entry.pack(side="left", padx=5)

        selected_id = {"value": None}

        search_frame = tk.Frame(self.content_frame, bg="#eef5fb")
        search_frame.pack(pady=8)

        tk.Label(search_frame, text="Search:", font=("Arial", 11, "bold"), bg="#eef5fb").pack(side="left", padx=5)
        search_entry = tk.Entry(search_frame, width=30, font=("Arial", 11))
        search_entry.pack(side="left", padx=5)

        # ------------------------------------------
        # PROPER ROW + COLUMN TABLE
        # ------------------------------------------
        table_frame = tk.Frame(self.content_frame, bg="#eef5fb")
        table_frame.pack(fill="both", expand=True, padx=8, pady=10)

        table_canvas = tk.Canvas(table_frame, bg="white", highlightthickness=0)
        table_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=table_canvas.yview)
        table_canvas.configure(yscrollcommand=table_scroll.set)

        table_scroll.pack(side="right", fill="y")
        table_canvas.pack(side="left", fill="both", expand=True)

        table_inner = tk.Frame(table_canvas, bg="white")
        table_window = table_canvas.create_window((0, 0), window=table_inner, anchor="nw")

        table_inner.grid_columnconfigure(0, weight=1, minsize=250)
        table_inner.grid_columnconfigure(1, weight=1, minsize=650)

        table_widgets = []
        publisher_rows = {}

        def update_table_width(event=None):
            try:
                table_canvas.itemconfigure(table_window, width=table_canvas.winfo_width())
            except Exception:
                pass

        def on_table_configure(event=None):
            table_canvas.configure(scrollregion=table_canvas.bbox("all"))

        table_canvas.bind("<Configure>", update_table_width)
        table_inner.bind("<Configure>", on_table_configure)

        def clear_table():
            # table_widgets me har row cells ki list hai.
            # Isliye list ko destroy() nahi karna hai;
            # har cell/widget ko alag destroy karna hai.
            for row in table_widgets:
                if isinstance(row, (list, tuple)):
                    for widget in row:
                        try:
                            widget.destroy()
                        except Exception:
                            pass
                else:
                    try:
                        row.destroy()
                    except Exception:
                        pass

            table_widgets.clear()
            publisher_rows.clear()

        def select_row(publisher_id):
            selected_id["value"] = publisher_id
            for row_id, widgets in publisher_rows.items():
                bg = "#cfe8ff" if row_id == publisher_id else "white"
                for widget in widgets:
                    widget.configure(bg=bg)
            values = publisher_rows.get(publisher_id, [])
            if values:
                publisher_entry.delete(0, tk.END)
                publisher_entry.insert(0, values[1])

        def add_cell(parent, text, row, col, width=None, header=False):
            label = tk.Label(
                parent,
                text=text,
                font=("Arial", 10, "bold" if header else "normal"),
                bg="#d9eaf7" if header else "white",
                fg="#111111",
                anchor="center" if header or col == 0 else "w",
                padx=6,
                pady=5,
                relief="solid",
                bd=1,
                highlightthickness=0
            )
            label.grid(row=row, column=col, sticky="nsew")
            table_widgets.append(label)
            return label

        # Header row - actual cells with borders.
        add_cell(table_inner, "ID", 0, 0, header=True)
        add_cell(table_inner, "Publisher Name", 0, 1, header=True)

        def load_publishers(query=None):
            clear_table()
            # Re-create header after clearing.
            add_cell(table_inner, "ID", 0, 0, header=True)
            add_cell(table_inner, "Publisher Name", 0, 1, header=True)
            try:
                if query:
                    publishers = self.db["publishers"].find(
                        {"publisher_name": {"$regex": query, "$options": "i"}}
                    ).sort("_id", -1)
                else:
                    publishers = self.db["publishers"].find().sort("_id", -1)

                row_no = 1
                for publisher in publishers:
                    publisher_id = str(publisher["_id"])
                    display_id = publisher_id[:9].upper()
                    publisher_name = publisher.get("publisher_name", "")
                    values = [display_id, publisher_name]

                    cell1 = add_cell(table_inner, display_id, row_no, 0)
                    cell2 = add_cell(table_inner, publisher_name, row_no, 1)
                    publisher_rows[publisher_id] = values

                    for cell in (cell1, cell2):
                        cell.bind("<Button-1>", lambda event, pid=publisher_id: select_row(pid))
                        cell.bind("<Double-Button-1>", lambda event, pid=publisher_id: select_row(pid))

                    row_no += 1

                table_inner.update_idletasks()
                table_canvas.configure(scrollregion=table_canvas.bbox("all"))
            except Exception as e:
                messagebox.showerror("Database Error", f"Unable to load publishers.\n\n{e}")

        def clear_form():
            publisher_entry.delete(0, tk.END)
            selected_id["value"] = None
            for widgets in publisher_rows.values():
                for widget in []:
                    widget.configure(bg="white")
            # Clear any selected row highlight.
            for widget in table_widgets:
                if widget.cget("bg") == "#cfe8ff":
                    widget.configure(bg="white")
            publisher_entry.focus()

        def add_publisher():
            name = publisher_entry.get().strip()
            if not name:
                messagebox.showwarning("Warning", "Please enter a publisher name.")
                publisher_entry.focus()
                return
            try:
                existing = self.db["publishers"].find_one({"publisher_name": {"$regex": f"^{name}$", "$options": "i"}})
                if existing:
                    messagebox.showwarning("Already Exists", "This publisher already exists.")
                    return
                self.db["publishers"].insert_one({"publisher_name": name})
                load_publishers()
                clear_form()
                messagebox.showinfo("Success", "Publisher added successfully.")
            except Exception as e:
                messagebox.showerror("Add Publisher Error", str(e))

        def update_publisher():
            publisher_id = selected_id["value"]
            name = publisher_entry.get().strip()
            if not publisher_id:
                messagebox.showwarning("Warning", "Please select a publisher first to update it.")
                return
            if not name:
                messagebox.showwarning("Warning", "Please enter a publisher name.")
                return
            try:
                from bson.objectid import ObjectId
                duplicate = self.db["publishers"].find_one({"publisher_name": {"$regex": f"^{name}$", "$options": "i"}, "_id": {"$ne": ObjectId(publisher_id)}})
                if duplicate:
                    messagebox.showwarning("Already Exists", "A publisher with this name already exists.")
                    return
                result = self.db["publishers"].update_one({"_id": ObjectId(publisher_id)}, {"$set": {"publisher_name": name}})
                if result.matched_count == 1:
                    load_publishers()
                    clear_form()
                    messagebox.showinfo("Success", "Publisher updated successfully.")
            except Exception as e:
                messagebox.showerror("Update Publisher Error", str(e))

        def delete_publisher():
            publisher_id = selected_id["value"]
            if not publisher_id:
                messagebox.showwarning("Warning", "Please select a publisher first to delete it.")
                return
            name = publisher_entry.get().strip()
            if not messagebox.askyesno("Confirm Delete", f"Do you want to delete publisher '{name}'?"):
                return
            try:
                from bson.objectid import ObjectId
                result = self.db["publishers"].delete_one({"_id": ObjectId(publisher_id)})
                if result.deleted_count == 1:
                    load_publishers()
                    clear_form()
                    messagebox.showinfo("Success", "Publisher deleted successfully.")
            except Exception as e:
                messagebox.showerror("Delete Publisher Error", str(e))

        button_frame = tk.Frame(self.content_frame, bg="#eef5fb")
        button_frame.pack(pady=8)

        tk.Button(button_frame, text="➕ Add Publisher", font=("Arial", 11, "bold"), bg="#1976d2", fg="white", width=16, command=add_publisher).pack(side="left", padx=5)
        tk.Button(button_frame, text="✏ Update Publisher", font=("Arial", 11, "bold"), bg="#f57c00", fg="white", width=16, command=update_publisher).pack(side="left", padx=5)
        tk.Button(button_frame, text="🗑 Delete Publisher", font=("Arial", 11, "bold"), bg="#d32f2f", fg="white", width=16, command=delete_publisher).pack(side="left", padx=5)
        tk.Button(button_frame, text="🔄 Clear", font=("Arial", 11, "bold"), bg="#607d8b", fg="white", width=12, command=clear_form).pack(side="left", padx=5)

        tk.Button(search_frame, text="🔎 Search", font=("Arial", 10, "bold"), bg="#1976d2", fg="white", width=12, command=lambda: load_publishers(search_entry.get().strip())).pack(side="left", padx=5)
        tk.Button(search_frame, text="📋 Show All", font=("Arial", 10, "bold"), bg="#455a64", fg="white", width=12, command=lambda: (search_entry.delete(0, tk.END), load_publishers())).pack(side="left", padx=5)

        search_entry.bind("<Return>", lambda event: load_publishers(search_entry.get().strip()))
        load_publishers()

    # ==========================================
    # STUDENTS
    # ==========================================

    def show_students(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="👨‍🎓 Students",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        form.pack()

        # ------------------------------------------
        # MANUAL STUDENT ID
        # Format: 3 CAPITAL LETTERS + 4 DIGITS
        # Example: ABC1234
        # ------------------------------------------
        tk.Label(form, text="Student ID:").grid(
            row=0, column=0, padx=5
        )

        def validate_student_id(P):
            # Allow only 4 letters followed by 4 digits while typing.
            return bool(re.fullmatch(r"[A-Za-z]{0,3}[0-9]{0,4}", P))

        student_id_validation = self.root.register(validate_student_id)

        student_id_entry = tk.Entry(
            form,
            width=20,
            validate="key",
            validatecommand=(student_id_validation, "%P")
        )
        student_id_entry.grid(row=0, column=1)

        def force_student_id_uppercase(event=None):
            value = student_id_entry.get().upper()
            if value != student_id_entry.get():
                student_id_entry.delete(0, tk.END)
                student_id_entry.insert(0, value)

        student_id_entry.bind("<KeyRelease>", force_student_id_uppercase)

        tk.Label(form, text="Name:").grid(
            row=0, column=2, padx=5
        )

        name_entry = tk.Entry(form, width=20)
        name_entry.grid(row=0, column=3)

        tk.Label(form, text="Mobile:").grid(
            row=1, column=0, padx=5, pady=8
        )

        def validate_mobile(P):
            return (P.isdigit() and len(P) <= 10) or P == ""

        mobile_validation = self.root.register(validate_mobile)

        mobile_entry = tk.Entry(
            form,
            width=20,
            validate="key",
            validatecommand=(mobile_validation, "%P")
        )
        mobile_entry.grid(row=1, column=1)

        tk.Label(form, text="Email:").grid(
            row=1, column=2, padx=5, pady=8
        )

        email_entry = tk.Entry(form, width=20)
        email_entry.grid(row=1, column=3)

        tk.Label(form, text="Department:").grid(
            row=2, column=0, padx=5, pady=8
        )

        department_combo = ttk.Combobox(
            form,
            width=18,
            state="readonly",
            values=DEPARTMENTS
        )
        department_combo.grid(row=2, column=1)

        tk.Label(form, text="Course:").grid(
            row=2, column=2, padx=5, pady=8
        )

        course_combo = ttk.Combobox(
            form,
            width=20,
            state="readonly"
        )
        course_combo.grid(row=2, column=3)

        def on_department_selected(event=None):
            selected_department = department_combo.get()
            course_list = COURSES_BY_DEPARTMENT.get(
                selected_department,
                []
            )
            course_combo["values"] = course_list
            course_combo.set("")

        department_combo.bind(
            "<<ComboboxSelected>>",
            on_department_selected
        )

        selected_student_id = None
        selected_student_name = ""
        row_widgets = {}

        # ==========================================
        # STUDENT TABLE - BOX / GRID STYLE
        # ==========================================
        table_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        table_canvas = tk.Canvas(
            table_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="#9e9e9e"
        )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table_canvas.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=table_canvas.xview
        )

        table_canvas.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        table_canvas.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        table_inner = tk.Frame(table_canvas, bg="white")

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            width = max(event.width, 1180)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        columns = [
            ("id", "id", 140),
            ("name", "Name", 220),
            ("mobile", "Mobile", 180),
            ("email", "Email", 240),
            ("department", "Department", 200),
            ("course", "Course", 180)
        ]

        for col_index, (_, heading, width) in enumerate(columns):
            table_inner.grid_columnconfigure(
                col_index,
                minsize=width,
                weight=1
            )

            header = tk.Label(
                table_inner,
                text=heading,
                bg="#dbeaf5",
                fg="#111827",
                font=("Arial", 10, "bold"),
                relief="solid",
                bd=1,
                width=max(10, width // 10),
                height=2,
                anchor="center"
            )
            header.grid(
                row=0,
                column=col_index,
                sticky="nsew"
            )

        def set_selected_row(student_id):
            nonlocal selected_student_id, selected_student_name

            selected_student_id = student_id
            selected_student_name = row_widgets.get(
                student_id, {}
            ).get("name", "")

            for sid, widgets in row_widgets.items():
                bg = "#b7d8f5" if sid == student_id else "white"
                fg = "#111827"

                for widget in widgets.get("cells", []):
                    widget.configure(bg=bg, fg=fg)

        def bind_click(widget, student_id):
            widget.bind(
                "<Button-1>",
                lambda event, sid=student_id: set_selected_row(sid)
            )

        def load():
            nonlocal selected_student_id, selected_student_name

            selected_student_id = None
            selected_student_name = ""
            row_widgets.clear()

            for widget in table_inner.grid_slaves():
                info = widget.grid_info()
                if int(info.get("row", 0)) > 0:
                    widget.destroy()

            try:
                students = self.db[
                    "students"
                ].find().sort("_id", -1)

                for row_index, student in enumerate(students, start=1):
                    sid = str(student["_id"])
                    display_id = student.get("student_id", "").strip().upper()
                    if not display_id:
                        display_id = sid[:9].upper()

                    values = (
                        display_id,
                        student.get("name", ""),
                        student.get("mobile", ""),
                        student.get("email", ""),
                        student.get("department", ""),
                        student.get("course", "")
                    )

                    row_frame = []

                    row_widgets[sid] = {
                        "name": student.get("name", ""),
                        "cells": row_frame
                    }

                    for col_index, value in enumerate(values):
                        cell = tk.Label(
                            table_inner,
                            text=str(value),
                            bg="white",
                            fg="#111827",
                            font=("Arial", 10),
                            relief="solid",
                            bd=1,
                            padx=6,
                            pady=7,
                            anchor="w" if col_index != 0 else "center"
                        )
                        cell.grid(
                            row=row_index,
                            column=col_index,
                            sticky="nsew"
                        )
                        row_frame.append(cell)
                        bind_click(cell, sid)

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def add_student():
            custom_student_id = student_id_entry.get().strip().upper()
            name = name_entry.get().strip()
            mobile = mobile_entry.get().strip()
            email = email_entry.get().strip()
            department = department_combo.get().strip()
            course = course_combo.get().strip()

            if not custom_student_id:
                messagebox.showwarning(
                    "Warning",
                    "Please enter the Student ID.\n\nExample: ABC1234"
                )
                student_id_entry.focus()
                return

            if not re.fullmatch(r"[A-Z]{3}[0-9]{4}", custom_student_id):
                messagebox.showerror(
                    "Invalid Student ID",
                    "Student ID must contain exactly 3 CAPITAL letters and 4 digits.\n\nExample: ABC1234"
                )
                student_id_entry.focus()
                return

            existing_student = self.db["students"].find_one({
                "student_id": custom_student_id
            })

            if existing_student:
                messagebox.showerror(
                    "Duplicate Student ID",
                    f"Student ID '{custom_student_id}' already exists.\nPlease enter another ID."
                )
                student_id_entry.focus()
                return

            if not name:
                messagebox.showwarning(
                    "Warning",
                    "Please enter the student name."
                )
                name_entry.focus()
                return

            if not mobile:
                messagebox.showwarning(
                    "Warning",
                    "Please enter the mobile number."
                )
                mobile_entry.focus()
                return

            if not mobile.isdigit():
                messagebox.showerror(
                    "Invalid Mobile",
                    "Mobile number must contain digits 0-9 only."
                )
                mobile_entry.focus()
                return

            if len(mobile) != 10:
                messagebox.showerror(
                    "Invalid Mobile",
                    "Mobile number must be exactly 10 digits."
                )
                mobile_entry.focus()
                return

            if not email:
                messagebox.showwarning(
                    "Warning",
                    "Please enter an email address."
                )
                email_entry.focus()
                return

            email_lower = email.lower()

            if not email_lower.endswith("@gmail.com"):
                messagebox.showerror(
                    "Invalid Email",
                    "Only @gmail.com email addresses are allowed.\n\n"
                    "Example: example@gmail.com"
                )
                email_entry.focus()
                return

            gmail_name = email_lower[:-10]

            if not gmail_name:
                messagebox.showerror(
                    "Invalid Email",
                    "Please enter a valid Gmail address.\n\n"
                    "Example: example@gmail.com"
                )
                email_entry.focus()
                return

            if not department:
                messagebox.showwarning(
                    "Warning",
                    "Please select a department."
                )
                department_combo.focus()
                return

            if not course:
                messagebox.showwarning(
                    "Warning",
                    "Please select a course."
                )
                course_combo.focus()
                return

            try:
                self.db["students"].insert_one({
                    "student_id": custom_student_id,
                    "name": name,
                    "mobile": mobile,
                    "email": email,
                    "department": department,
                    "course": course,
                    "created_at": datetime.now()
                })

                student_id_entry.delete(0, tk.END)
                name_entry.delete(0, tk.END)
                mobile_entry.delete(0, tk.END)
                email_entry.delete(0, tk.END)
                department_combo.set("")
                course_combo.set("")
                course_combo["values"] = []

                load()

                messagebox.showinfo(
                    "Success",
                    "Student added successfully."
                )

                name_entry.focus()

            except Exception as e:
                messagebox.showerror(
                    "Error",
                    str(e)
                )

        # ==========================================
        # DELETE STUDENT
        # ==========================================
        def delete_student():
            if not selected_student_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a student first."
                )
                return

            student_id = selected_student_id
            student_name = selected_student_name

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Do you want to delete '{student_name}'?"
            ):
                return

            try:
                from bson.objectid import ObjectId

                student_object_id = ObjectId(student_id)

                issue_exists = self.db[
                    "issue_records"
                ].find_one({
                    "student_id": student_object_id,
                    "status": "Issued"
                })

                if issue_exists:
                    messagebox.showwarning(
                        "Cannot Delete",
                        "This student currently has a book issued.\n"
                        "Please return the book first."
                    )
                    return

                result = self.db[
                    "students"
                ].delete_one({
                    "_id": student_object_id
                })

                if result.deleted_count > 0:
                    load()
                    messagebox.showinfo(
                        "Success",
                        "Student deleted successfully."
                    )
                else:
                    messagebox.showwarning(
                        "Warning",
                        "The student could not be deleted."
                    )

            except Exception as e:
                messagebox.showerror(
                    "Delete Student Error",
                    str(e)
                )

        tk.Button(
            form,
            text="➕ Add Student",
            bg="#1976d2",
            fg="white",
            command=add_student
        ).grid(
            row=3,
            column=1,
            pady=10
        )

        tk.Button(
            form,
            text="🗑 Delete Student",
            bg="#d32f2f",
            fg="white",
            command=delete_student
        ).grid(
            row=3,
            column=2,
            pady=10,
            padx=10
        )

        load()

    # ==========================================
    # ISSUE / RETURN
    # ==========================================

    def show_issue_return(self):

        from bson.objectid import ObjectId

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📖 Issue / Return",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        form.pack(
            fill="x",
            padx=25
        )

        tk.Label(
            form,
            text="Member Type:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        member_type_combo = ttk.Combobox(
            form, width=14, state="readonly",
            values=["Student", "Staff"]
        )
        member_type_combo.grid(row=0, column=1, padx=5)
        member_type_combo.set("Student")

        tk.Label(form, text="Member:").grid(row=0, column=2, padx=5)
        student_combo = ttk.Combobox(form, width=28, state="readonly")
        student_combo.grid(row=0, column=3, padx=5)

        tk.Label(form, text="Book:").grid(row=0, column=4, padx=5)
        book_combo = ttk.Combobox(form, width=28, state="readonly")
        book_combo.grid(row=0, column=5, padx=5)

        student_map = {}
        student_dept_map = {}
        book_map = {}

        # ==========================================
        # BOOK LIST KO SELECTED STUDENT KE
        # DEPARTMENT KE HISAAB SE FILTER KAREIN
        # ==========================================
        def filter_books_by_department(department=""):

            book_map.clear()

            department = (department or "").strip()

            if department:
                # Sirf usi department ki books, aur jin books ki
                # department khaali/undefined hai unhe "General" maan kar
                # sabhi students ko dikhayein.
                query = {
                    "$or": [
                        {"department": department},
                        {"department": ""},
                        {"department": {"$exists": False}}
                    ]
                }
            else:
                # Koi student select nahi hua -> sabhi books dikhayein.
                query = {}

            book_values = []

            for book in self.db["books"].find(query):

                try:
                    available = int(book.get("available", 0))
                except (TypeError, ValueError):
                    available = 0

                label = (
                    f'{book.get("book_name", "")} '
                    f'(Available: {available}) '
                    f'({str(book["_id"])[:9].upper()})'
                )

                book_map[label] = book["_id"]
                book_values.append(label)

            book_combo["values"] = book_values
            book_combo.set("")

        # ==========================================
        # STUDENT SELECT HONE PAR USKA DEPARTMENT
        # NIKAAL KAR BOOKS FILTER KAREIN
        # ==========================================
        def on_student_selected(event=None):

            label = student_combo.get()
            # Staff ko har department ki books dikhengi.
            # Student ke liye purana department filter bana rahega.
            if member_type_combo.get() == "Staff":
                filter_books_by_department("")
                return

            department = student_dept_map.get(label, "")

            filter_books_by_department(department)

            if department and not book_map:
                messagebox.showinfo(
                    "No Books",
                    f"'{department}' department ki koi book available nahi hai."
                )

        student_combo.bind(
            "<<ComboboxSelected>>",
            on_student_selected
        )

        def refresh_dropdowns():

            student_map.clear()
            student_dept_map.clear()

            student_values = []

            member_type = member_type_combo.get()
            collection_name = "students" if member_type == "Student" else "staff"
            id_field = "student_id" if member_type == "Student" else "staff_id"

            for student in self.db[collection_name].find():

                display_student_id = str(student.get(id_field, "") or "").strip().upper()
                if not display_student_id:
                    display_student_id = str(student["_id"])[:9].upper()

                label = (
                    f'{student.get("name", "")} '
                    f'({display_student_id})'
                )

                student_map[label] = student["_id"]
                student_dept_map[label] = (
                    str(student.get("department", "") or "").strip()
                    if member_type == "Student" else ""
                )
                student_values.append(label)

            student_combo["values"] = student_values
            student_combo.set("")

            # Jab tak koi student select nahi hota, sabhi books dikhayein.
            filter_books_by_department("")

        def on_member_type_changed(event=None):
            refresh_dropdowns()
            if member_type_combo.get() == "Staff":
                # Staff select karte hi sabhi departments ki books load hon.
                filter_books_by_department("")

        member_type_combo.bind(
            "<<ComboboxSelected>>",
            on_member_type_changed
        )

        # ==========================================
        # ISSUE / RETURN TABLE - BOX / GRID STYLE
        # (Students table jaisi hi, baaki functionality same)
        # ==========================================
        selected_record_id = None
        row_widgets = {}

        table_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        table_canvas = tk.Canvas(
            table_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="#9e9e9e"
        )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table_canvas.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=table_canvas.xview
        )

        table_canvas.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        table_canvas.grid(row=0, column=0, sticky="nsew")
        vertical_scroll.grid(row=0, column=1, sticky="ns")
        horizontal_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        table_inner = tk.Frame(table_canvas, bg="white")

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            width = max(event.width, 1180)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        columns = [
            ("id", "id", 140),
            ("book", "Book", 220),
            ("student", "Member", 180),
            ("member_type", "Member Type", 130),
            ("issue_date", "Issue Date", 150),
            ("due_date", "Due Date", 150),
            ("return_date", "Return Date", 150),
            ("status", "Status", 150),
            ("fine", "Fine", 100)
        ]

        for col_index, (_, heading, width) in enumerate(columns):
            table_inner.grid_columnconfigure(
                col_index,
                minsize=width,
                weight=1
            )

            header = tk.Label(
                table_inner,
                text=heading,
                bg="#dbeaf5",
                fg="#111827",
                font=("Arial", 10, "bold"),
                relief="solid",
                bd=1,
                width=max(10, width // 10),
                height=2,
                anchor="center"
            )
            header.grid(
                row=0,
                column=col_index,
                sticky="nsew"
            )

        def set_selected_row(record_id):
            nonlocal selected_record_id
            selected_record_id = record_id

            for rid, widgets in row_widgets.items():
                bg = "#b7d8f5" if rid == record_id else "white"
                for widget in widgets.get("cells", []):
                    widget.configure(bg=bg, fg="#111827")

        def bind_click(widget, record_id):
            widget.bind(
                "<Button-1>",
                lambda event, rid=record_id: set_selected_row(rid)
            )

        def load():
            nonlocal selected_record_id

            selected_record_id = None
            row_widgets.clear()

            for widget in table_inner.grid_slaves():
                info = widget.grid_info()
                if int(info.get("row", 0)) > 0:
                    widget.destroy()

            try:
                records = self.db[
                    "issue_records"
                ].find().sort(
                    "_id",
                    -1
                )

                for row_index, record in enumerate(records, start=1):

                    book_name = ""
                    student_name = ""
                    student_custom_id = ""

                    book_id = record.get("book_id")
                    student_id = record.get("student_id")

                    if book_id:
                        book = self.db[
                            "books"
                        ].find_one({
                            "_id": book_id
                        })

                        if book:
                            book_name = book.get(
                                "book_name",
                                ""
                            )

                    member_type = record.get("member_type", "Student")
                    if member_type not in ("Student", "Staff"):
                        member_type = "Student"
                    member_id = (
                        record.get("staff_id") if member_type == "Staff"
                        else student_id
                    )
                    if member_id:
                        collection_name = (
                            "staff" if member_type == "Staff" else "students"
                        )
                        member = self.db[collection_name].find_one({
                            "_id": member_id
                        })
                        if member:
                            student_name = member.get("name", "")
                            student_custom_id = member.get(
                                "staff_id" if member_type == "Staff" else "student_id",
                                ""
                            )

                    record_id = str(record["_id"])

                    values = (
                        student_custom_id or record_id[:9].upper(),
                        book_name,
                        student_name,
                        member_type,
                        record.get("issue_date", ""),
                        record.get("due_date", ""),
                        record.get("return_date", ""),
                        record.get("status", ""),
                        record.get("fine", 0)
                    )

                    row_frame = []
                    row_widgets[record_id] = {
                        "cells": row_frame
                    }

                    for col_index, value in enumerate(values):
                        cell = tk.Label(
                            table_inner,
                            text=str(value),
                            bg="white",
                            fg="#111827",
                            font=("Arial", 10),
                            relief="solid",
                            bd=1,
                            padx=6,
                            pady=7,
                            anchor="w" if col_index in (1, 2) else "center"
                        )
                        cell.grid(
                            row=row_index,
                            column=col_index,
                            sticky="nsew"
                        )
                        row_frame.append(cell)
                        bind_click(cell, record_id)

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def issue_book():

            student_label = student_combo.get()
            book_label = book_combo.get()

            if (
                not student_label
                or student_label not in student_map
            ):

                messagebox.showwarning(
                    "Warning",
                    "Please select a member."
                )

                return

            if (
                not book_label
                or book_label not in book_map
            ):

                messagebox.showwarning(
                    "Warning",
                    "Please select a book."
                )

                return

            student_id = student_map[
                student_label
            ]

            book_id = book_map[
                book_label
            ]

            try:

                book = self.db[
                    "books"
                ].find_one({
                    "_id": book_id
                })

                if not book:

                    messagebox.showerror(
                        "Error",
                        "Book not found."
                    )

                    return

                try:

                    available = int(
                        book.get(
                            "available",
                            0
                        )
                    )

                except (
                    TypeError,
                    ValueError
                ):

                    available = 0

                if available <= 0:

                    messagebox.showwarning(
                        "Warning",
                        "This book is currently unavailable."
                    )

                    return

                issue_date = datetime.now()

                due_date = (
                    issue_date
                    + timedelta(days=14)
                )

                member_type = member_type_combo.get()
                member_key = (
                    "staff_id" if member_type == "Staff" else "student_id"
                )

                self.db[
                    "issue_records"
                ].insert_one({

                    "book_id": book_id,
                    member_key: student_id,
                    "member_type": member_type,

                    "issue_date":
                        issue_date.strftime(
                            "%d-%m-%Y"
                        ),

                    "due_date":
                        due_date.strftime(
                            "%d-%m-%Y"
                        ),

                    "return_date": "",
                    "status": "Issued",
                    "fine": 0

                })

                self.db[
                    "books"
                ].update_one(
                    {"_id": book_id},
                    {
                        "$set": {
                            "available":
                                available - 1
                        }
                    }
                )

                messagebox.showinfo(
                    "Success",
                    "Book issued successfully."
                )

                refresh_dropdowns()
                load()

            except Exception as e:

                messagebox.showerror(
                    "Issue Error",
                    f"Unable to issue the book.\n\n{e}"
                )

        def return_book():

            if not selected_record_id:

                messagebox.showwarning(
                    "Warning",
                    "Please select a record first to return it."
                )

                return

            record_id = selected_record_id

            try:

                record = self.db[
                    "issue_records"
                ].find_one({
                    "_id":
                        ObjectId(record_id)
                })

                if not record:

                    messagebox.showerror(
                        "Error",
                        "Record not found."
                    )

                    return

                if record.get(
                    "status"
                ) == "Returned":

                    messagebox.showinfo(
                        "Info",
                        "This book has already been returned."
                    )

                    return

                return_date = datetime.now()
                fine = 0

                due_date_str = record.get(
                    "due_date",
                    ""
                )

                if due_date_str:

                    try:

                        due_date = datetime.strptime(
                            due_date_str,
                            "%d-%m-%Y"
                        )

                        days_late = (
                            return_date
                            - due_date
                        ).days

                        if days_late > 0:

                            # Fine per day Settings screen se aata hai
                            fine = (
                                days_late
                                * self.get_fine_per_day()
                            )

                    except ValueError:
                        pass

                self.db[
                    "issue_records"
                ].update_one(

                    {
                        "_id":
                            ObjectId(record_id)
                    },

                    {
                        "$set": {

                            "return_date":
                                return_date.strftime(
                                    "%d-%m-%Y"
                                ),

                            "status":
                                "Returned",

                            "fine":
                                fine
                        }
                    }
                )

                book_id = record.get(
                    "book_id"
                )

                if book_id:

                    self.db[
                        "books"
                    ].update_one(

                        {
                            "_id":
                                book_id
                        },

                        {
                            "$inc": {
                                "available": 1
                            }
                        }
                    )

                if fine > 0:

                    messagebox.showinfo(
                        "Success",
                        f"Book returned successfully.\nFine: ₹{fine}"
                    )

                else:

                    messagebox.showinfo(
                        "Success",
                        "Book returned successfully."
                    )

                refresh_dropdowns()
                load()

            except Exception as e:

                messagebox.showerror(
                    "Return Error",
                    f"Unable to return the book.\n\n{e}"
                )

        def delete_record():

            if not selected_record_id:

                messagebox.showwarning(
                    "Warning",
                    "Please select a record first to delete it."
                )

                return

            record_id = selected_record_id

            if not messagebox.askyesno(
                "Confirm Delete",
                "Do you want to delete this record?"
            ):
                return

            try:

                record = self.db[
                    "issue_records"
                ].find_one({
                    "_id":
                        ObjectId(record_id)
                })

                if not record:

                    messagebox.showerror(
                        "Error",
                        "Record not found."
                    )

                    return

                result = self.db[
                    "issue_records"
                ].delete_one({
                    "_id":
                        ObjectId(record_id)
                })

                if result.deleted_count == 1:

                    if record.get(
                        "status"
                    ) == "Issued":

                        book_id = record.get(
                            "book_id"
                        )

                        if book_id:

                            self.db[
                                "books"
                            ].update_one(

                                {
                                    "_id":
                                        book_id
                                },

                                {
                                    "$inc": {
                                        "available": 1
                                    }
                                }
                            )

                    refresh_dropdowns()
                    load()

                    messagebox.showinfo(
                        "Success",
                        "Record deleted successfully."
                    )

                else:

                    messagebox.showwarning(
                        "Warning",
                        "The record was not deleted."
                    )

            except Exception as e:

                messagebox.showerror(
                    "Delete Record Error",
                    str(e)
                )

        # ==========================================
        # DUE DATE MANAGEMENT
        # ==========================================
        # Selected issue record ki Due Date ko badhane, ghatane
        # ya manually change karne ke liye.
        def manage_due_date():

            if not selected_record_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select an issue record first."
                )
                return

            record_id = selected_record_id

            try:
                record = self.db["issue_records"].find_one({
                    "_id": ObjectId(record_id)
                })

                if not record:
                    messagebox.showerror(
                        "Error",
                        "Record not found."
                    )
                    return

                if record.get("status") == "Returned":
                    messagebox.showinfo(
                        "Info",
                        "Returned book ki Due Date change nahi ki ja sakti."
                    )
                    return

                current_due_date = str(record.get("due_date", "")).strip()

                try:
                    current_date = datetime.strptime(
                        current_due_date,
                        "%d-%m-%Y"
                    )
                except ValueError:
                    messagebox.showerror(
                        "Invalid Due Date",
                        "Current Due Date ka format valid nahi hai."
                    )
                    return

                due_window = tk.Toplevel(self.root)
                due_window.title("Manage Due Date")
                due_window.geometry("430x260")
                due_window.resizable(False, False)
                due_window.transient(self.root)
                due_window.grab_set()

                tk.Label(
                    due_window,
                    text="📅 Manage Due Date",
                    font=("Arial", 17, "bold"),
                    fg="#003366"
                ).pack(pady=(18, 10))

                tk.Label(
                    due_window,
                    text="Current Due Date:",
                    font=("Arial", 10, "bold")
                ).pack()

                tk.Label(
                    due_window,
                    text=current_due_date,
                    font=("Arial", 12, "bold"),
                    fg="#d32f2f"
                ).pack(pady=(2, 8))

                tk.Label(
                    due_window,
                    text="New Due Date (DD-MM-YYYY):",
                    font=("Arial", 10, "bold")
                ).pack()

                date_entry = tk.Entry(
                    due_window,
                    width=18,
                    justify="center",
                    font=("Arial", 11)
                )
                date_entry.insert(0, current_due_date)
                date_entry.pack(pady=6)

                def change_date(days):
                    try:
                        date_value = datetime.strptime(
                            date_entry.get().strip(),
                            "%d-%m-%Y"
                        )
                    except ValueError:
                        date_value = current_date

                    new_date = date_value + timedelta(days=days)
                    date_entry.delete(0, tk.END)
                    date_entry.insert(0, new_date.strftime("%d-%m-%Y"))

                adjust_frame = tk.Frame(due_window)
                adjust_frame.pack(pady=5)

                tk.Button(
                    adjust_frame,
                    text="− 1 Day",
                    font=("Arial", 10, "bold"),
                    bg="#d32f2f",
                    fg="white",
                    width=11,
                    command=lambda: change_date(-1)
                ).pack(side="left", padx=5)

                tk.Button(
                    adjust_frame,
                    text="+ 1 Day",
                    font=("Arial", 10, "bold"),
                    bg="#2e7d32",
                    fg="white",
                    width=11,
                    command=lambda: change_date(1)
                ).pack(side="left", padx=5)

                def save_due_date():
                    new_due_date = date_entry.get().strip()

                    try:
                        datetime.strptime(new_due_date, "%d-%m-%Y")
                    except ValueError:
                        messagebox.showerror(
                            "Invalid Date",
                            "Please enter Due Date in DD-MM-YYYY format.",
                            parent=due_window
                        )
                        return

                    try:
                        result = self.db["issue_records"].update_one(
                            {"_id": ObjectId(record_id)},
                            {"$set": {"due_date": new_due_date}}
                        )

                        if result.matched_count == 1:
                            messagebox.showinfo(
                                "Success",
                                f"Due Date updated successfully.\nNew Due Date: {new_due_date}",
                                parent=due_window
                            )
                            due_window.destroy()
                            load()
                        else:
                            messagebox.showerror(
                                "Error",
                                "Issue record was not found.",
                                parent=due_window
                            )

                    except Exception as e:
                        messagebox.showerror(
                            "Due Date Error",
                            f"Unable to update Due Date.\n\n{e}",
                            parent=due_window
                        )

                tk.Button(
                    due_window,
                    text="💾 Save Due Date",
                    font=("Arial", 11, "bold"),
                    bg="#1976d2",
                    fg="white",
                    width=18,
                    command=save_due_date
                ).pack(pady=(8, 12))

            except Exception as e:
                messagebox.showerror(
                    "Due Date Error",
                    str(e)
                )

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        button_frame.pack(
            pady=8
        )

        tk.Button(
            button_frame,
            text="📖 Issue Book",
            font=("Arial", 11, "bold"),
            bg="#1976d2",
            fg="white",
            width=16,
            command=issue_book
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="↩ Return Book",
            font=("Arial", 11, "bold"),
            bg="#2e7d32",
            fg="white",
            width=16,
            command=return_book
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="🗑 Delete Record",
            font=("Arial", 11, "bold"),
            bg="#d32f2f",
            fg="white",
            width=16,
            command=delete_record
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="📅 Due Date",
            font=("Arial", 11, "bold"),
            bg="#8e44ad",
            fg="white",
            width=16,
            command=manage_due_date
        ).pack(
            side="left",
            padx=6
        )

        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=("Arial", 11, "bold"),
            bg="#607d8b",
            fg="white",
            width=16,
            command=lambda: (
                refresh_dropdowns(),
                load()
            )
        ).pack(
            side="left",
            padx=6
        )

        refresh_dropdowns()
        load()


    # ==========================================
    # STAFF - TABLE WITH ROWS & COLUMNS
    # ==========================================

    def show_reservation(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="📚 Reservation",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        form.pack(pady=(0, 8))

        tk.Label(
            form,
            text="Student:",
            bg="#eef5fb"
        ).grid(row=0, column=0, padx=5, pady=5)

        student_combo = ttk.Combobox(
            form,
            width=22,
            state="readonly"
        )
        student_combo.grid(row=0, column=1, padx=5)

        tk.Label(
            form,
            text="Book:",
            bg="#eef5fb"
        ).grid(row=0, column=2, padx=5, pady=5)

        book_combo = ttk.Combobox(
            form,
            width=24,
            state="readonly"
        )
        book_combo.grid(row=0, column=3, padx=5)

        selected_id = {"value": None}
        student_records = []
        book_records = []

        def doc_id(value):
            return str(value) if value is not None else ""

        def display_student(student):
            name = student.get("name", student.get("student_name", ""))
            sid = doc_id(student.get("_id", student.get("id", "")))
            return f"{name} ({sid[:10].upper()})" if sid else name

        def display_book(book):
            title = book.get("book_name", book.get("book_title", book.get("title", book.get("name", ""))))
            bid = doc_id(book.get("_id", book.get("id", "")))
            return f"{title} ({bid[:10].upper()})" if bid else title

        def selected_value(combo, records):
            index = combo.current()
            if 0 <= index < len(records):
                return records[index]
            return None

        # ------------------------------------------
        # TABLE
        # ------------------------------------------

        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        table_outer.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(8, 15)
        )

        canvas = tk.Canvas(
            table_outer,
            bg="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            table_outer,
            orient="vertical",
            command=canvas.yview
        )

        table_frame = tk.Frame(
            canvas,
            bg="white"
        )

        table_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas_window = canvas.create_window(
            (0, 0),
            window=table_frame,
            anchor="nw"
        )

        def resize_table(event):
            canvas.itemconfigure(
                canvas_window,
                width=event.width
            )

        canvas.bind("<Configure>", resize_table)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        headers = [
            ("id", 150),
            ("Book Title", 300),
            ("Student", 300),
            ("Reservation Date", 230),
            ("Status", 180)
        ]

        table_widgets = []

        def clear_table():
            # Reservation table me table_widgets ke andar har item
            # ek row ki LIST hoti hai, widget nahi.
            # Isliye pehle row ke andar ke saare widgets destroy karenge.
            for row in table_widgets:
                if isinstance(row, (list, tuple)):
                    for widget in row:
                        try:
                            widget.destroy()
                        except Exception:
                            pass
                else:
                    try:
                        row.destroy()
                    except Exception:
                        pass

            table_widgets.clear()

        def select_row(reservation_id):
            selected_id["value"] = reservation_id

            for row in table_widgets:
                for cell in row:
                    cell.configure(bg="white")

            for row in table_widgets:
                if getattr(row[0], "_document_id", None) == reservation_id:
                    for cell in row:
                        cell.configure(bg="#d9ecff")
                    break

        def make_cell(parent, value, width, row, column, bold=False):
            cell = tk.Label(
                parent,
                text=str(value),
                font=("Arial", 10, "bold" if bold else "normal"),
                bg="#d9eaf7" if bold else "white",
                fg="#222222",
                bd=1,
                relief="solid",
                anchor="center",
                padx=5,
                pady=5,
                width=max(8, int(width / 10))
            )
            cell.grid(
                row=row,
                column=column,
                sticky="nsew"
            )
            return cell

        def related_name(collection, value, fallback=""):
            if value is None or value == "":
                return fallback

            try:
                from bson.objectid import ObjectId

                candidates = [value]
                if isinstance(value, str):
                    try:
                        candidates.append(ObjectId(value))
                    except Exception:
                        pass

                for candidate in candidates:
                    record = self.db[collection].find_one({"_id": candidate})
                    if record:
                        if collection == "students":
                            return record.get(
                                "name",
                                record.get("student_name", fallback)
                            )
                        if collection == "books":
                            return record.get(
                                "book_name",
                                record.get(
                                    "book_title",
                                    record.get(
                                        "title",
                                        record.get("name", fallback)
                                    )
                                )
                            )
            except Exception:
                pass

            return str(value)

        def reservation_book(record):
            value = (
                record.get("book")
                or record.get("book_id")
                or record.get("bookId")
                or record.get("bookID")
            )

            if isinstance(value, dict):
                return value.get(
                    "book_name",
                    value.get(
                        "book_title",
                        value.get("title", value.get("name", ""))
                    )
                )

            return related_name("books", value, str(value or ""))

        def reservation_student(record):
            value = (
                record.get("student")
                or record.get("student_id")
                or record.get("studentId")
                or record.get("studentID")
            )

            if isinstance(value, dict):
                return value.get(
                    "name",
                    value.get("student_name", "")
                )

            return related_name("students", value, str(value or ""))

        def reservation_date(record):
            value = (
                record.get("reservation_date")
                or record.get("reservationDate")
                or record.get("date")
                or ""
            )
            return str(value)

        def reservation_status(record):
            return record.get(
                "status",
                record.get("reservation_status", "")
            )

        def draw_table(records):
            clear_table()

            for column_index, (heading, width) in enumerate(headers):
                table_frame.grid_columnconfigure(
                    column_index,
                    weight=1,
                    minsize=width
                )

                header = make_cell(
                    table_frame,
                    heading,
                    width,
                    0,
                    column_index,
                    bold=True
                )
                table_widgets.append([header])

            row_number = 1

            for reservation in records:
                reservation_id = doc_id(reservation.get("_id", ""))

                values = [
                    reservation_id[:10].upper(),
                    reservation_book(reservation),
                    reservation_student(reservation),
                    reservation_date(reservation),
                    reservation_status(reservation)
                ]

                row_cells = []

                for column_index, (value, header_info) in enumerate(
                    zip(values, headers)
                ):
                    cell = make_cell(
                        table_frame,
                        value,
                        header_info[1],
                        row_number,
                        column_index
                    )

                    cell._document_id = reservation_id
                    cell.bind(
                        "<Button-1>",
                        lambda event, rid=reservation_id: select_row(rid)
                    )
                    row_cells.append(cell)

                table_widgets.append(row_cells)
                row_number += 1

        def load():
            try:
                records = list(
                    self.db["reservations"].find().sort("_id", -1)
                )
                draw_table(records)
            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def load_dropdowns():
            nonlocal student_records, book_records

            try:
                student_records = list(
                    self.db["students"].find().sort("_id", -1)
                )
                book_records = list(
                    self.db["books"].find().sort("_id", -1)
                )

                student_combo["values"] = [
                    display_student(s) for s in student_records
                ]
                book_combo["values"] = [
                    display_book(b) for b in book_records
                ]

                if student_records:
                    student_combo.current(0)
                if book_records:
                    book_combo.current(0)

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def reserve_book():
            student = selected_value(student_combo, student_records)
            book = selected_value(book_combo, book_records)

            if not student or not book:
                messagebox.showwarning(
                    "Warning",
                    "Please select Student and Book."
                )
                return

            try:
                from datetime import datetime

                student_id = student.get("_id")
                book_id = book.get("_id")

                existing = self.db["reservations"].find_one({
                    "student_id": student_id,
                    "book_id": book_id,
                    "status": "Reserved"
                })

                if existing:
                    messagebox.showwarning(
                        "Warning",
                        "This book is already reserved by this student."
                    )
                    return

                self.db["reservations"].insert_one({
                    "book_id": book_id,
                    "student_id": student_id,
                    "reservation_date": datetime.now().strftime("%d-%m-%Y"),
                    "status": "Reserved"
                })

                load()
                messagebox.showinfo(
                    "Success",
                    "Book reserved successfully."
                )

            except Exception as e:
                messagebox.showerror(
                    "Reservation Error",
                    str(e)
                )

        def mark_completed():
            rid = selected_id["value"]

            if not rid:
                messagebox.showwarning(
                    "Warning",
                    "Please select a reservation first."
                )
                return

            try:
                from bson.objectid import ObjectId

                self.db["reservations"].update_one(
                    {"_id": ObjectId(rid)},
                    {"$set": {"status": "Completed"}}
                )

                selected_id["value"] = None
                load()

            except Exception as e:
                messagebox.showerror(
                    "Update Error",
                    str(e)
                )

        def cancel_reservation():
            rid = selected_id["value"]

            if not rid:
                messagebox.showwarning(
                    "Warning",
                    "Please select a reservation first."
                )
                return

            try:
                from bson.objectid import ObjectId

                self.db["reservations"].update_one(
                    {"_id": ObjectId(rid)},
                    {"$set": {"status": "Cancelled"}}
                )

                selected_id["value"] = None
                load()

            except Exception as e:
                messagebox.showerror(
                    "Cancel Error",
                    str(e)
                )

        def delete_record():
            rid = selected_id["value"]

            if not rid:
                messagebox.showwarning(
                    "Warning",
                    "Please select a reservation first."
                )
                return

            try:
                from bson.objectid import ObjectId

                result = self.db["reservations"].delete_one(
                    {"_id": ObjectId(rid)}
                )

                if result.deleted_count:
                    selected_id["value"] = None
                    load()
                else:
                    messagebox.showwarning(
                        "Warning",
                        "Reservation record not found."
                    )

            except Exception as e:
                messagebox.showerror(
                    "Delete Error",
                    str(e)
                )

        def refresh():
            load_dropdowns()
            load()

        buttons_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        buttons_frame.pack(pady=(0, 8))

        tk.Button(
            buttons_frame,
            text="⚿ Reserve Book",
            bg="#1976d2",
            fg="white",
            command=reserve_book
        ).pack(side="left", padx=5)

        tk.Button(
            buttons_frame,
            text="☑ Mark Completed",
            bg="#2e7d32",
            fg="white",
            command=mark_completed
        ).pack(side="left", padx=5)

        tk.Button(
            buttons_frame,
            text="✕ Cancel Reservation",
            bg="#ff8c00",
            fg="white",
            command=cancel_reservation
        ).pack(side="left", padx=5)

        tk.Button(
            buttons_frame,
            text="▣ Delete Record",
            bg="#d32f2f",
            fg="white",
            command=delete_record
        ).pack(side="left", padx=5)

        tk.Button(
            buttons_frame,
            text="▣ Refresh",
            bg="#607d8b",
            fg="white",
            command=refresh
        ).pack(side="left", padx=5)

        load_dropdowns()
        load()



    def show_staff(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="👨‍💼 Staff",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        form.pack()

        # ------------------------------------------
        # MANUAL STAFF ID
        # Format: 3 CAPITAL LETTERS + 4 DIGITS
        # Example: STF0001
        # ------------------------------------------
        tk.Label(
            form,
            text="Staff ID:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        def validate_staff_id(P):
            # While typing: maximum 3 letters followed by maximum 4 digits.
            return bool(re.fullmatch(r"[A-Za-z]{0,3}[0-9]{0,4}", P))

        staff_id_validation = self.root.register(
            validate_staff_id
        )

        staff_id_entry = tk.Entry(
            form,
            width=14,
            validate="key",
            validatecommand=(
                staff_id_validation,
                "%P"
            )
        )
        staff_id_entry.grid(
            row=0,
            column=1,
            padx=5
        )

        def force_staff_id_uppercase(event=None):
            value = staff_id_entry.get().upper()
            if value != staff_id_entry.get():
                staff_id_entry.delete(0, tk.END)
                staff_id_entry.insert(0, value)

        staff_id_entry.bind(
            "<KeyRelease>",
            force_staff_id_uppercase
        )

        # User can generate the next Staff ID whenever required.
        def generate_staff_id():
            try:
                records = self.db[
                    "staff"
                ].find(
                    {
                        "staff_id": {
                            "$regex": r"^STF[0-9]{4}$"
                        }
                    },
                    {
                        "staff_id": 1
                    }
                )

                max_number = 0

                for record in records:
                    value = str(
                        record.get(
                            "staff_id",
                            ""
                        )
                    ).upper()

                    match = re.fullmatch(
                        r"STF([0-9]{4})",
                        value
                    )

                    if match:
                        max_number = max(
                            max_number,
                            int(match.group(1))
                        )

                next_number = max_number + 1

                if next_number > 9999:
                    messagebox.showerror(
                        "Staff ID Error",
                        "No more Staff IDs are available."
                    )
                    return

                staff_id_entry.delete(
                    0,
                    tk.END
                )
                staff_id_entry.insert(
                    0,
                    f"STF{next_number:04d}"
                )

            except Exception as e:
                messagebox.showerror(
                    "Staff ID Error",
                    str(e)
                )

        # Generate ID button removed as requested.
        # Staff ID field and all other functionality remain unchanged.

        tk.Label(
            form,
            text="Name:"
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        name_entry = tk.Entry(
            form,
            width=20
        )
        name_entry.grid(
            row=0,
            column=4,
            padx=5
        )

        tk.Label(
            form,
            text="Role:"
        ).grid(
            row=0,
            column=5,
            padx=5
        )

        role_combo = ttk.Combobox(
            form,
            width=18,
            state="readonly",
            values=[
                "Librarian",
                "Computer Operator",
                "Assistant",
                "Administrator"
            ]
        )
        role_combo.grid(
            row=0,
            column=6,
            padx=5
        )

        tk.Label(
            form,
            text="Mobile:"
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=8
        )

        mobile_entry = tk.Entry(
            form,
            width=20
        )
        mobile_entry.grid(
            row=1,
            column=1,
            padx=5
        )

        tk.Label(
            form,
            text="Email:"
        ).grid(
            row=1,
            column=3,
            padx=5,
            pady=8
        )

        email_entry = tk.Entry(
            form,
            width=20
        )
        email_entry.grid(
            row=1,
            column=4,
            padx=5
        )

        selected_id = {
            "value": None
        }

        # ------------------------------------------
        # TABLE
        # ------------------------------------------

        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        table_outer.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(8, 15)
        )

        canvas = tk.Canvas(
            table_outer,
            bg="white",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            table_outer,
            orient="vertical",
            command=canvas.yview
        )

        table_frame = tk.Frame(
            canvas,
            bg="white"
        )

        table_frame.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas_window = canvas.create_window(
            (0, 0),
            window=table_frame,
            anchor="nw"
        )

        def resize_table(event):
            canvas.itemconfigure(
                canvas_window,
                width=event.width
            )

        canvas.bind(
            "<Configure>",
            resize_table
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        headers = [
            ("id", 140),
            ("Name", 260),
            ("Role", 260),
            ("Mobile", 220),
            ("Email", 300)
        ]

        table_widgets = []

        def clear_table():
            # table_widgets me har item ek row ki LIST hoti hai.
            # Isliye list par destroy() call nahi karna hai;
            # har cell/widget ko alag destroy karna hai.
            for row in table_widgets:
                if isinstance(row, (list, tuple)):
                    for widget in row:
                        try:
                            widget.destroy()
                        except Exception:
                            pass
                else:
                    try:
                        row.destroy()
                    except Exception:
                        pass
            table_widgets.clear()

        def select_row(document_id):
            selected_id["value"] = document_id

            for row in table_widgets:
                for cell in row:
                    cell.configure(
                        bg="white"
                    )

            for row in table_widgets:
                if getattr(
                    row[0],
                    "_document_id",
                    None
                ) == document_id:
                    for cell in row:
                        cell.configure(
                            bg="#d9ecff"
                        )
                    break

        def make_cell(
            parent,
            text,
            width,
            row,
            column,
            bold=False
        ):
            label = tk.Label(
                parent,
                text=str(text),
                font=(
                    "Arial",
                    10,
                    "bold" if bold else "normal"
                ),
                bg="#d9eaf7" if bold else "white",
                fg="#222222",
                bd=1,
                relief="solid",
                anchor="center",
                padx=5,
                pady=5,
                width=max(
                    8,
                    int(width / 10)
                )
            )

            label.grid(
                row=row,
                column=column,
                sticky="nsew"
            )

            return label

        def draw_table(records):

            clear_table()

            for column_index, (
                heading,
                width
            ) in enumerate(headers):

                table_frame.grid_columnconfigure(
                    column_index,
                    weight=1,
                    minsize=width
                )

                header = make_cell(
                    table_frame,
                    heading,
                    width,
                    0,
                    column_index,
                    bold=True
                )

                table_widgets.append(
                    [header]
                )

            row_number = 1

            for staff in records:

                document_id = str(
                    staff.get("_id", "")
                )

                # New records use the user-generated Staff ID.
                # Old records without staff_id keep the previous
                # MongoDB ObjectId display as a fallback.
                display_staff_id = str(
                    staff.get(
                        "staff_id",
                        ""
                    )
                ).strip().upper()

                if not display_staff_id:
                    display_staff_id = document_id[:10].upper()

                values = [
                    display_staff_id,
                    staff.get(
                        "name",
                        staff.get(
                            "staff_name",
                            ""
                        )
                    ),
                    staff.get(
                        "role",
                        ""
                    ),
                    staff.get(
                        "mobile",
                        ""
                    ),
                    staff.get(
                        "email",
                        ""
                    )
                ]

                row_cells = []

                for column_index, (
                    value,
                    header_info
                ) in enumerate(
                    zip(values, headers)
                ):

                    width = header_info[1]

                    cell = make_cell(
                        table_frame,
                        value,
                        width,
                        row_number,
                        column_index
                    )

                    cell._document_id = (
                        document_id
                    )

                    cell.bind(
                        "<Button-1>",
                        lambda event,
                        doc_id=document_id:
                        select_row(doc_id)
                    )

                    row_cells.append(cell)

                table_widgets.append(
                    row_cells
                )

                row_number += 1

        def load():

            try:
                records = list(
                    self.db[
                        "staff"
                    ].find().sort(
                        "_id",
                        -1
                    )
                )

                draw_table(records)

            except Exception as e:

                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        # ------------------------------------------
        # FORM / CRUD
        # ------------------------------------------

        def clear_form():

            selected_id["value"] = None

            staff_id_entry.delete(
                0,
                tk.END
            )

            name_entry.delete(
                0,
                tk.END
            )

            role_combo.set("")

            mobile_entry.delete(
                0,
                tk.END
            )

            email_entry.delete(
                0,
                tk.END
            )

            load()

        def get_form_values():

            return (
                staff_id_entry.get().strip().upper(),
                name_entry.get().strip(),
                role_combo.get().strip(),
                mobile_entry.get().strip(),
                email_entry.get().strip()
            )

        def validate_staff_form(staff_id, name, role, mobile, email):

            if not staff_id:
                messagebox.showwarning(
                    "Warning",
                    "Please enter the Staff ID.\n\n"
                    "Example: STF0001"
                )
                staff_id_entry.focus()
                return False

            if not re.fullmatch(
                r"[A-Z]{3}[0-9]{4}",
                staff_id
            ):
                messagebox.showerror(
                    "Invalid Staff ID",
                    "Staff ID must contain exactly 3 CAPITAL letters "
                    "and 4 digits.\n\nExample: STF0001"
                )
                staff_id_entry.focus()
                return False

            if not name or not role:
                messagebox.showwarning(
                    "Warning",
                    "Please enter Name and Role."
                )
                return False

            # Mobile number must be exactly 10 digits.
            if not re.fullmatch(r"[0-9]{10}", mobile):
                messagebox.showerror(
                    "Invalid Mobile Number",
                    "Mobile number must contain exactly 10 digits.\n\n"
                    "Example: 9876543210"
                )
                mobile_entry.focus()
                return False

            # Email must be a Gmail address.
            if not re.fullmatch(
                r"[A-Za-z0-9._%+-]+@gmail\.com",
                email,
                re.IGNORECASE
            ):
                messagebox.showerror(
                    "Invalid Email",
                    "Email must be a valid Gmail address ending with @gmail.com.\n\n"
                    "Example: abhi@gmail.com"
                )
                email_entry.focus()
                return False

            return True

        def add_staff():

            staff_id, name, role, mobile, email = (
                get_form_values()
            )

            if not validate_staff_form(
                staff_id,
                name,
                role,
                mobile,
                email
            ):
                return

            try:

                existing_staff = self.db[
                    "staff"
                ].find_one({
                    "staff_id": staff_id
                })

                if existing_staff:
                    messagebox.showerror(
                        "Duplicate Staff ID",
                        f"Staff ID '{staff_id}' already exists.\n"
                        "Please enter another ID or use Generate ID."
                    )
                    staff_id_entry.focus()
                    return

                self.db[
                    "staff"
                ].insert_one({
                    "staff_id": staff_id,
                    "name": name,
                    "role": role,
                    "mobile": mobile,
                    "email": email,
                    "created_at": datetime.now()
                })

                clear_form()

                messagebox.showinfo(
                    "Success",
                    "Staff added successfully."
                )

            except Exception as e:

                messagebox.showerror(
                    "Add Staff Error",
                    str(e)
                )

        def update_staff():

            staff_object_id = selected_id[
                "value"
            ]

            if not staff_object_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a staff member first."
                )
                return

            staff_id, name, role, mobile, email = (
                get_form_values()
            )

            if not validate_staff_form(
                staff_id,
                name,
                role,
                mobile,
                email
            ):
                return

            try:

                from bson.objectid import ObjectId

                duplicate = self.db[
                    "staff"
                ].find_one({
                    "staff_id": staff_id,
                    "_id": {
                        "$ne": ObjectId(
                            staff_object_id
                        )
                    }
                })

                if duplicate:
                    messagebox.showerror(
                        "Duplicate Staff ID",
                        f"Staff ID '{staff_id}' already exists."
                    )
                    staff_id_entry.focus()
                    return

                result = self.db[
                    "staff"
                ].update_one(
                    {
                        "_id": ObjectId(
                            staff_object_id
                        )
                    },
                    {
                        "$set": {
                            "staff_id": staff_id,
                            "name": name,
                            "role": role,
                            "mobile": mobile,
                            "email": email
                        }
                    }
                )

                if result.matched_count > 0:

                    clear_form()

                    messagebox.showinfo(
                        "Success",
                        "Staff updated successfully."
                    )

            except Exception as e:

                messagebox.showerror(
                    "Update Staff Error",
                    str(e)
                )

        def delete_staff():

            staff_id = selected_id[
                "value"
            ]

            if not staff_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a staff member first."
                )
                return

            try:

                from bson.objectid import ObjectId

                staff = self.db[
                    "staff"
                ].find_one({
                    "_id": ObjectId(
                        staff_id
                    )
                })

                if not staff:
                    messagebox.showwarning(
                        "Warning",
                        "Staff record not found."
                    )
                    return

                staff_name = staff.get(
                    "name",
                    staff.get(
                        "staff_name",
                        ""
                    )
                )

                if not messagebox.askyesno(
                    "Confirm Delete",
                    f"Do you want to delete '{staff_name}'?"
                ):
                    return

                result = self.db[
                    "staff"
                ].delete_one({
                    "_id": ObjectId(
                        staff_id
                    )
                })

                if result.deleted_count > 0:

                    clear_form()

                    messagebox.showinfo(
                        "Success",
                        "Staff deleted successfully."
                    )

            except Exception as e:

                messagebox.showerror(
                    "Delete Staff Error",
                    str(e)
                )

        def on_row_click(event=None):

            widget = event.widget

            staff_object_id = getattr(
                widget,
                "_document_id",
                None
            )

            if not staff_object_id:
                return

            selected_id[
                "value"
            ] = staff_object_id

            try:

                from bson.objectid import ObjectId

                staff = self.db[
                    "staff"
                ].find_one({
                    "_id": ObjectId(
                        staff_object_id
                    )
                })

                if not staff:
                    return

                staff_id_entry.delete(
                    0,
                    tk.END
                )
                staff_id_entry.insert(
                    0,
                    str(
                        staff.get(
                            "staff_id",
                            ""
                        )
                    ).upper()
                )

                name_entry.delete(
                    0,
                    tk.END
                )
                name_entry.insert(
                    0,
                    staff.get(
                        "name",
                        staff.get(
                            "staff_name",
                            ""
                        )
                    )
                )

                role_combo.set(
                    staff.get(
                        "role",
                        ""
                    )
                )

                mobile_entry.delete(
                    0,
                    tk.END
                )
                mobile_entry.insert(
                    0,
                    staff.get(
                        "mobile",
                        ""
                    )
                )

                email_entry.delete(
                    0,
                    tk.END
                )
                email_entry.insert(
                    0,
                    staff.get(
                        "email",
                        ""
                    )
                )

                select_row(staff_object_id)

            except Exception as e:

                messagebox.showerror(
                    "Staff Error",
                    str(e)
                )

        # Header/table area ke alawa button row.
        buttons_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )

        buttons_frame.pack(
            pady=(0, 8)
        )

        tk.Button(
            buttons_frame,
            text="➕ Add Staff",
            bg="#1976d2",
            fg="white",
            command=add_staff
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            buttons_frame,
            text="✏ Update Staff",
            bg="#ff8c00",
            fg="white",
            command=update_staff
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            buttons_frame,
            text="🗑 Delete Staff",
            bg="#d32f2f",
            fg="white",
            command=delete_staff
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            buttons_frame,
            text="▣ Clear",
            bg="#607d8b",
            fg="white",
            command=clear_form
        ).pack(
            side="left",
            padx=5
        )

        # Row ke kisi bhi cell par click.
        # Header row ko bind nahi kiya gaya.
        original_select_row = select_row

        def bind_existing_rows():

            for row in table_widgets:

                for cell in row:

                    if getattr(
                        cell,
                        "_document_id",
                        None
                    ):
                        cell.bind(
                            "<Button-1>",
                            on_row_click
                        )

        old_draw_table = draw_table

        def draw_table_and_bind(records):

            old_draw_table(records)
            bind_existing_rows()

        draw_table = draw_table_and_bind

        load()

    # ==========================================
    # SEARCH
    # ==========================================

    def show_search(self):

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="🔎 Search Books and Students",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        # ==========================================
        # SEARCH BOX + DROPDOWN
        # ==========================================
        search_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        search_frame.pack()

        search_type = ttk.Combobox(
            search_frame,
            values=[
                "Book ID",
                "Book Title",
                "Student ID",
                "Student Name"
            ],
            state="readonly",
            width=16
        )
        search_type.set("Book ID")
        search_type.pack(
            side="left",
            padx=(0, 5)
        )

        entry = tk.Entry(
            search_frame,
            width=32
        )
        entry.pack(
            side="left",
            padx=5
        )

        # ==========================================
        # RESULT TABLE - BOX / GRID STYLE
        # (Rows + Columns clearly visible)
        # ==========================================
        table_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        table_canvas = tk.Canvas(
            table_frame,
            bg="white",
            highlightthickness=1,
            highlightbackground="#9e9e9e"
        )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table_canvas.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=table_canvas.xview
        )

        table_canvas.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        table_canvas.grid(
            row=0,
            column=0,
            sticky="nsew"
        )
        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )
        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        table_inner = tk.Frame(
            table_canvas,
            bg="white"
        )

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            width = max(event.width, 1200)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        current_columns = []
        table_widgets = []

        def clear_table():
            for widget in table_widgets:
                widget.destroy()
            table_widgets.clear()

        def make_cell(
            row,
            column,
            text,
            width,
            header=False,
            anchor="center"
        ):
            bg = "#d9eaf7" if header else "white"
            font = (
                ("Arial", 10, "bold")
                if header
                else ("Arial", 10)
            )

            label = tk.Label(
                table_inner,
                text=str(text),
                font=font,
                bg=bg,
                fg="#222222",
                bd=1,
                relief="solid",
                padx=5,
                pady=5,
                width=max(1, int(width / 8)),
                anchor=anchor
            )

            label.grid(
                row=row,
                column=column,
                sticky="nsew"
            )

            table_widgets.append(label)
            return label

        def draw_table(headers, rows):
            clear_table()

            for column_index, (heading, width) in enumerate(headers):
                table_inner.grid_columnconfigure(
                    column_index,
                    minsize=width,
                    weight=1
                )

                make_cell(
                    0,
                    column_index,
                    heading,
                    width,
                    header=True
                )

            for row_index, row_values in enumerate(rows, start=1):
                for column_index, value in enumerate(row_values):
                    width = headers[column_index][1]
                    anchor = (
                        "center"
                        if column_index == 0
                        else "w"
                    )

                    make_cell(
                        row_index,
                        column_index,
                        value,
                        width,
                        header=False,
                        anchor=anchor
                    )

            table_inner.update_idletasks()
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        def set_book_table():
            nonlocal current_columns

            current_columns = [
                ("Book ID", 130),
                ("Book Title", 230),
                ("Author", 190),
                ("Publisher", 190),
                ("Category", 190),
                ("Quantity", 100)
            ]

            draw_table(
                current_columns,
                []
            )

        def set_student_table():
            nonlocal current_columns

            current_columns = [
                ("Student ID", 130),
                ("Student Name", 190),
                ("Books Issued", 110),
                ("Book ID(s)", 230),
                ("Issued Book(s)", 380)
            ]

            draw_table(
                current_columns,
                []
            )

        set_book_table()

        # ==========================================
        # SEARCH FUNCTION
        # ==========================================
        def search():

            keyword = entry.get().strip()
            selected_type = search_type.get()

            if not keyword:
                messagebox.showwarning(
                    "Search",
                    "Please enter something to search."
                )
                entry.focus()
                return

            try:

                # ------------------------------------------
                # STUDENT ID / STUDENT NAME SEARCH
                # ------------------------------------------
                if selected_type in (
                    "Student ID",
                    "Student Name"
                ):

                    if selected_type == "Student ID":
                        query = {
                            "student_id": {
                                "$regex": keyword,
                                "$options": "i"
                            }
                        }
                    else:
                        query = {
                            "name": {
                                "$regex": keyword,
                                "$options": "i"
                            }
                        }

                    students = self.db[
                        "students"
                    ].find(query).sort(
                        "_id",
                        -1
                    )

                    rows = []
                    found = False

                    for student in students:

                        found = True

                        student_id = str(
                            student.get(
                                "student_id",
                                ""
                            )
                        ).strip().upper()

                        if not student_id:
                            student_id = str(
                                student["_id"]
                            )[:9].upper()

                        # Sirf Status = "Issued" wali books
                        # current issued count me count hongi.
                        issue_records = list(
                            self.db[
                                "issue_records"
                            ].find({
                                "student_id": student["_id"],
                                "status": "Issued"
                            }).sort(
                                "_id",
                                -1
                            )
                        )

                        book_ids = []
                        book_titles = []

                        for record in issue_records:

                            book_id = record.get(
                                "book_id"
                            )

                            if not book_id:
                                continue

                            book = self.db[
                                "books"
                            ].find_one({
                                "_id": book_id
                            })

                            visible_book_id = str(
                                book_id
                            )[:9].upper()

                            if visible_book_id not in book_ids:
                                book_ids.append(
                                    visible_book_id
                                )

                            if book:
                                title = book.get(
                                    "book_name",
                                    ""
                                )

                                if (
                                    title
                                    and
                                    title not in book_titles
                                ):
                                    book_titles.append(
                                        title
                                    )

                        rows.append((
                            student_id,
                            student.get(
                                "name",
                                ""
                            ),
                            len(issue_records),
                            ", ".join(book_ids),
                            ", ".join(book_titles)
                        ))

                    set_student_table()
                    draw_table(
                        current_columns,
                        rows
                    )

                    if not found:
                        messagebox.showinfo(
                            "Search",
                            "No student found."
                        )

                # ------------------------------------------
                # BOOK ID / BOOK TITLE SEARCH
                # ------------------------------------------
                else:

                    if selected_type == "Book Title":

                        books = self.db[
                            "books"
                        ].find({
                            "book_name": {
                                "$regex": keyword,
                                "$options": "i"
                            }
                        }).sort(
                            "_id",
                            -1
                        )

                    else:

                        # Book ID MongoDB _id hai.
                        # Visible 9-character ID aur full ID
                        # dono ke prefix se search karein.
                        keyword_upper = keyword.upper()
                        books = []

                        for book in self.db[
                            "books"
                        ].find().sort(
                            "_id",
                            -1
                        ):

                            book_id = str(
                                book["_id"]
                            ).upper()

                            visible_book_id = book_id[:9]

                            if (
                                book_id.startswith(
                                    keyword_upper
                                )
                                or
                                visible_book_id.startswith(
                                    keyword_upper
                                )
                            ):
                                books.append(book)

                    rows = []
                    found = False

                    for book in books:

                        found = True

                        book_id = str(
                            book["_id"]
                        ).upper()

                        rows.append((
                            book_id[:9],
                            book.get(
                                "book_name",
                                ""
                            ),
                            book.get(
                                "author",
                                ""
                            ),
                            book.get(
                                "publisher",
                                ""
                            ),
                            book.get(
                                "category",
                                ""
                            ),
                            book.get(
                                "quantity",
                                1
                            )
                        ))

                    set_book_table()
                    draw_table(
                        current_columns,
                        rows
                    )

                    if not found:
                        messagebox.showinfo(
                            "Search",
                            "No book found."
                        )

            except Exception as e:

                messagebox.showerror(
                    "Search Error",
                    str(e)
                )

        tk.Button(
            search_frame,
            text="🔎 Search",
            bg="#1976d2",
            fg="white",
            command=search
        ).pack(
            side="left",
            padx=5
        )

        entry.bind(
            "<Return>",
            lambda event: search()
        )

        # Dropdown change par search box clear ho jaye.
        def on_search_type_changed(event=None):

            entry.delete(
                0,
                tk.END
            )

            if search_type.get() in (
                "Student ID",
                "Student Name"
            ):
                set_student_table()
            else:
                set_book_table()

            entry.focus()

        search_type.bind(
            "<<ComboboxSelected>>",
            on_search_type_changed
        )

    # ==========================================
    # NOTIFICATIONS - TABLE WITH ROWS & COLUMNS
    # ==========================================

    def show_notifications(self):
        self.clear_content()

        tk.Label(
            self.content_frame,
            text="🔔 Notifications",
            font=("Arial", 22, "bold"),
            bg="#eef5fb",
            fg="#003366"
        ).pack(pady=20)

        form = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        form.pack()

        tk.Label(
            form,
            text="Title:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        title_entry = tk.Entry(
            form,
            width=32
        )
        title_entry.grid(
            row=0,
            column=1,
            padx=5
        )

        tk.Label(
            form,
            text="Message:"
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=5
        )

        message_entry = tk.Entry(
            form,
            width=52
        )
        message_entry.grid(
            row=1,
            column=1,
            padx=5
        )

        # ==========================================
        # TABLE
        # ==========================================

        table_outer = tk.Frame(
            self.content_frame,
            bg="white",
            bd=1,
            relief="solid"
        )
        table_outer.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=(8, 15)
        )

        table_canvas = tk.Canvas(
            table_outer,
            bg="white",
            highlightthickness=0
        )

        table_scroll = ttk.Scrollbar(
            table_outer,
            orient="vertical",
            command=table_canvas.yview
        )

        table_canvas.configure(
            yscrollcommand=table_scroll.set
        )

        table_scroll.pack(
            side="right",
            fill="y"
        )

        table_canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        table_inner = tk.Frame(
            table_canvas,
            bg="white"
        )

        table_window = table_canvas.create_window(
            (0, 0),
            window=table_inner,
            anchor="nw"
        )

        table_widgets = []
        notification_rows = {}
        selected_id = {"value": None}

        columns = [
            ("id", "id", 120),
            ("title", "Title", 220),
            ("message", "Message", 430),
            ("date", "Date", 190),
            ("status", "Status", 130)
        ]

        for col_index, (_, heading, width) in enumerate(columns):
            table_inner.grid_columnconfigure(
                col_index,
                minsize=width,
                weight=1
            )

            header_cell = tk.Label(
                table_inner,
                text=heading,
                font=("Arial", 10, "bold"),
                bg="#d9eaf7",
                fg="#222222",
                relief="solid",
                bd=1,
                padx=6,
                pady=6,
                anchor="center"
            )

            header_cell.grid(
                row=0,
                column=col_index,
                sticky="nsew"
            )

            table_widgets.append(header_cell)

        def update_table_scrollregion(event=None):
            table_canvas.configure(
                scrollregion=table_canvas.bbox("all")
            )

        table_inner.bind(
            "<Configure>",
            update_table_scrollregion
        )

        def resize_table_window(event):
            width = max(event.width, 1090)
            table_canvas.itemconfigure(
                table_window,
                width=width
            )

        table_canvas.bind(
            "<Configure>",
            resize_table_window
        )

        def clear_rows():
            for widget in table_widgets[5:]:
                widget.destroy()

            del table_widgets[5:]
            notification_rows.clear()

            selected_id["value"] = None

        def select_row(notification_id):
            selected_id["value"] = notification_id

            for row_id, widgets in notification_rows.items():
                bg = "#cfe8ff" if row_id == notification_id else "white"

                for widget in widgets:
                    widget.configure(bg=bg)

        def format_date(value):
            if value is None:
                return ""

            if isinstance(value, datetime):
                return value.strftime("%d-%m-%Y %H:%M")

            return str(value)

        def load_notifications():
            clear_rows()

            try:
                notifications = list(
                    self.db["notifications"].find().sort("_id", -1)
                )

                for row_index, notification in enumerate(
                    notifications,
                    start=1
                ):
                    notification_id = str(
                        notification.get("_id", "")
                    )

                    title = str(
                        notification.get("title", "")
                    )

                    message = str(
                        notification.get("message", "")
                    )

                    date_value = format_date(
                        notification.get(
                            "date",
                            notification.get("created_at", "")
                        )
                    )

                    status = (
                        "Read"
                        if notification.get("is_read") is True
                        else "Unread"
                    )

                    values = [
                        notification_id[:12].upper(),
                        title,
                        message,
                        date_value,
                        status
                    ]

                    current_widgets = []

                    for col_index, value in enumerate(values):
                        cell = tk.Label(
                            table_inner,
                            text=value,
                            font=("Arial", 10),
                            bg="white",
                            fg="#222222",
                            relief="solid",
                            bd=1,
                            padx=6,
                            pady=6,
                            anchor=(
                                "center"
                                if col_index in (0, 3, 4)
                                else "w"
                            )
                        )

                        cell.grid(
                            row=row_index,
                            column=col_index,
                            sticky="nsew"
                        )

                        cell.bind(
                            "<Button-1>",
                            lambda event, nid=notification_id:
                                select_row(nid)
                        )

                        current_widgets.append(cell)
                        table_widgets.append(cell)

                    notification_rows[
                        notification_id
                    ] = current_widgets

                update_table_scrollregion()

            except Exception as e:
                messagebox.showerror(
                    "Database Error",
                    str(e)
                )

        def add_notification():
            title = title_entry.get().strip()
            message = message_entry.get().strip()

            if not title or not message:
                messagebox.showwarning(
                    "Warning",
                    "Please enter both Title and Message."
                )
                return

            try:
                self.db["notifications"].insert_one({
                    "title": title,
                    "message": message,
                    "date": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    ),
                    "is_read": False
                })

                title_entry.delete(
                    0,
                    tk.END
                )

                message_entry.delete(
                    0,
                    tk.END
                )

                load_notifications()

                messagebox.showinfo(
                    "Success",
                    "Notification added successfully."
                )

            except Exception as e:
                messagebox.showerror(
                    "Error",
                    str(e)
                )

        def mark_as_read():
            notification_id = selected_id["value"]

            if not notification_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a notification first."
                )
                return

            try:
                from bson.objectid import ObjectId

                self.db["notifications"].update_one(
                    {"_id": ObjectId(notification_id)},
                    {
                        "$set": {
                            "is_read": True
                        }
                    }
                )

                load_notifications()

            except Exception as e:
                messagebox.showerror(
                    "Mark as Read Error",
                    str(e)
                )

        def delete_notification():
            notification_id = selected_id["value"]

            if not notification_id:
                messagebox.showwarning(
                    "Warning",
                    "Please select a notification first."
                )
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                "Do you want to delete the selected notification?"
            ):
                return

            try:
                from bson.objectid import ObjectId

                result = self.db["notifications"].delete_one(
                    {
                        "_id": ObjectId(notification_id)
                    }
                )

                if result.deleted_count > 0:
                    load_notifications()

                else:
                    messagebox.showwarning(
                        "Warning",
                        "The notification could not be deleted."
                    )

            except Exception as e:
                messagebox.showerror(
                    "Delete Notification Error",
                    str(e)
                )

        def overdue_alerts():
            try:
                today = datetime.now().date()
                created = 0

                issue_records = self.db[
                    "issue_records"
                ].find(
                    {"status": "Issued"}
                )

                for record in issue_records:
                    due_value = record.get("due_date")

                    due_date = None

                    if isinstance(due_value, datetime):
                        due_date = due_value.date()

                    elif due_value:
                        due_text = str(
                            due_value
                        ).strip()

                        for date_format in (
                            "%d-%m-%Y",
                            "%Y-%m-%d",
                            "%d/%m/%Y"
                        ):
                            try:
                                due_date = datetime.strptime(
                                    due_text[:10],
                                    date_format
                                ).date()
                                break
                            except ValueError:
                                pass

                    if due_date and due_date < today:
                        student_name = str(
                            record.get(
                                "student_name",
                                record.get(
                                    "student",
                                    ""
                                )
                            )
                        )

                        book_title = str(
                            record.get(
                                "book_title",
                                record.get(
                                    "book_name",
                                    record.get(
                                        "book",
                                        ""
                                    )
                                )
                            )
                        )

                        alert_message = (
                            f"{student_name} - "
                            f"{book_title} is overdue."
                        )

                        exists = self.db[
                            "notifications"
                        ].find_one({
                            "title": "Overdue Alert",
                            "message": alert_message,
                            "is_read": False
                        })

                        if not exists:
                            self.db[
                                "notifications"
                            ].insert_one({
                                "title": "Overdue Alert",
                                "message": alert_message,
                                "date": datetime.now().strftime(
                                    "%d-%m-%Y %H:%M"
                                ),
                                "is_read": False
                            })

                            created += 1

                load_notifications()

                messagebox.showinfo(
                    "Overdue Alerts",
                    f"{created} overdue alert(s) added."
                )

            except Exception as e:
                messagebox.showerror(
                    "Overdue Alert Error",
                    str(e)
                )

        # ==========================================
        # BUTTONS
        # ==========================================

        button_frame = tk.Frame(
            self.content_frame,
            bg="#eef5fb"
        )
        button_frame.pack(
            pady=(4, 10)
        )

        tk.Button(
            button_frame,
            text="➕ Add Notification",
            font=("Arial", 10, "bold"),
            bg="#1976d2",
            fg="white",
            command=add_notification
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            button_frame,
            text="🟢 Mark as Read",
            font=("Arial", 10, "bold"),
            bg="#2e7d32",
            fg="white",
            command=mark_as_read
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            button_frame,
            text="⏰ Overdue Alerts",
            font=("Arial", 10, "bold"),
            bg="#f57c00",
            fg="white",
            command=overdue_alerts
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            button_frame,
            text="🗑 Delete",
            font=("Arial", 10, "bold"),
            bg="#d32f2f",
            fg="white",
            command=delete_notification
        ).pack(
            side="left",
            padx=5
        )

        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=("Arial", 10, "bold"),
            bg="#607d8b",
            fg="white",
            command=load_notifications
        ).pack(
            side="left",
            padx=5
        )

        load_notifications()

    # ==========================================
    # REPORTS - TABLE WITH ROWS & COLUMNS
    # ==========================================

    def show_reports(self):

        # Pehle existing Reports module ko exactly waise hi load karein.
        # Isse Report dropdown, Show Report, Export CSV aur existing
        # report logic me koi change nahi hota.
        super().show_reports()

        try:
            # Existing report Treeview ko dhoondhein.
            report_tree = None
            for widget in self.content_frame.winfo_children():
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Treeview):
                        report_tree = child
                        break
                if report_tree is not None:
                    break

            # Kuch versions me Treeview directly content_frame me ho sakta hai.
            if report_tree is None:
                for widget in self.content_frame.winfo_children():
                    if isinstance(widget, ttk.Treeview):
                        report_tree = widget
                        break

            if report_tree is None:
                return

            table_parent = report_tree.master

            # Existing Treeview ko hidden rakhen; original report/export logic
            # isi Treeview ke data par kaam karta rahega.
            report_tree.pack_forget()

            # Existing scrollbar ko bhi hide karein.
            for child in table_parent.winfo_children():
                if isinstance(child, ttk.Scrollbar):
                    child.pack_forget()

            # Agar pehle se custom table bana hua hai to hata dein.
            old_custom = getattr(self, "_reports_table_outer", None)
            if old_custom is not None:
                try:
                    old_custom.destroy()
                except Exception:
                    pass

            table_outer = tk.Frame(
                table_parent,
                bg="white",
                bd=1,
                relief="solid"
            )

            table_outer.pack(
                fill="both",
                expand=True,
                padx=0,
                pady=0
            )

            self._reports_table_outer = table_outer

            # Canvas + scrollbars se table scrollable rahegi.
            canvas = tk.Canvas(
                table_outer,
                bg="white",
                highlightthickness=0
            )

            scroll_y = ttk.Scrollbar(
                table_outer,
                orient="vertical",
                command=canvas.yview
            )

            scroll_x = ttk.Scrollbar(
                table_outer,
                orient="horizontal",
                command=canvas.xview
            )

            canvas.configure(
                yscrollcommand=scroll_y.set,
                xscrollcommand=scroll_x.set
            )

            canvas.pack(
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

            table_inner = tk.Frame(
                canvas,
                bg="white"
            )

            table_window = canvas.create_window(
                (0, 0),
                window=table_inner,
                anchor="nw"
            )

            def update_scrollregion(event=None):
                canvas.configure(
                    scrollregion=canvas.bbox("all")
                )

            table_inner.bind(
                "<Configure>",
                update_scrollregion
            )

            def resize_table(event):
                # Table kam se kam report ke columns jitni wide rahe.
                min_width = max(
                    event.width,
                    sum(widths) if widths else 900
                )
                canvas.itemconfigure(
                    table_window,
                    width=min_width
                )

            # Current Treeview ke columns aur headings read karein.
            columns = list(report_tree["columns"])
            headings = []
            widths = []

            for col in columns:
                headings.append(
                    report_tree.heading(col).get("text", col)
                )

                try:
                    width = int(report_tree.column(col).get("width", 130))
                except (TypeError, ValueError):
                    width = 130

                widths.append(max(width, 100))

            # Header row -- har heading ek alag bordered cell.
            for col_index, heading in enumerate(headings):
                table_inner.grid_columnconfigure(
                    col_index,
                    minsize=widths[col_index],
                    weight=1
                )

                header = tk.Label(
                    table_inner,
                    text=heading,
                    bg="#dbeaf5",
                    fg="#111827",
                    font=("Arial", 10, "bold"),
                    relief="solid",
                    bd=1,
                    padx=6,
                    pady=6,
                    anchor="center"
                )

                header.grid(
                    row=0,
                    column=col_index,
                    sticky="nsew"
                )

            # Existing Treeview se data lekar bordered rows banayein.
            for row_index, item_id in enumerate(
                report_tree.get_children(),
                start=1
            ):
                values = report_tree.item(item_id, "values")

                for col_index in range(len(columns)):
                    value = values[col_index] if col_index < len(values) else ""

                    cell = tk.Label(
                        table_inner,
                        text=str(value),
                        bg="white",
                        fg="#222222",
                        font=("Arial", 10),
                        relief="solid",
                        bd=1,
                        padx=6,
                        pady=6,
                        anchor="center"
                    )

                    cell.grid(
                        row=row_index,
                        column=col_index,
                        sticky="nsew"
                    )

            table_inner.update_idletasks()
            update_scrollregion()
            canvas.bind("<Configure>", resize_table)

            # Show Report button ko wrap karein taaki original report
            # function pehle chale aur uske baad bordered table refresh ho.
            show_button = None

            def find_buttons(parent):
                nonlocal show_button
                for child in parent.winfo_children():
                    if isinstance(child, tk.Button):
                        if "Show Report" in str(child.cget("text")):

                            show_button = child
                            return
                    if child.winfo_children():
                        find_buttons(child)
                        if show_button is not None:
                            return

            find_buttons(self.content_frame)

            if show_button is not None:
                original_command = show_button.cget("command")

                # Sirf ek baar wrap karein.
                if not getattr(show_button, "_reports_table_wrapped", False):

                    def run_report_with_table():
                        try:
                            if original_command:
                                show_button.tk.call(original_command)
                        finally:
                            # Original Treeview update hone ke baad current
                            # data ko bordered table me dobara draw karein.
                            self.show_reports()

                    # Recursive call se bachne ke liye flag lagana zaroori hai.
                    show_button._reports_table_wrapped = True
                    show_button.configure(
                        command=run_report_with_table
                    )

        except Exception as e:
            messagebox.showerror(
                "Reports Table Error",
                f"Unable to add Reports table.\n\n{e}"
            )

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        if messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        ):

            self.root.destroy()


# ==========================================
# DIRECT TEST
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    Dashboard(root)

    root.mainloop()