"""
File: db_connection.py
Owner: Enrique Mateo A. Cruz
Purpose: 
"""

import os
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": os.environ.get("POKENAV_DB_HOST", "localhost"),
    "port": int(os.environ.get("POKENAV_DB_PORT", "3306")),
    "user": os.environ.get("POKENAV_DB_USER", "root"),
    "password": os.environ.get("POKENAV_DB_PASSWORD", ""),
    "database": os.environ.get("POKENAV_DB_NAME", "pokenav_db"),

    # auto gives up after 5s instead of freezing the GUI if MySQL cant be reached
    "connection_timeout": 5,
}


def get_connection():
    """Open and return a new connection to pokenav_db.

    The caller is responsible for closing it. Most code should use the
    helpers below instead, which open and close the connection for you.
    """
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all(query, params=None):
    """Run a SELECT and return every row as a list of dicts.

    Each dict maps column name -> value, e.g. {"user_id": 1, "first_name": "Ash"}.
    Returns an empty list if nothing matched.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        cursor.close()
        return rows
    finally:
        conn.close()


def fetch_one(query, params=None):
    """Run a SELECT and return the first row as a dict, or None if no match."""
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        row = cursor.fetchone()
        cursor.fetchall()  # clears any leftover rows so the cursor can close
        cursor.close()
        return row
    finally:
        conn.close()


def execute(query, params=None):
    """Run one INSERT, UPDATE or DELETE and commit it.

    Returns (rows_affected, last_insert_id). last_insert_id is the new
    AUTO_INCREMENT id after an INSERT, and 0 otherwise.
    If the query fails, nothing is saved and the error is raised.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        result = (cursor.rowcount, cursor.lastrowid or 0)
        cursor.close()
        return result
    except Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def execute_many(statements):
    """Run several INSERT/UPDATE/DELETE statements as ONE transaction.

    statements: list of (query, params) tuples.
    Either every statement is saved, or (if any one fails) none of them are.
    Returns the total number of rows affected.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        total = 0
        for query, params in statements:
            cursor.execute(query, params or ())
            total += cursor.rowcount
        conn.commit()
        cursor.close()
        return total
    except Error:
        conn.rollback()
        raise
    finally:
        conn.close()


def test_connection():
    """Return True if the database can be reached, printing the reason if not."""
    try:
        conn = get_connection()
        conn.close()
        return True
    except Error as e:
        print(f"[db_connection] Could not connect to MySQL: {e}")
        return False


if __name__ == "__main__":
    if test_connection():
        count = fetch_one("SELECT COUNT(*) AS n FROM pokemon")["n"]
        print(f"Connected to {DB_CONFIG['database']} — {count} Pokémon found.")
