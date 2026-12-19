
from database import get_db_connection


def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Donors table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT NOT NULL,
        password_hash TEXT
    )
    """)

    # NGOs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ngos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        location TEXT NOT NULL,
        phone TEXT,
        password_hash TEXT
    )
    """)

    # Add missing columns to existing databases
    for table in ["donors", "ngos"]:
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [row["name"] for row in cursor.fetchall()]

        if "password_hash" not in columns:
            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN password_hash TEXT"
            )

        if table == "ngos" and "phone" not in columns:
            cursor.execute(
                "ALTER TABLE ngos ADD COLUMN phone TEXT"
            )

    # Donations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donor_id INTEGER,
        blanket_quantity INTEGER NOT NULL,
        status TEXT DEFAULT 'Available'
    )
    """)

    # Donation requests table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donation_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ngo_id INTEGER NOT NULL,
        blanket_quantity INTEGER NOT NULL,
        status TEXT DEFAULT 'Pending'
    )
    """)

    # Allocations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donation_allocations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donation_id INTEGER NOT NULL,
        request_id INTEGER NOT NULL,
        blanket_quantity INTEGER NOT NULL,
        distribution_status TEXT DEFAULT 'Distributed'
    )
    """)

    conn.commit()
    conn.close()
