# ============================================================
# authentication.py
# E-LIBRARY SYSTEM
# ADMIN + STAFF LOGIN + STAFF REGISTRATION + ADMIN APPROVAL
# ============================================================

import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import os
import re
import secrets
import hashlib
import hmac
import smtplib
import threading
import time
from email.message import EmailMessage

from database import get_connection, create_database


# ============================================================
# PASSWORD SECURITY
# ============================================================

def hash_password(password):

    salt = secrets.token_bytes(16)
    iterations = 600000

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations
    )

    return (
        f"pbkdf2_sha256${iterations}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_password):

    if not isinstance(stored_password, str):
        return False

    if stored_password.startswith("pbkdf2_sha256$"):

        try:
            algorithm, iterations, salt, expected = (
                stored_password.split("$")
            )

            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt),
                int(iterations)
            )

            return hmac.compare_digest(
                actual,
                bytes.fromhex(expected)
            )

        except (ValueError, TypeError):
            return False

    # Existing Admin Password Support
    return hmac.compare_digest(
        password,
        stored_password
    )


# ============================================================
# MAIN LOGIN WINDOW
# ============================================================

class LoginWindow:

    def __init__(self, root, on_login_success=None):

        self.root = root
        self.on_login_success = on_login_success

        # ====================================================
        # DATABASE CONNECTION
        # ====================================================

        try:
            create_database()

        except Exception as e:

            messagebox.showerror(
                "MongoDB Error",
                f"MongoDB connect nahi ho pa raha.\n\n{e}"
            )

            return

        # ====================================================
        # WINDOW SETTINGS
        # ====================================================

        self.root.title("E-Library System - Login")
        self.root.geometry("500x420")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f8ff")

        width = 500
        height = 420

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)

        self.root.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        # ====================================================
        # HEADER
        # ====================================================

        tk.Label(
            self.root,
            text="E-Library System",
            font=("Arial", 20, "bold"),
            bg="#003366",
            fg="white",
            pady=12
        ).pack(fill="x")

        # ====================================================
        # LOGIN FRAME
        # ====================================================

        frame = tk.Frame(
            self.root,
            bg="white",
            bd=3,
            relief="ridge"
        )

        frame.place(
            x=70,
            y=90,
            width=360,
            height=280
        )

        # ====================================================
        # LOGIN TITLE
        # ====================================================

        tk.Label(
            frame,
            text="Admin / Staff Login",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=10)

        # ====================================================
        # USERNAME
        # ====================================================

        tk.Label(
            frame,
            text="Username",
            bg="white",
            font=("Arial", 11)
        ).pack(
            anchor="w",
            padx=25
        )

        self.username = tk.Entry(
            frame,
            font=("Arial", 12)
        )

        self.username.pack(
            fill="x",
            padx=25,
            pady=5
        )

        # ====================================================
        # PASSWORD
        # ====================================================

        tk.Label(
            frame,
            text="Password",
            bg="white",
            font=("Arial", 11)
        ).pack(
            anchor="w",
            padx=25
        )

        self.password = tk.Entry(
            frame,
            show="*",
            font=("Arial", 12)
        )

        self.password.pack(
            fill="x",
            padx=25,
            pady=5
        )

        # ====================================================
        # SHOW PASSWORD
        # ====================================================

        self.show_password = tk.BooleanVar(value=False)

        tk.Checkbutton(
            frame,
            text="Show Password",
            variable=self.show_password,
            bg="white",
            command=self.toggle_password
        ).pack(
            anchor="w",
            padx=25
        )

        # ====================================================
        # LOGIN BUTTON
        # ====================================================

        tk.Button(
            frame,
            text="Login",
            font=("Arial", 12, "bold"),
            bg="#007acc",
            fg="white",
            width=18,
            command=self.login
        ).pack(pady=10)

        # ====================================================
        # FORGOT PASSWORD
        # ====================================================

        tk.Button(
            frame,
            text="Forgot Password",
            fg="blue",
            bg="white",
            bd=0,
            cursor="hand2",
            command=self.forgot_password
        ).pack()

        # ====================================================
        # CREATE ACCOUNT BUTTON
        # ====================================================

        tk.Button(
            frame,
            text="Create Account",
            fg="#007acc",
            bg="white",
            bd=0,
            cursor="hand2",
            command=self.create_account
        ).pack(pady=(3, 0))

        # ====================================================
        # EXIT BUTTON
        # ====================================================

        tk.Button(
            frame,
            text="Exit",
            font=("Arial", 11),
            bg="red",
            fg="white",
            width=18,
            command=self.root.destroy
        ).pack(pady=10)

        self.username.focus()

        # ====================================================
        # ENTER KEY
        # ====================================================

        self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

    # ========================================================
    # SHOW / HIDE PASSWORD
    # ========================================================

    def toggle_password(self):

        if self.show_password.get():
            self.password.config(show="")

        else:
            self.password.config(show="*")

    # ========================================================
    # CREATE ACCOUNT
    # ========================================================

    def create_account(self):

        StaffRegistrationWindow(self.root)

    # ========================================================
    # FORGOT PASSWORD
    # ========================================================

    def forgot_password(self):

        ResetPasswordWindow(self.root)

    # ========================================================
    # LOGIN FUNCTION
    # ========================================================

    def login(self):

        user = self.username.get().strip()
        pwd = self.password.get()

        if not user or not pwd:

            messagebox.showerror(
                "Error",
                "Please enter Username and Password."
            )

            return

        try:

            db = get_connection()

            # ================================================
            # ADMIN LOGIN
            # ================================================

            admin = db["admin"].find_one({
                "username": user
            })

            if admin and verify_password(
                pwd,
                admin.get("password", "")
            ):

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {user}"
                )

                self.root.unbind("<Return>")

                if self.on_login_success:
                    self.on_login_success("admin")

                return

            # ================================================
            # STAFF LOGIN
            # ================================================

            staff = db["staff_accounts"].find_one({
                "username": user
            })

            if staff and verify_password(
                pwd,
                staff.get("password", "")
            ):

                status = staff.get("status", "pending")

                if status == "pending":

                    messagebox.showwarning(
                        "Approval Pending",
                        "Your account is waiting for Admin Approval."
                    )

                    return

                if status == "rejected":

                    messagebox.showerror(
                        "Account Rejected",
                        "Your staff account has been rejected."
                    )

                    return

                if status != "approved":

                    messagebox.showerror(
                        "Access Denied",
                        "Your account is not approved."
                    )

                    return

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome {user}"
                )

                self.root.unbind("<Return>")

                if self.on_login_success:
                    self.on_login_success("staff")

                return

            # ================================================
            # INVALID LOGIN
            # ================================================

            messagebox.showerror(
                "Login Failed",
                "Invalid Username or Password."
            )

            self.password.delete(0, tk.END)
            self.password.focus()

        except Exception as e:

            messagebox.showerror(
                "MongoDB Error",
                f"Database Error:\n\n{e}"
            )


# ============================================================
# STAFF REGISTRATION WINDOW
# ============================================================

class StaffRegistrationWindow:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)

        self.window.title(
            "E-Library System - Create Staff Account"
        )

        self.window.geometry("430x510")
        self.window.resizable(False, False)
        self.window.configure(bg="#f0f8ff")
        self.window.transient(parent)
        self.window.grab_set()

        # ====================================================
        # HEADER
        # ====================================================

        tk.Label(
            self.window,
            text="Create Staff Account",
            font=("Arial", 17, "bold"),
            bg="#003366",
            fg="white",
            pady=13
        ).pack(fill="x")

        # ====================================================
        # FORM
        # ====================================================

        frame = tk.Frame(
            self.window,
            bg="white",
            padx=28,
            pady=16
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        self.entries = {}

        fields = [
            ("Full Name", "name", False),
            ("Username", "username", False),
            ("Email", "email", False),
            ("Password (minimum 8 characters)", "password", True),
            ("Confirm Password", "confirm", True)
        ]

        for label, key, masked in fields:

            tk.Label(
                frame,
                text=label,
                bg="white",
                anchor="w"
            ).pack(
                fill="x",
                pady=(6, 0)
            )

            entry = tk.Entry(
                frame,
                font=("Arial", 11),
                show="*" if masked else ""
            )

            entry.pack(
                fill="x",
                pady=(2, 5)
            )

            self.entries[key] = entry

        # ====================================================
        # REGISTER BUTTON
        # ====================================================

        tk.Button(
            frame,
            text="Register",
            bg="#007acc",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.register
        ).pack(
            fill="x",
            pady=12
        )

        tk.Label(
            frame,
            text="Admin approval is required before login.",
            bg="white",
            fg="#555555"
        ).pack()

    # ========================================================
    # REGISTER STAFF
    # ========================================================

    def register(self):

        name = self.entries["name"].get().strip()
        username = self.entries["username"].get().strip()
        email = self.entries["email"].get().strip().lower()

        password = self.entries["password"].get()
        confirm = self.entries["confirm"].get()

        # ====================================================
        # VALIDATION
        # ====================================================

        if not name:

            messagebox.showerror(
                "Error",
                "Please enter Full Name.",
                parent=self.window
            )

            return

        if not re.fullmatch(
            r"[A-Za-z0-9_.-]{3,32}",
            username
        ):

            messagebox.showerror(
                "Invalid Username",
                "Username must contain 3-32 characters.",
                parent=self.window
            )

            return

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):

            messagebox.showerror(
                "Invalid Email",
                "Please enter a valid Email.",
                parent=self.window
            )

            return

        if len(password) < 8:

            messagebox.showerror(
                "Invalid Password",
                "Password must contain at least 8 characters.",
                parent=self.window
            )

            return

        if password != confirm:

            messagebox.showerror(
                "Password Mismatch",
                "Password and Confirm Password do not match.",
                parent=self.window
            )

            return

        # ====================================================
        # SAVE STAFF REGISTRATION
        # ====================================================

        try:

            db = get_connection()

            # Username must not match an Admin
            if db["admin"].find_one({
                "username": username
            }):

                messagebox.showerror(
                    "Username Exists",
                    "This Username is already in use.",
                    parent=self.window
                )

                return

            # Username must not match another Staff
            if db["staff_accounts"].find_one({
                "username": username
            }):

                messagebox.showerror(
                    "Username Exists",
                    "Please choose another Username.",
                    parent=self.window
                )

                return

            db["staff_accounts"].create_index(
                "username",
                unique=True
            )

            staff_data = {
                "name": name,
                "username": username,
                "email": email,
                "password": hash_password(password),
                "status": "pending",
                "created_at": datetime.now()
            }

            db["staff_accounts"].insert_one(
                staff_data
            )

            messagebox.showinfo(
                "Registration Successful",
                "Account created successfully!\n\n"
                "Please wait for Admin Approval.",
                parent=self.window
            )

            self.window.destroy()

        except Exception as e:

            messagebox.showerror(
                "Registration Error",
                str(e),
                parent=self.window
            )


# ============================================================
# FORGOT PASSWORD - EMAIL OTP
# ============================================================

class ResetPasswordWindow:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)

        self.window.title(
            "E-Library System - Reset Password"
        )

        self.window.geometry("420x425")
        self.window.resizable(False, False)
        self.window.configure(bg="#f0f8ff")
        self.window.transient(parent)
        self.window.grab_set()

        self.otp_digest = None
        self.otp_expiry = 0
        self.attempts = 0
        self.last_sent = 0
        self.verified = False
        self.admin_id = None
        self.email = None

        # ====================================================
        # HEADER
        # ====================================================

        tk.Label(
            self.window,
            text="Reset Admin Password",
            font=("Arial", 17, "bold"),
            bg="#003366",
            fg="white",
            pady=12
        ).pack(fill="x")

        frame = tk.Frame(
            self.window,
            bg="white",
            padx=28,
            pady=15
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        # ====================================================
        # EMAIL
        # ====================================================

        tk.Label(
            frame,
            text="Registered Email",
            bg="white"
        ).pack(anchor="w")

        self.email_entry = tk.Entry(
            frame,
            font=("Arial", 11)
        )

        self.email_entry.pack(
            fill="x",
            pady=(2, 7)
        )

        self.send_button = tk.Button(
            frame,
            text="Send OTP",
            bg="#007acc",
            fg="white",
            command=self.send_otp
        )

        self.send_button.pack(fill="x")

        # ====================================================
        # OTP
        # ====================================================

        tk.Label(
            frame,
            text="6-digit OTP",
            bg="white"
        ).pack(
            anchor="w",
            pady=(10, 0)
        )

        self.otp_entry = tk.Entry(
            frame,
            font=("Arial", 11)
        )

        self.otp_entry.pack(
            fill="x",
            pady=(2, 6)
        )

        tk.Button(
            frame,
            text="Verify OTP",
            command=self.verify_otp
        ).pack(fill="x")

        # ====================================================
        # NEW PASSWORD
        # ====================================================

        tk.Label(
            frame,
            text="New Password (minimum 8 characters)",
            bg="white"
        ).pack(
            anchor="w",
            pady=(10, 0)
        )

        self.new_entry = tk.Entry(
            frame,
            show="*"
        )

        self.new_entry.pack(
            fill="x",
            pady=3
        )

        tk.Label(
            frame,
            text="Confirm Password",
            bg="white"
        ).pack(anchor="w")

        self.confirm_entry = tk.Entry(
            frame,
            show="*"
        )

        self.confirm_entry.pack(
            fill="x",
            pady=3
        )

        tk.Button(
            frame,
            text="Reset Password",
            bg="#007acc",
            fg="white",
            command=self.reset_password
        ).pack(
            fill="x",
            pady=(9, 0)
        )

    # ========================================================
    # SEND OTP
    # ========================================================

    def send_otp(self):

        email = self.email_entry.get().strip().lower()

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):

            messagebox.showerror(
                "Invalid Email",
                "Please enter a valid Email.",
                parent=self.window
            )

            return

        if time.monotonic() - self.last_sent < 60:

            messagebox.showwarning(
                "Wait",
                "Please wait 60 seconds.",
                parent=self.window
            )

            return

        try:

            db = get_connection()

            admin = db["admin"].find_one({
                "email": email
            })

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.window
            )

            return

        if not admin:

            messagebox.showerror(
                "Email Not Registered",
                "This email is not registered with an Admin Account.",
                parent=self.window
            )

            return

        sender = os.environ.get(
            "ELIB_SMTP_EMAIL", ""
        ).strip()

        app_password = os.environ.get(
            "ELIB_SMTP_APP_PASSWORD", ""
        ).strip()

        if not sender or not app_password:

            messagebox.showerror(
                "Email Setup Required",
                "Please configure SMTP Email and App Password.",
                parent=self.window
            )

            return

        otp = f"{secrets.randbelow(1000000):06d}"

        self.otp_digest = None
        self.verified = False
        self.admin_id = admin["_id"]
        self.email = email
        self.last_sent = time.monotonic()

        self.send_button.config(
            state="disabled"
        )

        msg = EmailMessage()

        msg["Subject"] = (
            "E-Library System Password Reset OTP"
        )

        msg["From"] = sender
        msg["To"] = email

        msg.set_content(
            f"Your E-Library System OTP is {otp}.\n"
            "It expires in 5 minutes."
        )

        # ====================================================
        # EMAIL THREAD
        # ====================================================

        def worker():

            try:

                with smtplib.SMTP_SSL(
                    "smtp.gmail.com",
                    465,
                    timeout=20
                ) as smtp:

                    smtp.login(
                        sender,
                        app_password
                    )

                    smtp.send_message(msg)

                error = None

            except Exception as e:
                error = str(e)

            def finish():

                if not self.window.winfo_exists():
                    return

                self.send_button.config(
                    state="normal"
                )

                if error:

                    self.otp_digest = None

                    messagebox.showerror(
                        "Email Error",
                        f"OTP could not be sent:\n{error}",
                        parent=self.window
                    )

                else:

                    self.otp_digest = hashlib.sha256(
                        otp.encode()
                    ).digest()

                    self.otp_expiry = (
                        time.monotonic() + 300
                    )

                    self.attempts = 0

                    messagebox.showinfo(
                        "OTP Sent",
                        "OTP sent successfully.\n"
                        "Valid for 5 minutes.",
                        parent=self.window
                    )

            try:
                self.window.after(0, finish)

            except RuntimeError:
                pass

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # ========================================================
    # VERIFY OTP
    # ========================================================

    def verify_otp(self):

        if (
            self.otp_digest is None
            or time.monotonic() > self.otp_expiry
        ):

            self.otp_digest = None

            messagebox.showerror(
                "OTP Expired",
                "Please request a new OTP.",
                parent=self.window
            )

            return

        if self.attempts >= 5:

            self.otp_digest = None

            messagebox.showerror(
                "Too Many Attempts",
                "Please request a new OTP.",
                parent=self.window
            )

            return

        self.attempts += 1

        candidate = hashlib.sha256(
            self.otp_entry.get().strip().encode()
        ).digest()

        if not hmac.compare_digest(
            candidate,
            self.otp_digest
        ):

            messagebox.showerror(
                "Invalid OTP",
                "Incorrect OTP.",
                parent=self.window
            )

            return

        self.verified = True

        messagebox.showinfo(
            "OTP Verified",
            "Enter your New Password.",
            parent=self.window
        )

    # ========================================================
    # RESET PASSWORD
    # ========================================================

    def reset_password(self):

        if (
            not self.verified
            or self.otp_digest is None
            or time.monotonic() > self.otp_expiry
        ):

            messagebox.showerror(
                "Verification Required",
                "Please verify OTP first.",
                parent=self.window
            )

            return

        password = self.new_entry.get()
        confirm = self.confirm_entry.get()

        if len(password) < 8 or password != confirm:

            messagebox.showerror(
                "Invalid Password",
                "Passwords must match and contain "
                "at least 8 characters.",
                parent=self.window
            )

            return

        try:

            db = get_connection()

            result = db["admin"].update_one(
                {
                    "_id": self.admin_id,
                    "email": self.email
                },
                {
                    "$set": {
                        "password": hash_password(password)
                    }
                }
            )

            if result.matched_count != 1:
                raise ValueError(
                    "Admin account was not found."
                )

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.window
            )

            return

        self.otp_digest = None
        self.verified = False

        messagebox.showinfo(
            "Success",
            "Password reset successfully.",
            parent=self.window
        )

        self.window.destroy()


# ============================================================
# RUN AUTHENTICATION DIRECTLY
# ============================================================

if __name__ == "__main__":

    root = tk.Tk()

    LoginWindow(root)

    root.mainloop()