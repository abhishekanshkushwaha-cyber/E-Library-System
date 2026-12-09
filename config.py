# ==========================================
# config.py
# E-Library System
# Configuration File
# ==========================================

import os

# ---------------- PROJECT PATH ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- DATABASE (MongoDB) ---------------- #

# Local MongoDB ke liye ye URI kaafi hai.
# Agar MongoDB Atlas (cloud) use kar rahe ho, to apna connection string yahan daalo.
MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "library_db"

# ---------------- ASSETS ---------------- #

ASSETS_FOLDER = os.path.join(BASE_DIR, "assets")
IMAGES_FOLDER = os.path.join(ASSETS_FOLDER, "images")
ICONS_FOLDER = os.path.join(ASSETS_FOLDER, "icons")

LOGO = os.path.join(IMAGES_FOLDER, "logo.png")
BACKGROUND = os.path.join(IMAGES_FOLDER, "background.jpg")

# ---------------- EXPORTS ---------------- #

EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")
PDF_FOLDER = os.path.join(EXPORT_FOLDER, "pdf")
EXCEL_FOLDER = os.path.join(EXPORT_FOLDER, "excel")
BACKUP_FOLDER = os.path.join(EXPORT_FOLDER, "backup")

# ---------------- LIBRARY INFO ---------------- #

LIBRARY_NAME = "E-Library System"

LIBRARY_ADDRESS = "Your College Name"

LIBRARY_EMAIL = "library@example.com"

LIBRARY_PHONE = "+91-9876543210"

# ---------------- LOGIN ---------------- #

DEFAULT_ADMIN_USERNAME = "admin"

DEFAULT_ADMIN_PASSWORD = "admin123"

# ---------------- FINE ---------------- #

FINE_PER_DAY = 5

# ---------------- WINDOW ---------------- #

WINDOW_WIDTH = 1200

WINDOW_HEIGHT = 700

WINDOW_TITLE = "E-Library System"

# ---------------- COLORS ---------------- #

PRIMARY_COLOR = "#003366"

SECONDARY_COLOR = "#2C3E50"

SUCCESS_COLOR = "#28A745"

WARNING_COLOR = "#FFC107"

DANGER_COLOR = "#DC3545"

BACKGROUND_COLOR = "#F5F5F5"

TEXT_COLOR = "#000000"

# ---------------- CREATE FOLDERS ---------------- #
# (database folder ab zaroori nahi kyunki data MongoDB me store hota hai,
# isliye DATABASE_FOLDER is list se hata diya gaya hai)

folders = [
 ASSETS_FOLDER,
 IMAGES_FOLDER,
 ICONS_FOLDER,
 EXPORT_FOLDER,
 PDF_FOLDER,
 EXCEL_FOLDER,
 BACKUP_FOLDER
]

for folder in folders:
 if not os.path.exists(folder):
  os.makedirs(folder)

# ---------------- END ---------------- #