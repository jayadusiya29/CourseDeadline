"""Database schema and initialization for Course Deadline Checker."""

import sqlite3
from pathlib import Path
from typing import Optional


class DatabaseError(Exception):
    """Raised when database operations fail."""
    pass


class Database:
    """Manages SQLite database schema and connections."""
    
    SCHEMA_VERSION = 1
    
    # SQL schema definitions
    SCHEMA_SQL = """
    CREATE TABLE IF NOT EXISTS assignments (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        course_name TEXT NOT NULL,
        due_date TIMESTAMP NOT NULL,
        status TEXT NOT NULL,
        first_seen TIMESTAMP NOT NULL,
        last_updated TIMESTAMP NOT NULL,
        url TEXT
    );
    
    CREATE TABLE IF NOT EXISTS user_completions (
        assignment_id TEXT PRIMARY KEY,
        marked_completed_at TIMESTAMP NOT NULL,
        FOREIGN KEY (assignment_id) REFERENCES assignments(id)
    );
    
    CREATE TABLE IF NOT EXISTS system_state (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        updated_at TIMESTAMP NOT NULL
    );
    
    CREATE INDEX IF NOT EXISTS idx_assignments_due_date ON assignments(due_date);
    CREATE INDEX IF NOT EXISTS idx_assignments_status ON assignments(status);
    CREATE INDEX IF NOT EXISTS idx_assignments_course ON assignments(course_name);
    """
    
    def __init__(self, db_path: str):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file.
        """
        self.db_path = Path(db_path)
        self._connection: Optional[sqlite3.Connection] = None
    
    def connect(self) -> sqlite3.Connection:
        """
        Get or create database connection.
        
        Returns:
            SQLite connection object.
        """
        if self._connection is None:
            # Ensure directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Connect to database with check_same_thread=False for scheduler compatibility
            self._connection = sqlite3.connect(
                str(self.db_path),
                detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
                check_same_thread=False  # Allow use across threads
            )
            
            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
            
            # Set row factory for dict-like access
            self._connection.row_factory = sqlite3.Row
        
        return self._connection
    
    def initialize(self) -> None:
        """
        Initialize database schema.
        
        Creates all tables and indexes if they don't exist.
        
        Raises:
            DatabaseError: If initialization fails.
        """
        try:
            conn = self.connect()
            cursor = conn.cursor()
            
            # Execute schema creation
            cursor.executescript(self.SCHEMA_SQL)
            
            # Store schema version
            cursor.execute(
                """
                INSERT OR REPLACE INTO system_state (key, value, updated_at)
                VALUES ('schema_version', ?, datetime('now'))
                """,
                (str(self.SCHEMA_VERSION),)
            )
            
            conn.commit()
            
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to initialize database: {e}")
    
    def close(self) -> None:
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def execute(self, sql: str, parameters: tuple = ()) -> sqlite3.Cursor:
        """
        Execute SQL statement.
        
        Args:
            sql: SQL statement to execute.
            parameters: Parameters for SQL statement.
            
        Returns:
            Cursor object with results.
            
        Raises:
            DatabaseError: If execution fails.
        """
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.execute(sql, parameters)
            return cursor
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to execute SQL: {e}")
    
    def executemany(self, sql: str, parameters_list: list) -> None:
        """
        Execute SQL statement with multiple parameter sets.
        
        Args:
            sql: SQL statement to execute.
            parameters_list: List of parameter tuples.
            
        Raises:
            DatabaseError: If execution fails.
        """
        try:
            conn = self.connect()
            cursor = conn.cursor()
            cursor.executemany(sql, parameters_list)
            conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to execute SQL: {e}")
    
    def commit(self) -> None:
        """
        Commit current transaction.
        
        Raises:
            DatabaseError: If commit fails.
        """
        try:
            if self._connection:
                self._connection.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to commit transaction: {e}")
    
    def rollback(self) -> None:
        """
        Rollback current transaction.
        
        Raises:
            DatabaseError: If rollback fails.
        """
        try:
            if self._connection:
                self._connection.rollback()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to rollback transaction: {e}")
    
    def get_schema_version(self) -> int:
        """
        Get current schema version.
        
        Returns:
            Schema version number, or 0 if not set.
        """
        try:
            cursor = self.execute(
                "SELECT value FROM system_state WHERE key = 'schema_version'"
            )
            row = cursor.fetchone()
            return int(row['value']) if row else 0
        except (DatabaseError, ValueError, KeyError):
            return 0
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        self.close()
