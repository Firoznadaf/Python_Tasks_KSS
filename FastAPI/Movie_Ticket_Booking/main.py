# ============================================================
#  FastAPI Movie Ticket Booking System - SQLite Database Version
# ============================================================
from datetime import datetime
import sqlite3
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

tags_metadata = [
    {"name": "Movies", "description": "Add, list, update, soft-delete, and search movies."},
    {"name": "Deleted & Restore", "description": "View soft-deleted movies and restore them."},
    {"name": "Bookings", "description": "Book movie tickets, cancel tickets, and view bookings."},
    {"name": "Availability", "description": "View shows with available seats."},
    {"name": "Database & Health", "description": "Inspect SQLite tables and API status."},
]

app = FastAPI(
    title="Movie Ticket Booking System",
    description="FastAPI + SQLite Movie Ticket Booking API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=tags_metadata,
)

DB_NAME = "movie_booking.db"

# ============================================================
#  DATABASE CONNECTION
# ============================================================

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# ============================================================
#  CREATE DATABASE TABLES
# ============================================================

def create_tables():
    conn = get_db()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT,
                show_time TEXT NOT NULL,
                price REAL NOT NULL,
                total_seats INTEGER NOT NULL,
                available_seats INTEGER NOT NULL,
                is_deleted INTEGER NOT NULL DEFAULT 0,
                deleted_at TEXT
            )
        """)

        cursor.execute("PRAGMA table_info(movies)")
        existing_cols = {row["name"] for row in cursor.fetchall()}
        if "is_deleted" not in existing_cols:
            cursor.execute("ALTER TABLE movies ADD COLUMN is_deleted INTEGER NOT NULL DEFAULT 0")
        if "deleted_at" not in existing_cols:
            cursor.execute("ALTER TABLE movies ADD COLUMN deleted_at TEXT")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                seats_booked INTEGER NOT NULL,
                total_amount REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'booked',
                booked_at TEXT NOT NULL,
                cancelled_at TEXT,
                FOREIGN KEY(movie_id) REFERENCES movies(id)
                ON DELETE CASCADE
            )
        """)

        conn.commit()
    finally:
        conn.close()


create_tables()

# ============================================================
#  REQUEST SCHEMAS
# ============================================================

class MovieCreate(BaseModel):
    title: str
    genre: Optional[str] = None
    show_time: str
    price: float
    total_seats: int

class MovieUpdate(BaseModel):
    title: Optional[str] = None
    genre: Optional[str] = None
    show_time: Optional[str] = None
    price: Optional[float] = None
    total_seats: Optional[int] = None

class BookingCreate(BaseModel):
    customer_name: str
    seats_booked: int

# ============================================================
#  RESPONSE SCHEMAS
# ============================================================

class ErrorResponse(BaseModel):
    detail: str

class MessageResponse(BaseModel):
    message: str

class HomeResponse(BaseModel):
    message: str
    status: str

class MovieResponse(BaseModel):
    id: int
    title: str
    genre: Optional[str] = None
    show_time: str
    price: float
    total_seats: int
    available_seats: int
    is_deleted: bool = False
    deleted_at: Optional[str] = None

class MovieCreateResponse(BaseModel):
    message: str
    movie: MovieResponse

class BookingResponse(BaseModel):
    id: int
    movie_id: int
    customer_name: str
    seats_booked: int
    total_amount: float
    status: str
    booked_at: str
    cancelled_at: Optional[str] = None

class BookingCreateResponse(BaseModel):
    message: str
    booking: BookingResponse

class BookingCancelResponse(BaseModel):
    message: str
    booking: BookingResponse

class BookingDetailResponse(BaseModel):
    id: int
    movie_id: int
    movie_title: str
    show_time: str
    customer_name: str
    seats_booked: int
    total_amount: float
    status: str
    booked_at: str
    cancelled_at: Optional[str] = None

class MoviesTableResponse(BaseModel):
    count: int
    rows: list[MovieResponse]

class BookingsTableResponse(BaseModel):
    count: int
    rows: list[BookingResponse]

class ViewDBResponse(BaseModel):
    movies: MoviesTableResponse
    bookings: BookingsTableResponse

# ============================================================
#  1. ADD MOVIE
# ============================================================

@app.post(
    "/movies",
    response_model=MovieCreateResponse,
    status_code=201,
    tags=["Movies"],
    summary="Add a new movie",
    responses={400: {"model": ErrorResponse, "description": "Invalid movie details"}},
)
def add_movie(movie: MovieCreate):
    if not movie.title.strip():
        raise HTTPException(400, "Movie title is required")
    if not movie.show_time.strip():
        raise HTTPException(400, "Show time is required")
    if movie.price < 0:
        raise HTTPException(400, "Price cannot be negative")
    if movie.total_seats <= 0:
        raise HTTPException(400, "Total seats must be greater than zero")

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO movies (title, genre, show_time, price, total_seats, available_seats)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            movie.title.strip(),
            movie.genre.strip() if movie.genre else None,
            movie.show_time.strip(),
            movie.price,
            movie.total_seats,
            movie.total_seats,
        ))
        conn.commit()

        cursor.execute("SELECT * FROM movies WHERE id = ?", (cursor.lastrowid,))
        created_movie = dict(cursor.fetchone())
        return {
            "message": "Movie added successfully",
            "movie": created_movie,
        }
    finally:
        conn.close()

# ============================================================
#  2. GET ALL MOVIES
# ============================================================

@app.get("/movies", response_model=list[MovieResponse], tags=["Movies"], summary="Get all movies")
def get_movies():
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE is_deleted = 0")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

# ============================================================
#  3. GET MOVIE BY ID
# ============================================================

@app.get(
    "/movies/{id}",
    response_model=MovieResponse,
    tags=["Movies"],
    summary="Get movie by ID",
    responses={404: {"model": ErrorResponse, "description": "Movie not found"}},
)
def get_movie(id: int):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE id = ? AND is_deleted = 0", (id,))
        movie = cursor.fetchone()
        if movie is None:
            raise HTTPException(404, "Movie not found")
        return dict(movie)
    finally:
        conn.close()

# ============================================================
#  4. UPDATE MOVIE
# ============================================================

@app.put(
    "/movies/{id}",
    response_model=MovieResponse,
    tags=["Movies"],
    summary="Update movie details",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid update data"},
        404: {"model": ErrorResponse, "description": "Movie not found"},
    },
)
def update_movie(id: int, movie: MovieUpdate):
    update_data = movie.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(400, "No fields provided to update")

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE id = ? AND is_deleted = 0", (id,))
        existing = cursor.fetchone()
        if existing is None:
            raise HTTPException(404, "Movie not found")

        new_title = update_data.get("title", existing["title"])
        if not new_title or not new_title.strip():
            raise HTTPException(400, "Movie title cannot be empty")

        new_genre = update_data["genre"] if "genre" in update_data else existing["genre"]
        if isinstance(new_genre, str):
            new_genre = new_genre.strip() or None

        new_show_time = update_data.get("show_time", existing["show_time"])
        if not new_show_time or not new_show_time.strip():
            raise HTTPException(400, "Show time cannot be empty")

        new_price = update_data.get("price", existing["price"])
        if new_price < 0:
            raise HTTPException(400, "Price cannot be negative")

        new_total_seats = update_data.get("total_seats", existing["total_seats"])
        if new_total_seats <= 0:
            raise HTTPException(400, "Total seats must be greater than zero")

        booked_seats = existing["total_seats"] - existing["available_seats"]
        if new_total_seats < booked_seats:
            raise HTTPException(400, "Total seats cannot be less than booked seats")

        new_available_seats = new_total_seats - booked_seats

        cursor.execute("""
            UPDATE movies
            SET title = ?, genre = ?, show_time = ?, price = ?, total_seats = ?, available_seats = ?
            WHERE id = ?
        """, (
            new_title.strip(),
            new_genre,
            new_show_time.strip(),
            new_price,
            new_total_seats,
            new_available_seats,
            id,
        ))
        conn.commit()

        cursor.execute("SELECT * FROM movies WHERE id = ?", (id,))
        return dict(cursor.fetchone())
    finally:
        conn.close()

# ============================================================
#  5. DELETE MOVIE (SOFT DELETE)
# ============================================================

@app.delete(
    "/movies/{id}",
    response_model=MovieCreateResponse,
    tags=["Movies"],
    summary="Soft delete a movie",
    responses={
        400: {"model": ErrorResponse, "description": "Cannot delete a movie with active bookings"},
        404: {"model": ErrorResponse, "description": "Movie not found"},
    },
)
def delete_movie(id: int):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE id = ? AND is_deleted = 0", (id,))
        if cursor.fetchone() is None:
            raise HTTPException(404, "Movie not found")

        cursor.execute(
            "SELECT 1 FROM bookings WHERE movie_id = ? AND status = 'booked' LIMIT 1",
            (id,),
        )
        if cursor.fetchone() is not None:
            raise HTTPException(400, "Cannot delete a movie with active bookings")

        deleted_at = datetime.now().isoformat(timespec="seconds")
        cursor.execute(
            "UPDATE movies SET is_deleted = 1, deleted_at = ? WHERE id = ?",
            (deleted_at, id),
        )
        conn.commit()

        cursor.execute("SELECT * FROM movies WHERE id = ?", (id,))
        return {
            "message": "Movie soft-deleted successfully",
            "movie": dict(cursor.fetchone()),
        }
    finally:
        conn.close()

# ============================================================
#  5A. GET DELETED MOVIES
# ============================================================

@app.get(
    "/deleted-movies",
    response_model=list[MovieResponse],
    tags=["Deleted & Restore"],
    summary="Get soft-deleted movies",
)
def get_deleted_movies():
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE is_deleted = 1 ORDER BY id")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

# ============================================================
#  5B. RESTORE A DELETED MOVIE
# ============================================================

@app.put(
    "/restore-movie/{id}",
    response_model=MovieCreateResponse,
    tags=["Deleted & Restore"],
    summary="Restore a soft-deleted movie",
    responses={
        400: {"model": ErrorResponse, "description": "Movie is not deleted"},
        404: {"model": ErrorResponse, "description": "Movie not found"},
    },
)
def restore_movie(id: int):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE id = ?", (id,))
        movie = cursor.fetchone()
        if movie is None:
            raise HTTPException(404, "Movie not found")
        if not movie["is_deleted"]:
            raise HTTPException(400, "Movie is not deleted")

        cursor.execute(
            "UPDATE movies SET is_deleted = 0, deleted_at = NULL WHERE id = ?",
            (id,),
        )
        conn.commit()

        cursor.execute("SELECT * FROM movies WHERE id = ?", (id,))
        return {
            "message": "Movie restored successfully",
            "movie": dict(cursor.fetchone()),
        }
    finally:
        conn.close()

# ============================================================
#  6. BOOK MOVIE TICKET
# ============================================================

@app.post(
    "/book-ticket/{id}",
    response_model=BookingCreateResponse,
    status_code=201,
    tags=["Bookings"],
    summary="Book movie tickets",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid seat count or not enough seats"},
        404: {"model": ErrorResponse, "description": "Movie not found"},
    },
)
def book_ticket(id: int, booking: BookingCreate):
    if booking.seats_booked <= 0:
        raise HTTPException(400, "Seats booked must be greater than zero")
    if not booking.customer_name.strip():
        raise HTTPException(400, "Customer name is required")

    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute(
            "SELECT price, available_seats FROM movies WHERE id = ? AND is_deleted = 0",
            (id,),
        )
        movie = cursor.fetchone()
        if movie is None:
            raise HTTPException(404, "Movie not found")

        if movie["available_seats"] < booking.seats_booked:
            raise HTTPException(400, "Not enough seats available")

        total_amount = round(booking.seats_booked * movie["price"], 2)
        booked_at = datetime.now().isoformat(timespec="seconds")

        cursor.execute("""
            UPDATE movies
            SET available_seats = available_seats - ?
            WHERE id = ?
        """, (booking.seats_booked, id))

        cursor.execute("""
            INSERT INTO bookings
            (movie_id, customer_name, seats_booked, total_amount, status, booked_at, cancelled_at)
            VALUES (?, ?, ?, ?, 'booked', ?, NULL)
        """, (
            id,
            booking.customer_name.strip(),
            booking.seats_booked,
            total_amount,
            booked_at,
        ))

        booking_id = cursor.lastrowid
        conn.commit()

        cursor.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,))
        created_booking = dict(cursor.fetchone())
        return {
            "message": "Tickets booked successfully",
            "booking": created_booking,
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise HTTPException(500, "Booking failed")
    finally:
        conn.close()

# ============================================================
#  7. CANCEL BOOKED TICKET
# ============================================================

@app.post(
    "/cancel-ticket/{id}",
    response_model=BookingCancelResponse,
    tags=["Bookings"],
    summary="Cancel a booked ticket",
    responses={
        400: {"model": ErrorResponse, "description": "Booking is already cancelled"},
        404: {"model": ErrorResponse, "description": "Booking not found"},
    },
)
def cancel_ticket(id: int):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("SELECT * FROM bookings WHERE id = ?", (id,))
        booking = cursor.fetchone()
        if booking is None:
            raise HTTPException(404, "Booking not found")

        if booking["status"] == "cancelled":
            raise HTTPException(400, "Booking is already cancelled")

        cancelled_at = datetime.now().isoformat(timespec="seconds")

        cursor.execute("""
            UPDATE bookings
            SET status = 'cancelled', cancelled_at = ?
            WHERE id = ?
        """, (cancelled_at, id))

        cursor.execute("""
            UPDATE movies
            SET available_seats = available_seats + ?
            WHERE id = ?
        """, (booking["seats_booked"], booking["movie_id"]))

        conn.commit()

        cursor.execute("SELECT * FROM bookings WHERE id = ?", (id,))
        updated_booking = dict(cursor.fetchone())
        return {
            "message": "Ticket cancelled successfully",
            "booking": updated_booking,
        }
    except HTTPException:
        conn.rollback()
        raise
    except Exception:
        conn.rollback()
        raise HTTPException(500, "Cancellation failed")
    finally:
        conn.close()

# ============================================================
#  8. GET AVAILABLE SHOWS
# ============================================================

@app.get(
    "/available-shows",
    response_model=list[MovieResponse],
    tags=["Availability"],
    summary="Get available shows",
)
def available_shows():
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM movies WHERE available_seats > 0 AND is_deleted = 0 ORDER BY id")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

# ============================================================
#  9. GET ALL BOOKINGS
# ============================================================

@app.get(
    "/bookings",
    response_model=list[BookingDetailResponse],
    tags=["Bookings"],
    summary="Get all bookings",
)
def get_bookings():
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                bookings.id,
                bookings.movie_id,
                movies.title AS movie_title,
                movies.show_time,
                bookings.customer_name,
                bookings.seats_booked,
                bookings.total_amount,
                bookings.status,
                bookings.booked_at,
                bookings.cancelled_at
            FROM bookings
            JOIN movies ON bookings.movie_id = movies.id
            ORDER BY bookings.id DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

# ============================================================
#  10. SEARCH MOVIE BY NAME
# ============================================================

@app.get(
    "/search-movie/{name}",
    response_model=list[MovieResponse],
    tags=["Movies"],
    summary="Search movies by title",
    responses={404: {"model": ErrorResponse, "description": "No movies found"}},
)
def search_movie(name: str):
    conn = get_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM movies WHERE title LIKE ? AND is_deleted = 0",
            ("%" + name + "%",),
        )
        movies = [dict(row) for row in cursor.fetchall()]
        if not movies:
            raise HTTPException(404, "No movies found")
        return movies
    finally:
        conn.close()

# ============================================================
#  11. VIEW DATABASE
# ============================================================

@app.get(
    "/view-db",
    response_model=ViewDBResponse,
    tags=["Database & Health"],
    summary="View SQLite database tables",
)
def view_db():
    conn = get_db()
    try:
        cursor = conn.cursor()
        data = {}
        for table in ("movies", "bookings"):
            cursor.execute(f"SELECT * FROM {table}")
            rows = [dict(row) for row in cursor.fetchall()]
            data[table] = {
                "count": len(rows),
                "rows": rows,
            }
        return data
    finally:
        conn.close()

# ============================================================
#  HOME API
# ============================================================

@app.get(
    "/",
    response_model=HomeResponse,
    tags=["Database & Health"],
    summary="API home status",
)
def home():
    return {
        "message": "Welcome to Movie Ticket Booking System",
        "status": "Running successfully",
    }