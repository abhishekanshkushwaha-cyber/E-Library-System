# ==========================================
# create_database.py
# E-Library System
# MongoDB Database Creation
# ==========================================

from pymongo import MongoClient, ASCENDING
from pymongo.errors import DuplicateKeyError

# ==========================================
# CONNECT TO MONGODB
# ==========================================
# Agar MongoDB local machine par chal raha hai to ye URI kaafi hai.
# Agar MongoDB Atlas (cloud) use kar rahe ho, to apna connection string yahan daalo.

client = MongoClient("mongodb://localhost:27017/")
db = client["library_db"]

# ==========================================
# COLLECTIONS
# ==========================================

admin_col = db["admin"]
books_col = db["books"]
categories_col = db["categories"]
authors_col = db["authors"]
publishers_col = db["publishers"]
students_col = db["students"]
staff_col = db["staff"]
issue_books_col = db["issue_books"]
reservation_col = db["reservation"]
fine_col = db["fine"]
notifications_col = db["notifications"]

# ==========================================
# UNIQUE INDEXES
# (SQLite ke UNIQUE constraints ka MongoDB equivalent)
# ==========================================

admin_col.create_index([("username", ASCENDING)], unique=True)
categories_col.create_index([("category_name", ASCENDING)], unique=True)
authors_col.create_index([("author_name", ASCENDING)], unique=True)
publishers_col.create_index([("publisher_name", ASCENDING)], unique=True)

# ==========================================
# INSERT DEFAULT ADMIN CREDENTIALS
# (INSERT OR IGNORE jaisa behavior)
# ==========================================

try:
 admin_col.insert_one({
 "username": "admin",
 "password": "admin123"
 })
except DuplicateKeyError:
 # Admin pehle se maujood hai, dobara insert nahi hoga
 pass

# ==========================================
# INSERT SAMPLE BOOK DATA
# ==========================================

sample_book = {
 "book_name": "Python Programming",
 "author": "John Doe",
 "category": None,
 "publisher": None,
 "isbn": None,
 "quantity": 1,
 "available": 1,
 "shelf": None
}

# Duplicate na ho isliye check kar rahe hain (book_name + author ke basis par)
existing_book = books_col.find_one({
 "book_name": sample_book["book_name"],
 "author": sample_book["author"]
})

if not existing_book:
 books_col.insert_one(sample_book)

# ==========================================
# DONE
# ==========================================

print("=" * 45)
print(" Library Database Created Successfully ")
print(" Database Name : library_db (MongoDB)")
print(" Default Login")
print(" Username : admin")
print(" Password : admin123")
print(" Sample book added successfully!")
print("=" * 45)