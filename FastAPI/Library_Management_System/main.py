# ============================================================
# FastAPI Library Management System - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi
# Run: uvicorn library_mongo_updated:app --reload
# ============================================================

from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mongoengine import (
    connect, Document,
    StringField, IntField, FloatField, BooleanField,
    DateField, DateTimeField, ObjectIdField
)
import certifi

# ------------------------------------------------------------
#  FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# MongoDB Atlas Connection
# ------------------------------------------------------------
MONGO_URL = "mongodb+srv://hemanthperali30_db_user:Hemanth04@cluster1.r4ifdjz.mongodb.net/library_db?retryWrites=true&w=majority"
connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
#  Library Rules (change these as needed)
# ------------------------------------------------------------
LOAN_DAYS = 1       # number of days a book can be kept
FINE_PER_DAY = 5.0    # fine charged for every overdue day

# ------------------------------------------------------------
#  MongoDB Model 1 : Books  (collection: books)
# ------------------------------------------------------------
class BookDB(Document):
    id = IntField(primary_key=True)
    title = StringField(required=True)
    author = StringField(required=True)
    year = IntField(required=True)
    is_deleted = BooleanField(default=False)
    deleted_at = DateTimeField()                    # optional

    meta = {
        "collection": "books"
    }

# ------------------------------------------------------------
#  MongoDB Model 2 : Issue Records  (collection: issue_records)
# ------------------------------------------------------------
class IssueRecordDB(Document):
    book_id = IntField(required=True)               # FK -> books.id

    status = StringField(default="Issued")
    is_issued = BooleanField(default=True)
    is_returned = BooleanField(default=False)

    issued_date = DateField(required=True)
    issued_time = StringField(required=True)
    returned_date = DateField()                     # optional
    returned_time = StringField()                   # optional
    due_date = DateField(required=True)

    meta = {
        "collection": "issue_records"
    }

# ------------------------------------------------------------
#  MongoDB Model 3 : Overdue Records  (collection: overdue_records)
# ------------------------------------------------------------
class OverdueRecordDB(Document):
    issue_record_id = ObjectIdField(required=True)  # FK -> issue_records._id
    book_id = IntField(required=True)               # FK -> books.id

    status = StringField(default="Overdue")
    due_date = DateField(required=True)
    returned_date = DateField()                     # optional
    overdue_days = IntField(default=0)
    fine_amount = FloatField(default=0.0)
    fine_paid = BooleanField(default=False)

    meta = {
        "collection": "overdue_records"
    }

# ------------------------------------------------------------
#  Pydantic Schemas
# ------------------------------------------------------------
class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int

class BookUpdate(BaseModel):
    title: str
    author: str
    year: int

# ------------------------------------------------------------
#  Helper Functions
# ------------------------------------------------------------
# MongoEngine may return a datetime for date fields, so normalise to date
def as_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value

# Work out overdue status and fine.
# overdue_days = days past due_date, fine = overdue_days x FINE_PER_DAY
def calculate_fine(due_date, end_date):
    overdue_days = (as_date(end_date) - as_date(due_date)).days

    if overdue_days > 0:
        return True, overdue_days, overdue_days * FINE_PER_DAY

    return False, 0, 0.0

# Convert a Book document into a dictionary
def book_to_dict(book):
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "year": book.year
    }

# Convert an Issue Record document into a dictionary
def record_to_dict(record):
    return {
        "record_id": str(record.id),
        "book_id": record.book_id,
        "status": record.status,
        "is_issued": record.is_issued,
        "is_returned": record.is_returned,
        "issued_date": str(as_date(record.issued_date)),
        "issued_time": record.issued_time,
        "returned_date": str(as_date(record.returned_date)) if record.returned_date else None,
        "returned_time": record.returned_time,
        "due_date": str(as_date(record.due_date))
    }

# Convert an Overdue Record document into a dictionary
def overdue_to_dict(overdue):
    book = BookDB.objects(id=overdue.book_id).first()

    return {
        "overdue_id": str(overdue.id),
        "issue_record_id": str(overdue.issue_record_id),
        "book_id": overdue.book_id,
        "title": book.title if book else None,
        "status": overdue.status,
        "due_date": str(as_date(overdue.due_date)),
        "returned_date": str(as_date(overdue.returned_date)) if overdue.returned_date else None,
        "overdue_days": overdue.overdue_days,
        "fine_amount": overdue.fine_amount,
        "fine_paid": overdue.fine_paid
    }

# Find a book by ID or raise a proper error
# Soft-deleted books are treated as "not found" unless include_deleted=True
# (is_deleted__ne=True also matches books that have no is_deleted field)
def get_book_or_404(book_id: int, include_deleted: bool = False):
    if include_deleted:
        book = BookDB.objects(id=book_id).first()
    else:
        book = BookDB.objects(id=book_id, is_deleted__ne=True).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book

# Find the open (currently issued) record of a book
def get_open_record(book_id: int):
    return IssueRecordDB.objects(book_id=book_id, is_issued=True).first()

# Create or update the overdue record of one issue record
def save_overdue(issue_record, overdue_days, fine, status, returned_date=None):
    overdue = OverdueRecordDB.objects(issue_record_id=issue_record.id).first()

    if not overdue:
        overdue = OverdueRecordDB(
            issue_record_id=issue_record.id,
            book_id=issue_record.book_id,
            due_date=issue_record.due_date
        )

    overdue.status = status
    overdue.overdue_days = overdue_days
    overdue.fine_amount = fine
    overdue.returned_date = returned_date
    overdue.save()

    return overdue

# Find every issued book that is now past its due date, mark it as
# "Overdue" and keep its row in the overdue_records collection up to date.
# Called before the overdue and issued-books listings.
def refresh_overdue():
    today = datetime.now().date()

    for record in IssueRecordDB.objects(is_issued=True):
        is_overdue, overdue_days, fine = calculate_fine(record.due_date, today)

        if is_overdue:
            save_overdue(record, overdue_days, fine, "Overdue")

            if record.status != "Overdue":
                record.status = "Overdue"
                record.save()

# ------------------------------------------------------------
#  Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Welcome to Library Management System"}

# ------------------------------------------------------------
#  1. ADD NEW BOOK
# ------------------------------------------------------------
@app.post("/books")
def add_book(book: Book):

    # Check duplicate ID (deleted books keep their ID too)
    existing = BookDB.objects(id=book.id).first()

    if existing:
        if existing.is_deleted:
            raise HTTPException(status_code=400, detail="ID belongs to a deleted book, restore it instead")
        raise HTTPException(status_code=400, detail="Book ID already exists")

    new_book = BookDB(
        id=book.id,
        title=book.title,
        author=book.author,
        year=book.year
    )

    new_book.save()

    return {"message": "Book added successfully", "data": book_to_dict(new_book)}

# ------------------------------------------------------------
#  2. GET ALL BOOKS
# ------------------------------------------------------------
@app.get("/books")
def get_books():

    data = [book_to_dict(book) for book in BookDB.objects(is_deleted__ne=True)]

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#  3. GET AVAILABLE BOOKS
# ------------------------------------------------------------
@app.get("/available-books")
def get_available_books():

    issued_ids = IssueRecordDB.objects(is_issued=True).distinct("book_id")

    data = [book_to_dict(book) for book in BookDB.objects(id__nin=issued_ids, is_deleted__ne=True)]

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#  4. GET ISSUED BOOKS  (uses both collections)
# ------------------------------------------------------------
@app.get("/issued-books")
def get_issued_books():

    refresh_overdue()

    today = datetime.now().date()
    data = []

    for record in IssueRecordDB.objects(is_issued=True):
        book = BookDB.objects(id=record.book_id).first()

        if book:
            is_overdue, overdue_days, fine = calculate_fine(record.due_date, today)

            item = book_to_dict(book)
            item["status"] = record.status
            item["issued_date"] = str(as_date(record.issued_date))
            item["due_date"] = str(as_date(record.due_date))
            item["overdue_days"] = overdue_days
            item["fine_amount"] = fine
            data.append(item)

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#   GET OVERDUE BOOKS
# ------------------------------------------------------------
@app.get("/overdue-books")
def get_overdue_books():

    refresh_overdue()

    data = [overdue_to_dict(o) for o in OverdueRecordDB.objects(status="Overdue")]

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#   GET ALL OVERDUE RECORDS 
# ------------------------------------------------------------
@app.get("/overdue-records")
def get_overdue_records(fine_paid: Optional[bool] = None):

    refresh_overdue()

    if fine_paid is None:
        records = OverdueRecordDB.objects()
    else:
        records = OverdueRecordDB.objects(fine_paid=fine_paid)

    data = [overdue_to_dict(o) for o in records]

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#  5. SEARCH BOOK BY TITLE
# ------------------------------------------------------------
@app.get("/search-book/{title}")
def search_book(title: str):

    # case-insensitive partial match
    books = BookDB.objects(title__icontains=title, is_deleted__ne=True)

    if not books:
        raise HTTPException(status_code=404, detail="No book found with this title")

    data = [book_to_dict(book) for book in books]

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#  6. GET BOOK BY ID
# ------------------------------------------------------------
@app.get("/books/{book_id}")
def get_book(book_id: int):

    book = get_book_or_404(book_id)

    return book_to_dict(book)

# ------------------------------------------------------------
#  7. UPDATE BOOK DETAILS
# ------------------------------------------------------------
@app.put("/books/{book_id}")
def update_book(book_id: int, updated: BookUpdate):

    book = get_book_or_404(book_id)

    book.title = updated.title
    book.author = updated.author
    book.year = updated.year

    book.save()

    return {"message": "Updated successfully", "data": book_to_dict(book)}

# ------------------------------------------------------------
#  8. DELETE BOOK  (SOFT DELETE)
# ------------------------------------------------------------
@app.delete("/books/{book_id}")
def delete_book(book_id: int):

    book = get_book_or_404(book_id)

    if get_open_record(book.id):
        raise HTTPException(status_code=400, detail="Cannot delete an issued book")

    book.is_deleted = True
    book.deleted_at = datetime.now()
    book.save()

    return {"message": "Deleted successfully", "data": book_to_dict(book)}

# ------------------------------------------------------------
#  9. GET DELETED BOOKS
# ------------------------------------------------------------
@app.get("/deleted-books")
def get_deleted_books():

    data = []

    for book in BookDB.objects(is_deleted=True):
        item = book_to_dict(book)
        item["deleted_at"] = book.deleted_at.isoformat() if book.deleted_at else None
        data.append(item)

    return {"count": len(data), "data": data}

# ------------------------------------------------------------
#  10. RESTORE A DELETED BOOK
# ------------------------------------------------------------
@app.put("/restore-book/{book_id}")
def restore_book(book_id: int):

    book = get_book_or_404(book_id, include_deleted=True)

    if not book.is_deleted:
        raise HTTPException(status_code=400, detail="Book is not deleted")

    book.is_deleted = False
    book.deleted_at = None
    book.save()

    return {"message": "Book restored successfully", "data": book_to_dict(book)}

# ------------------------------------------------------------
#  11. ISSUE A BOOK
# ------------------------------------------------------------
@app.post("/issue-book/{book_id}")
def issue_book(book_id: int):

    book = get_book_or_404(book_id)

    if get_open_record(book.id):
        raise HTTPException(status_code=400, detail="Book is already issued")

    now = datetime.now()

    record = IssueRecordDB(
        book_id=book.id,
        status="Issued",
        is_issued=True,
        is_returned=False,
        issued_date=now.date(),
        issued_time=now.strftime("%H:%M:%S"),
        due_date=(now + timedelta(days=LOAN_DAYS)).date()
    )
    record.save()

    return {"message": "Book issued successfully", "data": record_to_dict(record)}

# ------------------------------------------------------------
#  12. RETURN A BOOK
# ------------------------------------------------------------
@app.post("/return-book/{book_id}")
def return_book(book_id: int):

    book = get_book_or_404(book_id)

    record = get_open_record(book.id)

    if not record:
        raise HTTPException(status_code=400, detail="Book is not issued")

    now = datetime.now()

    record.status = "Returned"
    record.is_issued = False
    record.is_returned = True
    record.returned_date = now.date()
    record.returned_time = now.strftime("%H:%M:%S")
    record.save()

    overdue_data = None
    is_overdue, overdue_days, fine = calculate_fine(record.due_date, now.date())

    if is_overdue:
        overdue = save_overdue(record, overdue_days, fine, "Returned", now.date())
        overdue_data = overdue_to_dict(overdue)

    return {
        "message": "Book returned successfully",
        "data": record_to_dict(record),
        "overdue": overdue_data
    }

# ------------------------------------------------------------
# 13. PAY FINE
# ------------------------------------------------------------
@app.put("/pay-fine/{book_id}")
def pay_fine(book_id: int):

    get_book_or_404(book_id, include_deleted=True)

    if OverdueRecordDB.objects(book_id=book_id, status="Overdue").first():
        raise HTTPException(status_code=400, detail="Return the book before paying the fine")

    overdue = OverdueRecordDB.objects(
        book_id=book_id, status="Returned", fine_paid=False, fine_amount__gt=0
    ).first()

    if not overdue:
        raise HTTPException(status_code=400, detail="No unpaid fine for this book")

    overdue.fine_paid = True
    overdue.save()

    return {"message": "Fine paid successfully", "data": overdue_to_dict(overdue)}