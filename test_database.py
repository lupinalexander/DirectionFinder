import sqlite3
import unittest
from pathlib import Path


# Directory containing SQL scripts.
DATABASE_DIR = Path(__file__).resolve().parent / "database"


class DatabaseTests(unittest.TestCase):
    """Тестирование структуры и целостности базы данных."""

    def setUp(self):
        """Создаём новую базу данных в памяти перед каждым тестом."""

        # Create an in-memory SQLite database.
        self.connection = sqlite3.connect(":memory:")

        # Close the connection after each test.
        self.addCleanup(self.connection.close)

        # Enable foreign key enforcement.
        self.connection.execute("PRAGMA foreign_keys = ON;")

        # Read SQL scripts.
        schema = (DATABASE_DIR / "schema.sql").read_text(
            encoding="utf-8"
        )

        seed = (DATABASE_DIR / "seed.sql").read_text(
            encoding="utf-8"
        )

        # Create database tables.
        self.connection.executescript(schema)

        # Insert initial data.
        self.connection.executescript(seed)

    def test_tables_created(self):
        """Проверяем наличие всех необходимых таблиц."""

        cursor = self.connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
        """)

        actual_tables = {row[0] for row in cursor.fetchall()}

        expected_tables = {
            "refLanguages",
            "refSignalModes",
            "refMarkingModes",
            "dataPlayers",
            "dataPlayerSettings",
            "dataAppSettings"
        }

        self.assertEqual(actual_tables, expected_tables)

    def test_initial_data(self):
        """Проверяем количество записей после инициализации."""

        expected_counts = {
            "refLanguages": 2,
            "refSignalModes": 3,
            "refMarkingModes": 3,
            "dataPlayers": 1,
            "dataPlayerSettings": 1,
            "dataAppSettings": 1
        }

        for table, expected_count in expected_counts.items():
            with self.subTest(table=table):

                cursor = self.connection.execute(
                    f"SELECT COUNT(*) FROM {table}"
                )

                actual_count = cursor.fetchone()[0]

                self.assertEqual(actual_count, expected_count)

    def test_foreign_keys_enabled(self):
        """Проверяем включение контроля внешних ключей."""

        cursor = self.connection.execute(
            "PRAGMA foreign_keys;"
        )

        self.assertEqual(cursor.fetchone()[0], 1)

    def test_foreign_key_integrity(self):
        """Проверяем отсутствие нарушений внешних ключей."""

        cursor = self.connection.execute(
            "PRAGMA foreign_key_check;"
        )

        self.assertEqual(cursor.fetchall(), [])

    def test_database_integrity(self):
        """Проверяем внутреннюю целостность базы данных."""

        cursor = self.connection.execute(
            "PRAGMA integrity_check;"
        )

        self.assertEqual(cursor.fetchall(), [("ok",)])

    def test_empty_player_name(self):
        """Проверяем запрет пустого имени игрока."""

        for name in ("", "   "):
            with self.subTest(name=name):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.connection.execute("""
                        INSERT INTO dataPlayers (playerName)
                        VALUES (?)
                    """, (name,))

    def test_duplicate_player_name(self):
        """Проверяем запрет повторяющихся имён игроков."""

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("""
                INSERT INTO dataPlayers (playerName)
                SELECT playerName
                FROM dataPlayers
                LIMIT 1
            """)

    def test_invalid_board_size(self):
        """Проверяем запрет некорректных размеров поля."""

        for width, height in ((0, 10), (10, 0), (-1, 10), (10, -1)):
            with self.subTest(width=width, height=height):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.connection.execute("""
                        UPDATE dataPlayerSettings
                        SET boardWidth = ?,
                            boardHeight = ?
                    """, (width, height))

    def test_invalid_fox_count(self):
        """Проверяем запрет нулевого и отрицательного числа лис."""

        for count in (0, -1):
            with self.subTest(count=count):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.connection.execute("""
                        UPDATE dataPlayerSettings
                        SET foxCount = ?
                    """, (count,))

    def test_fox_count_without_groups(self):
        """Проверяем ограничение количества лис без группировки."""

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("""
                UPDATE dataPlayerSettings
                SET boardWidth = 10,
                    boardHeight = 10,
                    foxCount = 101,
                    allowMultipleFoxes = 0
            """)

    def test_fox_count_with_groups(self):
        """Проверяем возможность размещения 101 лисы в 100 клетках."""

        self.connection.execute("""
            UPDATE dataPlayerSettings
            SET boardWidth = 10,
                boardHeight = 10,
                foxCount = 101,
                allowMultipleFoxes = 1
        """)

        cursor = self.connection.execute("""
            SELECT foxCount
            FROM dataPlayerSettings
        """)

        self.assertEqual(cursor.fetchone()[0], 101)

    def test_invalid_language(self):
        """Проверяем запрет выбора несуществующего языка."""

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("""
                UPDATE dataPlayerSettings
                SET idLanguage = -1
            """)

    def test_single_app_settings(self):
        """Проверяем запрет второй записи настроек приложения."""

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute("""
                INSERT INTO dataAppSettings
                (
                    idAppSettings,
                    idCurrentPlayer
                )
                SELECT
                    2,
                    idCurrentPlayer
                FROM dataAppSettings
            """)