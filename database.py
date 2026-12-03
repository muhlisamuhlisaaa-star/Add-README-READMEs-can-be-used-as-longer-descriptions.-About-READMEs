
import sqlite3
from datetime import datetime

DB_NAME = "ishmarket.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                joined_at TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                company TEXT,
                title TEXT,
                description TEXT,
                salary TEXT,
                region TEXT,
                district TEXT,
                phone TEXT,
                photo TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS saved (
                user_id INTEGER,
                job_id INTEGER,
                UNIQUE(user_id, job_id)
            )
        """)


def add_user(user_id):
    with connect() as db:
        db.execute(
            "INSERT OR IGNORE INTO users VALUES (?, ?)",
            (user_id, datetime.now().isoformat())
        )


def add_job(user_id, company, title, description,
            salary, region, district, phone, photo=None):
    with connect() as db:
        cursor = db.execute("""
            INSERT INTO jobs
            (user_id, company, title, description, salary,
             region, district, phone, photo, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)
        """, (
            user_id, company, title, description, salary,
            region, district, phone, photo, datetime.now().isoformat()
        ))
        return cursor.lastrowid


def get_job(job_id):
    with connect() as db:
        return db.execute(
            "SELECT * FROM jobs WHERE id = ?", (job_id,)
        ).fetchone()


def get_jobs(region=None):
    with connect() as db:
        if region:
            return db.execute("""
                SELECT * FROM jobs
                WHERE status = 'approved'
                AND (region LIKE ? OR district LIKE ?)
                ORDER BY id DESC
            """, (f"%{region}%", f"%{region}%")).fetchall()

        return db.execute("""
            SELECT * FROM jobs
            WHERE status = 'approved'
            ORDER BY id DESC
        """).fetchall()


def get_my_jobs(user_id):
    with connect() as db:
        return db.execute("""
            SELECT * FROM jobs
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()


def get_pending():
    with connect() as db:
        return db.execute("""
            SELECT * FROM jobs
            WHERE status = 'pending'
            ORDER BY id ASC
        """).fetchall()


def set_status(job_id, status):
    with connect() as db:
        db.execute(
            "UPDATE jobs SET status = ? WHERE id = ?",
            (status, job_id)
        )


def delete_job(job_id, user_id):
    with connect() as db:
        db.execute("""
            DELETE FROM jobs
            WHERE id = ? AND user_id = ?
            AND status != 'approved'
        """, (job_id, user_id))


def save_job(user_id, job_id):
    with connect() as db:
        db.execute("""
            INSERT OR IGNORE INTO saved (user_id, job_id)
            VALUES (?, ?)
        """, (user_id, job_id))


def get_saved(user_id):
    with connect() as db:
        return db.execute("""
            SELECT jobs.* FROM jobs
            JOIN saved ON jobs.id = saved.job_id
            WHERE saved.user_id = ?
            AND jobs.status = 'approved'
            ORDER BY jobs.id DESC
        """, (user_id,)).fetchall()


def get_stats():
    with connect() as db:
        users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        total = db.execute(
            "SELECT COUNT(*) FROM jobs"
        ).fetchone()[0]

        pending = db.execute(
            "SELECT COUNT(*) FROM jobs WHERE status = 'pending'"
        ).fetchone()[0]

        approved = db.execute(
            "SELECT COUNT(*) FROM jobs WHERE status = 'approved'"
        ).fetchone()[0]

        rejected = db.execute(
            "SELECT COUNT(*) FROM jobs WHERE status = 'rejected'"
        ).fetchone()[0]

        return {
            "users": users,
            "total": total,
            "pending": pending,
            "approved": approved,
            "rejected": rejected
        }


init_db()
