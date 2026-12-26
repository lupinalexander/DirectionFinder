"""Database connection and initialization."""

import os
import sqlite3
import sys
from pathlib import Path


# Database file name.
DATABASE_NAME = "DirectionFinder.db"

# Application directory name.
APP_NAME = "DirectionFinder"

# Portable mode marker file.
PORTABLE_MARKER = "portable.ini"

# Current database schema version.
DATABASE_VERSION = 2

# Database migration scripts grouped by target schema version.
DATABASE_MIGRATIONS = {
    1: ("schema.sql", "seed.sql"),
    2: ("views.sql",),
}

def get_database_path() -> Path:
    """Determine the database path based on the application mode."""

    # Development mode: running from Python source files.
    if not getattr(sys, "frozen", False):
        project_dir = Path(__file__).resolve().parent.parent
        return project_dir / "data" / DATABASE_NAME

    # Compiled application directory.
    app_dir = Path(sys.executable).resolve().parent

    # Portable mode: marker file exists next to the executable.
    if (app_dir / PORTABLE_MARKER).is_file():
        return app_dir / DATABASE_NAME

    # Standard mode: store data in the user's local application data.
    local_app_data = Path(os.environ["LOCALAPPDATA"])

    return local_app_data / APP_NAME / DATABASE_NAME

def get_connection(database_path: Path | None = None) -> sqlite3.Connection:
    """Create and configure a SQLite database connection."""

    # Determine the database path if it was not explicitly provided.
    if database_path is None:
        database_path = get_database_path()

    # Create the database directory if it does not exist.
    database_path.parent.mkdir(parents=True, exist_ok=True)

    # Establish a database connection.
    connection = sqlite3.connect(database_path)

    try:
        # Enable foreign key enforcement.
        connection.execute("PRAGMA foreign_keys = ON;")

        # Allow access to query results by column name.
        connection.row_factory = sqlite3.Row

        return connection

    except Exception:
        connection.close()
        raise

def get_database_version(connection: sqlite3.Connection) -> int:
    """Return the current database schema version."""

    cursor = connection.execute("PRAGMA user_version;")

    return cursor.fetchone()[0]

def migrate_database(
    connection: sqlite3.Connection,
    current_version: int
) -> None:
    """Upgrade the database to the current schema version."""

    # Locate the directory containing SQL scripts.
    database_dir = Path(__file__).resolve().parent

    # Prevent implicit commit of an existing transaction.
    if connection.in_transaction:
        raise RuntimeError(
            "Database migration requires a clean connection."
        )

    # Prepare SQL scripts for all required migrations.
    scripts = []

    # Process migrations in ascending version order.
    for version in range(current_version + 1, DATABASE_VERSION + 1):

        # Verify that the migration is registered.
        if version not in DATABASE_MIGRATIONS:
            raise RuntimeError(
                f"Migration for database version {version} is missing."
            )

        # Read all SQL scripts for the target version.
        for filename in DATABASE_MIGRATIONS[version]:

            script_path = database_dir / filename

            script = script_path.read_text(encoding="utf-8")

            scripts.append(script)

        # Update the database schema version.
        scripts.append(f"PRAGMA user_version = {version};")

    # Combine all migration scripts into a single SQL batch.
    migration_sql = "\n".join(scripts)

    # Execute all migrations within a single transaction.
    try:
        connection.executescript(f"""
            BEGIN IMMEDIATE;

            {migration_sql}

            COMMIT;
        """)

    except sqlite3.Error:
        connection.rollback()
        raise

def initialize_database(connection: sqlite3.Connection) -> None:
    """Initialize or upgrade the database schema."""

    # Get the current database schema version.
    current_version = get_database_version(connection)

    # The database is already up to date.
    if current_version == DATABASE_VERSION:
        return

    # Prevent an older application from modifying a newer database.
    if current_version > DATABASE_VERSION:
        raise RuntimeError(
            f"Database version {current_version} is newer than "
            f"the supported version {DATABASE_VERSION}."
        )

    # Prevent initialization of an existing unversioned database.
    if current_version == 0:

        cursor = connection.execute("""
            SELECT COUNT(*)
            FROM sqlite_master
            WHERE name NOT LIKE 'sqlite_%'
        """)

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                "Cannot initialize a non-empty unversioned database."
            )

    # Apply all required database migrations.
    migrate_database(connection, current_version)