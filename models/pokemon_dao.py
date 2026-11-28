"""
File: pokemon_dao.py
Owner: Keith Isaac C. Kua
Purpose: Handles database CRUD queries and filtering for the Pokémon Record.
"""

from database.db_connection import fetch_all, fetch_one, execute
from datetime import date


def add_pokemon(pokedex_num, pokemon_name, primary_type, secondary_type, p_class, height_m, weight_kg, description):
    """Adds a new Pokémon record to the database."""
    sec_val = secondary_type if secondary_type and secondary_type != "None" else None
    query = """
        INSERT INTO pokemon (pokedex_num, pokemon_name, primary_type, secondary_type, class, height_m, weight_kg, description)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    rows_affected, _ = execute(
        query,
        (pokedex_num, pokemon_name, primary_type, sec_val, p_class, height_m, weight_kg, description)
    )
    return rows_affected > 0


def update_pokemon(pokedex_num, pokemon_name, primary_type, secondary_type, p_class, height_m, weight_kg, description):
    """Updates an existing Pokémon record identified by Pokédex Number."""
    sec_val = secondary_type if secondary_type and secondary_type != "None" else None
    query = """
        UPDATE pokemon
        SET pokemon_name = %s, primary_type = %s, secondary_type = %s, class = %s,
            height_m = %s, weight_kg = %s, description = %s
        WHERE pokedex_num = %s
    """
    rows_affected, _ = execute(
        query,
        (pokemon_name, primary_type, sec_val, p_class, height_m, weight_kg, description, pokedex_num)
    )
    return rows_affected > 0


def delete_pokemon(pokedex_num):
    """Deletes a Pokémon record (raises MySQL Error if referenced by foreign keys)."""
    rows_affected, _ = execute("DELETE FROM pokemon WHERE pokedex_num = %s", (pokedex_num,))
    return rows_affected > 0


def get_pokemon_by_dex(pokedex_num):
    """Views a specific Pokémon record using its Pokédex Number."""
    return fetch_one("SELECT * FROM pokemon WHERE pokedex_num = %s", (pokedex_num,))


def filter_pokemon(primary_type=None, p_class=None, min_weight=None):
    """Lists all Pokémon records or filters by Primary Type, Class, and/or minimum Weight."""
    query = "SELECT * FROM pokemon WHERE 1=1"
    params = []

    if primary_type and primary_type != "All":
        query += " AND (primary_type = %s OR secondary_type = %s)"
        params.extend([primary_type, primary_type])
    if p_class and p_class != "All":
        query += " AND class = %s"
        params.append(p_class)
    if min_weight is not None and str(min_weight).strip() != "":
        query += " AND weight_kg >= %s"
        params.append(float(min_weight))

    query += " ORDER BY pokedex_num ASC"
    return fetch_all(query, tuple(params))

def get_next_pokedex_num():
    """Returns the next available Pokédex number (MAX + 1)."""
    row = fetch_one("SELECT COALESCE(MAX(pokedex_num), 0) + 1 AS next_num FROM pokemon")
    return row["next_num"] if row else 1

def pokemon_class_report(year):
    """For a given year, returns each month and Pokémon class with:
      - total_caught: total Pokémon caught of that class in that month
      - unique_trainers: number of distinct trainers who caught that class
      - trainers: comma-separated list of distinct trainer names
    """
    year = int(year)
    start = date(year, 1, 1)
    end = date(year + 1, 1, 1)

    return fetch_all(
        """
        SELECT MONTH(uc.date_caught) AS month_num,
               MONTHNAME(uc.date_caught) AS month_name,
               p.class AS pokemon_class,
               COUNT(*) AS total_caught,
               COUNT(DISTINCT uc.user_id) AS unique_trainers,
               GROUP_CONCAT(DISTINCT CONCAT(u.first_name, ' ', u.last_name)
                            ORDER BY CONCAT(u.first_name, ' ', u.last_name)
                            SEPARATOR ', ') AS trainers
        FROM user_caught uc
        JOIN pokemon p ON p.pokedex_num = uc.pokedex_num
        JOIN users u   ON u.user_id = uc.user_id
        WHERE uc.date_caught >= %s
          AND uc.date_caught <  %s
        GROUP BY MONTH(uc.date_caught), MONTHNAME(uc.date_caught), p.class
        ORDER BY MONTH(uc.date_caught) ASC, total_caught DESC, p.class ASC
        """,
        (start, end),
    )
