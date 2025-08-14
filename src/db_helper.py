import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Mapping, Optional, Sequence, Union


class DatabaseConnection:
    """Simple SQLite database connection for executing queries."""

    def __init__(
        self,
        db_path: str = "data/S30 ETL Assignment.db",
    ) -> None:
        """Initialize database connection.

        Args:
            db_path: Path to the SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def manage_cursor(self) -> Iterator[sqlite3.Cursor]:
        """Get a database cursor with automatic connection management.

        Yields:
            sqlite3.Cursor: A SQLite cursor
        """
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    def execute_query(
        self,
        query: str,
        params: Optional[Union[Sequence[Any], Mapping[str, Any]]] = None,
    ) -> list:
        """Execute a query (optionally parameterized) and return results.

        Args:
            query: SQL query to execute. Use ``?`` placeholders for positional
                parameters or ``:name`` for named parameters.
            params: Optional sequence/iterable for positional params or mapping
                for named params.

        Returns:
            List of rows (empty for non-SELECT queries).
        """
        with self.manage_cursor() as cur:
            cur.execute(query, params if params is not None else ())
            return cur.fetchall() if cur.description is not None else []

    def __str__(self) -> str:
        return f"DatabaseConnection({self.db_path})"
