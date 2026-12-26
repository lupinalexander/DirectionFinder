import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from database.connection import (
    DATABASE_VERSION,
    DATABASE_MIGRATIONS,
    get_connection,
    get_database_version,
    initialize_database,
    migrate_database
)


class MigrationTests(unittest.TestCase):
    """Тестирование первоначальной инициализации и миграций БД."""

    def setUp(self):
        """Создаём временную физическую базу данных."""

        # Create a temporary directory.
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        # Define the temporary database path.
        self.database_path = Path(self.temp_dir.name) / "test.db"

        # Establish a database connection.
        self.connection = get_connection(self.database_path)
        self.addCleanup(self.connection.close)

    def test_initial_version(self):
        """Проверяем версию новой пустой базы данных."""

        self.assertEqual(
            get_database_version(self.connection),
            0
        )

    def test_initialization(self):
        """Проверяем первоначальное создание базы данных."""

        initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            DATABASE_VERSION
        )

        cursor = self.connection.execute("""
            SELECT *
            FROM viewCurrentPlayerSettings
        """)

        player = cursor.fetchone()

        self.assertIsNotNone(player)
        self.assertEqual(player["playerName"], "Игрок 1")
        self.assertEqual(player["boardWidth"], 10)
        self.assertEqual(player["boardHeight"], 10)
        self.assertEqual(player["foxCount"], 8)
        self.assertEqual(player["languageCode"], "ru")

    def test_repeated_initialization(self):
        """Проверяем повторную инициализацию базы данных."""

        initialize_database(self.connection)

        # Change the default player name.
        self.connection.execute("""
            UPDATE dataPlayers
            SET playerName = 'Александр'
        """)

        self.connection.commit()

        # Initialize the database again.
        initialize_database(self.connection)

        cursor = self.connection.execute("""
            SELECT playerName
            FROM dataPlayers
        """)

        players = cursor.fetchall()

        self.assertEqual(len(players), 1)
        self.assertEqual(players[0]["playerName"], "Александр")

    def test_newer_database_version(self):
        """Проверяем защиту от более новой версии базы данных."""

        newer_version = DATABASE_VERSION + 1

        self.connection.execute(
            f"PRAGMA user_version = {newer_version};"
        )

        with self.assertRaises(RuntimeError):
            initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            newer_version
        )

    def test_unversioned_database(self):
        """Проверяем защиту непустой базы данных без версии."""

        self.connection.execute("""
            CREATE TABLE existingTable
            (
                id INTEGER PRIMARY KEY
            )
        """)

        self.connection.commit()

        with self.assertRaises(RuntimeError):
            initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            0
        )

    def test_migration_from_version_1(self):
        """Проверяем обновление базы с сохранением данных игрока."""

        # Создаём базу данных первой версии.
        with patch("database.connection.DATABASE_VERSION", 1):
            initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            1
        )

        # Имитируем изменение настроек пользователем.
        self.connection.execute("""
            UPDATE dataPlayers
            SET playerName = 'Александр'
            WHERE idPlayer = 1
        """)

        self.connection.execute("""
            UPDATE dataPlayerSettings
            SET boardWidth = 15,
                boardHeight = 12,
                foxCount = 20
            WHERE idPlayer = 1
        """)

        self.connection.commit()

        # Обновляем базу до актуальной версии.
        initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            DATABASE_VERSION
        )

        # Проверяем сохранность пользовательских данных.
        row = self.connection.execute("""
            SELECT
                playerName,
                boardWidth,
                boardHeight,
                foxCount
            FROM viewCurrentPlayerSettings
        """).fetchone()

        self.assertIsNotNone(row)
        self.assertEqual(row["playerName"], "Александр")
        self.assertEqual(row["boardWidth"], 15)
        self.assertEqual(row["boardHeight"], 12)
        self.assertEqual(row["foxCount"], 20)

    def test_migration_rollback(self):
        """Проверяем откат всех изменений при ошибке миграции."""

        # Искусственно создаём ошибку во второй миграции.
        # Повторное создание представлений должно вызвать ошибку.
        with patch.dict(
            DATABASE_MIGRATIONS,
            {2: ("views.sql", "views.sql")}
        ):
            with self.assertRaises(sqlite3.OperationalError):
                initialize_database(self.connection)

        # Проверяем завершение транзакции.
        self.assertFalse(self.connection.in_transaction)

        # Версия базы должна остаться исходной.
        self.assertEqual(
            get_database_version(self.connection),
            0
        )

        # Проверяем отсутствие частично созданных объектов.
        row = self.connection.execute("""
            SELECT COUNT(*)
            FROM sqlite_master
            WHERE type IN ('table', 'view')
              AND name NOT LIKE 'sqlite_%'
        """).fetchone()

        self.assertEqual(row[0], 0)

        # После устранения ошибки инициализация должна работать.
        initialize_database(self.connection)

        self.assertEqual(
            get_database_version(self.connection),
            DATABASE_VERSION
        )