
import sqlite3
import os
from pathlib import Path

# Store saves separately for each player and operating system.
if os.name == "nt":
    SAVE_FOLDER = (
        Path(os.environ.get("LOCALAPPDATA", Path.home()))
        / "SoundboardRNG"
    )
else:
    SAVE_FOLDER = (
        Path.home()
        / ".local"
        / "share"
        / "SoundboardRNG"
    )

SAVE_FOLDER.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = SAVE_FOLDER / "game_save.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS player (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                coins INTEGER NOT NULL DEFAULT 5000
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS collection (
                card_name TEXT PRIMARY KEY,
                obtained INTEGER NOT NULL DEFAULT 0
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                setting TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        connection.execute("""
            INSERT OR IGNORE INTO player (id, coins)
            VALUES (1, 5000)
        """)


def load_coins():
    with get_connection() as connection:
        result = connection.execute(
            "SELECT coins FROM player WHERE id = 1"
        ).fetchone()

    return result[0] if result else 5000


def save_coins(coins):
    with get_connection() as connection:
        connection.execute(
            "UPDATE player SET coins = ? WHERE id = 1",
            (coins,)
        )


def load_collection():
    with get_connection() as connection:
        results = connection.execute(
            "SELECT card_name, obtained FROM collection"
        ).fetchall()

    return {
        card_name: obtained
        for card_name, obtained in results
    }


def save_collection(collection):
    with get_connection() as connection:
        connection.execute("DELETE FROM collection")

        connection.executemany(
            """
            INSERT INTO collection (card_name, obtained)
            VALUES (?, ?)
            """,
            [
                (card_name, obtained)
                for card_name, obtained in collection.items()
            ]
        )


def save_progress(setting, value):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO progress (setting, value)
            VALUES (?, ?)
            """,
            (setting, str(value))
        )


def load_progress(setting, default=None):
    with get_connection() as connection:
        result = connection.execute(
            "SELECT value FROM progress WHERE setting = ?",
            (setting,)
        ).fetchone()

    return result[0] if result else default
