from pathlib import Path

import pytest

from src.db_helper import DatabaseConnection


@pytest.fixture()
def tmp_db_path(tmp_path: Path) -> Path:
    return tmp_path / "nested" / "test.db"


def test_creates_parent_directories(tmp_db_path: Path) -> None:
    # Ensure directories do not exist yet
    assert not tmp_db_path.parent.exists()

    db = DatabaseConnection(str(tmp_db_path))

    # Trigger a connection (context) and simple DDL
    rows = db.execute_query("CREATE TABLE IF NOT EXISTS t(id INTEGER PRIMARY KEY)")
    assert rows == []

    assert tmp_db_path.parent.exists()
    assert tmp_db_path.exists()


def test_insert_and_select_with_positional_params(tmp_db_path: Path) -> None:
    db = DatabaseConnection(str(tmp_db_path))

    db.execute_query(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER
        )
        """
    )

    # Insert using positional params
    assert (
        db.execute_query(
            "INSERT INTO users(name, age) VALUES(?, ?)",
            ("Alice", 21),
        )
        == []
    )
    assert (
        db.execute_query(
            "INSERT INTO users(name, age) VALUES(?, ?)",
            ("Bob", 40),
        )
        == []
    )

    # Select using positional params
    rows = db.execute_query(
        "SELECT name, age FROM users WHERE age BETWEEN ? AND ? ORDER BY name",
        (18, 35),
    )
    assert rows == [("Alice", 21)]


def test_select_with_named_params(tmp_db_path: Path) -> None:
    db = DatabaseConnection(str(tmp_db_path))

    db.execute_query(
        "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT)"
    )
    db.execute_query("INSERT INTO users(name) VALUES(?)", ("Alice",))
    db.execute_query("INSERT INTO users(name) VALUES(?)", ("Bob",))

    rows = db.execute_query(
        "SELECT id, name FROM users WHERE name = :name",
        {"name": "Bob"},
    )
    assert len(rows) == 1
    assert rows[0][1] == "Bob"


def test_returns_empty_list_for_non_select(tmp_db_path: Path) -> None:
    db = DatabaseConnection(str(tmp_db_path))
    out = db.execute_query("CREATE TABLE IF NOT EXISTS t(id INTEGER PRIMARY KEY)")
    assert out == []
