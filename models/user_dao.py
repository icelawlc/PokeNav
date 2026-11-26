"""
File: user_dao.py
Owner: Enrique Mateo A. Cruz
Purpose: Handles database CRUD queries and filtering for the Users Records.
"""

from datetime import date

from database.db_connection import fetch_all, fetch_one, execute, execute_many

# columns the UI is allowed to update used as a whitelist so a column name
EDITABLE_COLUMNS = ("last_name", "first_name", "hometown", "registration_date")

# columns the UI is allowed to sort by (same reason as above)
SORTABLE_COLUMNS = ("user_id", "last_name", "first_name", "hometown", "registration_date")


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

def add_user(last_name, first_name, hometown, registration_date=None):
    """Insert a new trainer and return their new user_id.

    registration_date defaults to today if not given.
    """
    if registration_date is None:
        registration_date = date.today()

    _, new_id = execute(
        """
        INSERT INTO users (last_name, first_name, hometown, registration_date)
        VALUES (%s, %s, %s, %s)
        """,
        (last_name, first_name, hometown, registration_date),
    )
    return new_id


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

def get_all_users(sort_by="user_id", descending=False):
    """Return every user as a list of dicts, sorted by one column."""
    if sort_by not in SORTABLE_COLUMNS:
        sort_by = "user_id"
    direction = "DESC" if descending else "ASC"
    return fetch_all(f"SELECT * FROM users ORDER BY {sort_by} {direction}")


def get_user_by_id(user_id):
    """Return one user as a dict, or None if that id doesn't exist."""
    return fetch_one("SELECT * FROM users WHERE user_id = %s", (user_id,))


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------

def update_user(user_id, **changes):
    """Update only the fields you pass in. Returns True if a row was changed.

    Example: update_user(4, hometown="Pallet Town")
    Passing a field as None clears it (stores NULL), e.g. update_user(4, hometown=None).
    Fields you don't pass are left as they are.
    """
    # keeps only real editable columns, unknown keys are ignored
    fields = {k: v for k, v in changes.items() if k in EDITABLE_COLUMNS}
    if not fields:
        return False

    set_clause = ", ".join(f"{column} = %s" for column in fields)
    params = list(fields.values()) + [user_id]

    rows_affected, _ = execute(f"UPDATE users SET {set_clause} WHERE user_id = %s", params)
    return rows_affected > 0


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

def delete_user(user_id):
    """Delete a user together with their targeted and caught records.

    user_target and user_caught both point at users(user_id) through a
    foreign key, so MySQL refuses to delete a user who still has rows there.
    The child rows are removed first, all in one transaction: if anything
    fails, nothing is deleted. Returns True if the user existed.
    """
    if get_user_by_id(user_id) is None:
        return False

    execute_many([
        ("DELETE FROM user_target WHERE user_id = %s", (user_id,)),
        ("DELETE FROM user_caught WHERE user_id = %s", (user_id,)),
        ("DELETE FROM users WHERE user_id = %s", (user_id,)),
    ])
    return True


# ---------------------------------------------------------------------------
# Filter
# ---------------------------------------------------------------------------

def filter_users(name=None, hometown=None, registered_from=None, registered_to=None,
                 sort_by="user_id", descending=False):
    """Return users matching every filter that was given (empty ones are ignored).

    name            - partial match on first OR last name ("ash" finds Ash Ketchum)
    hometown        - partial match on hometown ("pallet" finds Pallet Town)
    registered_from - earliest registration date, inclusive ('YYYY-MM-DD' or date)
    registered_to   - latest registration date, inclusive

    Calling it with no filters returns every user.
    """
    conditions = []
    params = []

    if name:
        conditions.append("(first_name LIKE %s OR last_name LIKE %s)")
        params += [f"%{name}%", f"%{name}%"]

    if hometown:
        conditions.append("hometown LIKE %s")
        params.append(f"%{hometown}%")

    if registered_from:
        conditions.append("registration_date >= %s")
        params.append(registered_from)

    if registered_to:
        conditions.append("registration_date <= %s")
        params.append(registered_to)

    query = "SELECT * FROM users"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort_by not in SORTABLE_COLUMNS:
        sort_by = "user_id"
    query += f" ORDER BY {sort_by} {'DESC' if descending else 'ASC'}"

    return fetch_all(query, params)


def get_all_hometowns():
    """Return the distinct hometowns, A-Z. Handy for filling a filter dropdown."""
    rows = fetch_all(
        "SELECT DISTINCT hometown FROM users WHERE hometown IS NOT NULL ORDER BY hometown"
    )
    return [row["hometown"] for row in rows]


# ---------------------------------------------------------------------------
# Trainer Registration Report
# ---------------------------------------------------------------------------

def trainer_registration_report(year, month):
    """Trainers registered in a given year and month, grouped by the primary
    type of their target Pokémon.

    Returns a list of dicts, one per type, largest group first:
        {"primary_type": "Water", "trainer_count": 3,
         "trainers": "Gary Oak, Ice Pogi, Misty Waterflower"}

    How it works:
      users  --(user_id)-->  user_target  --(pokedex_num)-->  pokemon
      1. Join each user to their targets, then each target to its Pokémon
         row to get the primary type.
      2. Keep only users whose registration_date is inside that month.
      3. Group by primary type; count DISTINCT users so a trainer targeting
         two Water Pokémon is counted once under Water. A trainer with
         targets of different types appears under each of those types.
    Trainers with no targets have no type, so they don't appear.
    """
    year, month = int(year), int(month)
    start = date(year, month, 1)

    # first day of the next month, december rolls over to january next year
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    return fetch_all(
        """
        SELECT p.primary_type,
               COUNT(DISTINCT u.user_id) AS trainer_count,
               GROUP_CONCAT(DISTINCT CONCAT(u.first_name, ' ', u.last_name)
                            ORDER BY CONCAT(u.first_name, ' ', u.last_name)
                            SEPARATOR ', ') AS trainers
        FROM users u
        JOIN user_target ut ON ut.user_id = u.user_id
        JOIN pokemon p      ON p.pokedex_num = ut.pokedex_num
        WHERE u.registration_date >= %s
          AND u.registration_date <  %s
        GROUP BY p.primary_type
        ORDER BY trainer_count DESC, p.primary_type
        """,
        (start, end),
    )


def count_registrations(year, month):
    """Total trainers registered in that month (with or without targets)."""
    year, month = int(year), int(month)
    start = date(year, month, 1)
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    row = fetch_one(
        "SELECT COUNT(*) AS n FROM users WHERE registration_date >= %s AND registration_date < %s",
        (start, end),
    )
    return row["n"]
