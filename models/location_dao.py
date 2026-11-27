"""
File: location_dao.py
Owner: Robin Luis D. Dela Cruz
Purpose: Handles database CRUD queries and filtering for the Location Records.
"""

from database.db_connection import fetch_all, fetch_one, execute


# ---------------------------------------------------------------------------
# Location Record
# ---------------------------------------------------------------------------

LOCATION_EDITABLE_COLUMNS = (
    "location_name",
    "location_type",
    "region"
)

LOCATION_SORTABLE_COLUMNS = (
    "location_code",
    "location_name",
    "location_type",
    "region"
)


# ---------------------------------------------------------------------------
# Create Location
# ---------------------------------------------------------------------------

def add_location(location_code, location_name, location_type, region):
    """Insert a new location record."""

    rows_affected, _ = execute(
        """
        INSERT INTO location
            (location_code, location_name, location_type, region)
        VALUES (%s, %s, %s, %s)
        """,
        (location_code, location_name, location_type, region)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Read Location
# ---------------------------------------------------------------------------

def get_all_locations(sort_by="location_code", descending=False):
    """Return all location records."""

    if sort_by not in LOCATION_SORTABLE_COLUMNS:
        sort_by = "location_code"

    direction = "DESC" if descending else "ASC"

    return fetch_all(
        f"SELECT * FROM location ORDER BY {sort_by} {direction}"
    )


def get_location_by_code(location_code):
    """Return a specific location using its location code."""

    return fetch_one(
        "SELECT * FROM location WHERE location_code = %s",
        (location_code,)
    )


# ---------------------------------------------------------------------------
# Update Location
# ---------------------------------------------------------------------------

def update_location(location_code, **changes):
    """Update the provided fields of an existing location."""

    fields = {
        k: v for k, v in changes.items()
        if k in LOCATION_EDITABLE_COLUMNS
    }

    if not fields:
        return False

    set_clause = ", ".join(
        f"{column} = %s" for column in fields
    )

    params = list(fields.values()) + [location_code]

    rows_affected, _ = execute(
        f"UPDATE location SET {set_clause} WHERE location_code = %s",
        params
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Delete Location
# ---------------------------------------------------------------------------

def delete_location(location_code):
    """Delete a location that is not referenced by encounter records."""

    rows_affected, _ = execute(
        "DELETE FROM location WHERE location_code = %s",
        (location_code,)
    )

    return rows_affected > 0


# ---------------------------------------------------------------------------
# Filter Location
# ---------------------------------------------------------------------------

def filter_locations(location_code=None, name=None,
                     location_type=None, region=None,
                     sort_by="location_code", descending=False):
    """Return locations matching the provided filters."""

    conditions = []
    params = []

    if location_code:
        conditions.append("location_code = %s")
        params.append(location_code)

    if name:
        conditions.append("location_name LIKE %s")
        params.append(f"%{name}%")

    if location_type:
        conditions.append("location_type = %s")
        params.append(location_type)

    if region:
        conditions.append("region = %s")
        params.append(region)

    query = "SELECT * FROM location"

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    if sort_by not in LOCATION_SORTABLE_COLUMNS:
        sort_by = "location_code"

    direction = "DESC" if descending else "ASC"

    query += f" ORDER BY {sort_by} {direction}"

    return fetch_all(query, params)


def get_all_location_types():
    """Return distinct location types for dropdown menus."""

    rows = fetch_all(
        """
        SELECT DISTINCT location_type
        FROM location
        WHERE location_type IS NOT NULL
        ORDER BY location_type
        """
    )

    return [row["location_type"] for row in rows]


def get_all_regions():
    """Return distinct regions for dropdown menus."""

    rows = fetch_all(
        """
        SELECT DISTINCT region
        FROM location
        WHERE region IS NOT NULL
        ORDER BY region
        """
    )

    return [row["region"] for row in rows]
