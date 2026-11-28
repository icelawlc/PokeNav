"""
File: encounter_dao.py
Author: Robin Luis D. Dela Cruz
Purpose: Handles database CRUD queries and filtering for Pokémon encounter records.
"""

from database.db_connection import fetch_all, fetch_one, execute


ENCOUNTER_SELECT = """
    SELECT e.*, p.pokemon_name, l.location_name
    FROM pokemon_location e
    JOIN pokemon p ON e.pokedex_num = p.pokedex_num
    JOIN location l ON e.location_code = l.location_code
"""

ENCOUNTER_SORTABLE_COLUMNS = {
    "encounter_code": "e.encounter_code",
    "pokedex_num": "e.pokedex_num",
    "pokemon_name": "p.pokemon_name",
    "location_code": "e.location_code",
    "location_name": "l.location_name",
    "encounter_method": "e.encounter_method",
    "time_of_day": "e.time_of_day",
    "spawn_rate": "e.spawn_rate",
    "min_level": "e.min_level",
    "max_level": "e.max_level"
}


# ---------------------------------------------------------------------------
# Create Encounter
# ---------------------------------------------------------------------------

def add_encounter(pokedex_num, location_code, encounter_method,
                  time_of_day, spawn_rate, min_level, max_level):
    """Add a new encounter record."""

    _, encounter_code = execute(
        """
        INSERT INTO pokemon_location
            (pokedex_num, location_code, encounter_method, time_of_day,
             spawn_rate, min_level, max_level)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (pokedex_num, location_code, encounter_method, time_of_day,
         spawn_rate, min_level, max_level)
    )

    return encounter_code


# ---------------------------------------------------------------------------
# Read Encounter
# ---------------------------------------------------------------------------

def get_all_encounters(sort_by="encounter_code", descending=False):
    """Return all encounter records."""

    return filter_encounters(sort_by=sort_by, descending=descending)


def get_encounter(code):
    """Return a specific encounter by its primary key."""

    return fetch_one(
        ENCOUNTER_SELECT + " WHERE e.encounter_code = %s",
        (code,)
    )


# ---------------------------------------------------------------------------
# Update Encounter
# ---------------------------------------------------------------------------

def update_encounter(code, pokedex_num, location_code, encounter_method,
                     time_of_day, spawn_rate, min_level, max_level):
    """Update an existing encounter record."""

    rows_affected, _ = execute(
        """
        UPDATE pokemon_location
        SET pokedex_num = %s, location_code = %s, encounter_method = %s,
            time_of_day = %s, spawn_rate = %s, min_level = %s, max_level = %s
        WHERE encounter_code = %s
        """,
        (pokedex_num, location_code, encounter_method, time_of_day,
         spawn_rate, min_level, max_level, code)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Delete Encounter
# ---------------------------------------------------------------------------

def delete_encounter(code):
    """Delete an encounter record."""

    rows_affected, _ = execute(
        "DELETE FROM pokemon_location WHERE encounter_code = %s",
        (code,)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Filter Encounters
# ---------------------------------------------------------------------------

def filter_encounters(pokedex_num=None, location_code=None,
                      encounter_method=None, time_of_day=None,
                      sort_by="encounter_code", descending=False):
    """Return encounter records matching the selected filters."""

    conditions = []
    params = []
    filters = (
        ("pokedex_num", pokedex_num),
        ("location_code", location_code),
        ("encounter_method", encounter_method),
        ("time_of_day", time_of_day)
    )

    for key, value in filters:
        if value is not None:
            conditions.append("e." + key + " = %s")
            params.append(value)

    sql = ENCOUNTER_SELECT

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    column = ENCOUNTER_SORTABLE_COLUMNS.get(sort_by, "e.encounter_code")
    direction = "DESC" if descending else "ASC"
    sql += f" ORDER BY {column} {direction}"

    return fetch_all(sql, tuple(params))


# ---------------------------------------------------------------------------
# Dropdown Data
# ---------------------------------------------------------------------------

def get_pokemon():
    return fetch_all(
        "SELECT pokedex_num, pokemon_name FROM pokemon ORDER BY pokedex_num"
    )


def get_locations():
    return fetch_all(
        "SELECT location_code, location_name FROM location "
        "ORDER BY location_code ASC"
    )


# ---------------------------------------------------------------------------
# Region Report
# ---------------------------------------------------------------------------

def region_report(year, month):
    """Return the number of distinct trainers per region."""

    return fetch_all(
        """
        SELECT
            l.region,
            COUNT(DISTINCT ut.user_id) AS trainer_count

        FROM user_target ut

        JOIN pokemon_location pl
            ON ut.pokedex_num = pl.pokedex_num

        JOIN location l
            ON pl.location_code = l.location_code

        WHERE YEAR(ut.date_targeted) = %s
            AND MONTH(ut.date_targeted) = %s

        GROUP BY l.region

        ORDER BY l.region ASC
        """,
        (year, month)
    )

