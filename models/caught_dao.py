"""
File: caught_dao.py
Owner: Robin Dela Cruz
"""

from datetime import date

from database.db_connection import fetch_all, fetch_one, execute


CAUGHT_SORTABLE_COLUMNS = (
    "user_id",
    "pokedex_num",
    "date_caught",
    "first_name",
    "last_name",
    "pokemon_name"
)

CAUGHT_SELECT = """
    SELECT ut.user_id,
           u.first_name,
           u.last_name,
           ut.pokedex_num,
           p.pokemon_name,
           ut.date_caught
    FROM user_caught ut
    JOIN users u ON ut.user_id = u.user_id
    JOIN pokemon p ON ut.pokedex_num = p.pokedex_num
"""


# ---------------------------------------------------------------------------
# Create Caught
# ---------------------------------------------------------------------------

def add_caught(user_id, pokedex_num, date_caught=None):
    """Add a Pokémon to a trainer's caught list."""

    if date_caught is None:
        date_caught = date.today()

    rows_affected, _ = execute(
        """
        INSERT INTO user_caught
            (user_id, pokedex_num, date_caught)
        VALUES (%s, %s, %s)
        """,
        (user_id, pokedex_num, date_caught)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Read Caught
# ---------------------------------------------------------------------------

def get_all_caught_records(sort_by="user_id", descending=False):
    """Return all caught records with trainer and Pokémon names."""

    return filter_caught_records(
        sort_by=sort_by,
        descending=descending
    )


def get_caught(user_id, pokedex_num):
    """Return a specific caught using its composite primary key."""

    return fetch_one(
        CAUGHT_SELECT + """
        WHERE ut.user_id = %s
          AND ut.pokedex_num = %s
        """,
        (user_id, pokedex_num)
    )


# ---------------------------------------------------------------------------
# Update Caught
# ---------------------------------------------------------------------------

def update_caught(user_id, pokedex_num, date_caught):
    """Update the date of an existing caught record."""

    rows_affected, _ = execute(
        """
        UPDATE user_caught
        SET date_caught = %s
        WHERE user_id = %s
          AND pokedex_num = %s
        """,
        (date_caught, user_id, pokedex_num)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Delete Caught
# ---------------------------------------------------------------------------

def delete_caught(user_id, pokedex_num):
    """Delete a specific caught record."""

    rows_affected, _ = execute(
        """
        DELETE FROM user_caught
        WHERE user_id = %s
          AND pokedex_num = %s
        """,
        (user_id, pokedex_num)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Filter Caught
# ---------------------------------------------------------------------------

def filter_caught_records(user_id=None, pokedex_num=None, date_caught=None,
                   sort_by="user_id", descending=False):
    """Return caught records matching the provided filters."""

    conditions = []
    params = []

    if user_id is not None:
        conditions.append("ut.user_id = %s")
        params.append(user_id)

    if pokedex_num is not None:
        conditions.append("ut.pokedex_num = %s")
        params.append(pokedex_num)

    if date_caught is not None:
        conditions.append("ut.date_caught = %s")
        params.append(date_caught)

    query = CAUGHT_SELECT

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort_by not in CAUGHT_SORTABLE_COLUMNS:
        sort_by = "user_id"

    direction = "DESC" if descending else "ASC"

    query += f" ORDER BY {sort_by} {direction}"

    return fetch_all(query, params)


# ---------------------------------------------------------------------------
# Dropdown Data
# ---------------------------------------------------------------------------

def get_trainers_for_caught_records():
    """Return trainer IDs and names for caught selection."""

    return fetch_all(
        """
        SELECT user_id, first_name, last_name
        FROM users
        ORDER BY user_id
        """
    )


def get_pokemon_for_caught_records():
    """Return Pokédex numbers and names for caught selection."""

    return fetch_all(
        """
        SELECT pokedex_num, pokemon_name
        FROM pokemon
        ORDER BY pokedex_num
        """
    )
