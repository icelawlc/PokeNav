"""
File: target_dao.py
Owner: Robin Luis D. Dela Cruz
Purpose: Handles database CRUD queries and filtering
for User Target Pokémon records.
"""

from datetime import date

from database.db_connection import fetch_all, fetch_one, execute


TARGET_SORTABLE_COLUMNS = (
    "user_id",
    "pokedex_num",
    "date_targeted",
    "first_name",
    "last_name",
    "pokemon_name"
)

TARGET_SELECT = """
    SELECT ut.user_id,
           u.first_name,
           u.last_name,
           ut.pokedex_num,
           p.pokemon_name,
           ut.date_targeted
    FROM user_target ut
    JOIN users u ON ut.user_id = u.user_id
    JOIN pokemon p ON ut.pokedex_num = p.pokedex_num
"""


# ---------------------------------------------------------------------------
# Create Target
# ---------------------------------------------------------------------------

def add_target(user_id, pokedex_num, date_targeted=None):
    """Add a Pokémon to a trainer's target list."""

    if date_targeted is None:
        date_targeted = date.today()

    rows_affected, _ = execute(
        """
        INSERT INTO user_target
            (user_id, pokedex_num, date_targeted)
        VALUES (%s, %s, %s)
        """,
        (user_id, pokedex_num, date_targeted)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Read Target
# ---------------------------------------------------------------------------

def get_all_targets(sort_by="user_id", descending=False):
    """Return all target records with trainer and Pokémon names."""

    return filter_targets(
        sort_by=sort_by,
        descending=descending
    )


def get_target(user_id, pokedex_num):
    """Return a specific target using its composite primary key."""

    return fetch_one(
        TARGET_SELECT + """
        WHERE ut.user_id = %s
          AND ut.pokedex_num = %s
        """,
        (user_id, pokedex_num)
    )


# ---------------------------------------------------------------------------
# Update Target
# ---------------------------------------------------------------------------

def update_target(user_id, pokedex_num, date_targeted):
    """Update the date of an existing target record."""

    rows_affected, _ = execute(
        """
        UPDATE user_target
        SET date_targeted = %s
        WHERE user_id = %s
          AND pokedex_num = %s
        """,
        (date_targeted, user_id, pokedex_num)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Delete Target
# ---------------------------------------------------------------------------

def delete_target(user_id, pokedex_num):
    """Delete a specific target record."""

    rows_affected, _ = execute(
        """
        DELETE FROM user_target
        WHERE user_id = %s
          AND pokedex_num = %s
        """,
        (user_id, pokedex_num)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Filter Target
# ---------------------------------------------------------------------------

def filter_targets(user_id=None, pokedex_num=None,
                   sort_by="user_id", descending=False):
    """Return target records matching the provided filters."""

    conditions = []
    params = []

    if user_id is not None:
        conditions.append("ut.user_id = %s")
        params.append(user_id)

    if pokedex_num is not None:
        conditions.append("ut.pokedex_num = %s")
        params.append(pokedex_num)

    query = TARGET_SELECT

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort_by not in TARGET_SORTABLE_COLUMNS:
        sort_by = "user_id"

    direction = "DESC" if descending else "ASC"

    query += f" ORDER BY {sort_by} {direction}"

    return fetch_all(query, params)


# ---------------------------------------------------------------------------
# Dropdown Data
# ---------------------------------------------------------------------------

def get_trainers_for_targets():
    """Return trainer IDs and names for target selection."""

    return fetch_all(
        """
        SELECT user_id, first_name, last_name
        FROM users
        ORDER BY user_id
        """
    )


def get_pokemon_for_targets():
    """Return Pokédex numbers and names for target selection."""

    return fetch_all(
        """
        SELECT pokedex_num, pokemon_name
        FROM pokemon
        ORDER BY pokedex_num
        """
    )


# ---------------------------------------------------------------------------
# Target Pokemon Report
# ---------------------------------------------------------------------------

def target_pokemon_report(year, month):
    """Return target and caught trainer counts per Pokemon."""

    return fetch_all(
        """
        SELECT
            p.pokemon_name,
            COUNT(DISTINCT ut.user_id) AS target_count,
            COUNT(DISTINCT uc.user_id) AS caught_count

        FROM user_target ut

        JOIN pokemon p
            ON ut.pokedex_num = p.pokedex_num

        LEFT JOIN user_caught uc
            ON ut.user_id = uc.user_id
            AND ut.pokedex_num = uc.pokedex_num

        WHERE YEAR(ut.date_targeted) = %s
            AND MONTH(ut.date_targeted) = %s

        GROUP BY p.pokedex_num, p.pokemon_name

        ORDER BY target_count DESC, p.pokemon_name ASC
        """,
        (year, month)
    )
