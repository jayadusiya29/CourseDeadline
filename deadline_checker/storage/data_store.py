"""Data storage and retrieval for assignments and system state."""

from datetime import datetime
from typing import List, Optional
from deadline_checker.models import Assignment, AssignmentStatus
from deadline_checker.storage.database import Database, DatabaseError


class DataStore:
    """Manages persistence of assignment data and user completion status."""
    
    def __init__(self, db_path: str):
        """
        Initialize DataStore.
        
        Args:
            db_path: Path to SQLite database file.
        """
        self.db = Database(db_path)
        self.db.initialize()
    
    def save_assignments(self, assignments: List[Assignment]) -> None:
        """
        Save or update assignments in database.
        
        Args:
            assignments: List of assignments to save.
            
        Raises:
            DatabaseError: If save operation fails.
        """
        now = datetime.now()
        
        for assignment in assignments:
            # Check if assignment exists
            cursor = self.db.execute(
                "SELECT id, first_seen FROM assignments WHERE id = ?",
                (assignment.id,)
            )
            existing = cursor.fetchone()
            
            if existing:
                # Update existing assignment
                self.db.execute(
                    """
                    UPDATE assignments
                    SET title = ?, course_name = ?, due_date = ?, status = ?, 
                        last_updated = ?, url = ?
                    WHERE id = ?
                    """,
                    (assignment.title, assignment.course_name, assignment.due_date,
                     assignment.status.value, now, assignment.url, assignment.id)
                )
            else:
                # Insert new assignment
                self.db.execute(
                    """
                    INSERT INTO assignments 
                    (id, title, course_name, due_date, status, first_seen, last_updated, url)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (assignment.id, assignment.title, assignment.course_name,
                     assignment.due_date, assignment.status.value, now, now, assignment.url)
                )
        
        self.db.commit()
    
    def load_assignments(self, since: Optional[datetime] = None) -> List[Assignment]:
        """
        Load assignments from database.
        
        Args:
            since: Optional datetime to filter assignments updated since this time.
            
        Returns:
            List of Assignment objects.
            
        Raises:
            DatabaseError: If load operation fails.
        """
        if since:
            cursor = self.db.execute(
                """
                SELECT id, title, course_name, due_date, status, url
                FROM assignments
                WHERE last_updated >= ?
                ORDER BY due_date
                """,
                (since,)
            )
        else:
            cursor = self.db.execute(
                """
                SELECT id, title, course_name, due_date, status, url
                FROM assignments
                ORDER BY due_date
                """
            )
        
        assignments = []
        for row in cursor.fetchall():
            assignment = Assignment(
                id=row['id'],
                title=row['title'],
                course_name=row['course_name'],
                due_date=datetime.fromisoformat(row['due_date']) if isinstance(row['due_date'], str) else row['due_date'],
                status=AssignmentStatus(row['status']),
                url=row['url']
            )
            assignments.append(assignment)
        
        return assignments
    
    def mark_completed(self, assignment_id: str) -> None:
        """
        Mark an assignment as completed by the user.
        
        Args:
            assignment_id: ID of assignment to mark as completed.
            
        Raises:
            DatabaseError: If operation fails.
        """
        now = datetime.now()
        
        self.db.execute(
            """
            INSERT OR REPLACE INTO user_completions (assignment_id, marked_completed_at)
            VALUES (?, ?)
            """,
            (assignment_id, now)
        )
        self.db.commit()
    
    def get_completed_assignments(self) -> List[str]:
        """
        Get list of assignment IDs marked as completed by user.
        
        Returns:
            List of assignment IDs.
            
        Raises:
            DatabaseError: If operation fails.
        """
        cursor = self.db.execute(
            "SELECT assignment_id FROM user_completions"
        )
        
        return [row['assignment_id'] for row in cursor.fetchall()]
    
    def get_last_check_time(self) -> Optional[datetime]:
        """
        Get timestamp of last successful check.
        
        Returns:
            Datetime of last check, or None if never checked.
            
        Raises:
            DatabaseError: If operation fails.
        """
        cursor = self.db.execute(
            "SELECT value FROM system_state WHERE key = 'last_check_time'"
        )
        row = cursor.fetchone()
        
        if row:
            return datetime.fromisoformat(row['value'])
        return None
    
    def update_last_check_time(self, timestamp: datetime) -> None:
        """
        Update timestamp of last successful check.
        
        Args:
            timestamp: Datetime of last check.
            
        Raises:
            DatabaseError: If operation fails.
        """
        self.db.execute(
            """
            INSERT OR REPLACE INTO system_state (key, value, updated_at)
            VALUES ('last_check_time', ?, ?)
            """,
            (timestamp.isoformat(), datetime.now())
        )
        self.db.commit()
    
    def delete_all_data(self) -> None:
        """
        Delete all assignment data and user completions.
        
        This is used when user requests data deletion.
        
        Raises:
            DatabaseError: If operation fails.
        """
        self.db.execute("DELETE FROM user_completions")
        self.db.execute("DELETE FROM assignments")
        self.db.execute("DELETE FROM system_state WHERE key != 'schema_version'")
        self.db.commit()
    
    def close(self) -> None:
        """Close database connection."""
        self.db.close()

    
    def log_check_execution(self, result_status: str, timestamp: datetime, details: str = "") -> None:
        """
        Log a check cycle execution.
        
        Args:
            result_status: Status of the check (success/failure).
            timestamp: When the check was executed.
            details: Additional details about the check.
            
        Raises:
            DatabaseError: If operation fails.
        """
        self.db.execute(
            """
            INSERT INTO system_state (key, value, updated_at)
            VALUES (?, ?, ?)
            """,
            (f"check_log_{timestamp.isoformat()}", f"{result_status}|{details}", timestamp)
        )
        self.db.commit()
    
    def get_check_logs(self, limit: int = 10) -> list:
        """
        Get recent check execution logs.
        
        Args:
            limit: Maximum number of logs to return.
            
        Returns:
            List of check log entries.
            
        Raises:
            DatabaseError: If operation fails.
        """
        cursor = self.db.execute(
            """
            SELECT key, value, updated_at
            FROM system_state
            WHERE key LIKE 'check_log_%'
            ORDER BY updated_at DESC
            LIMIT ?
            """,
            (limit,)
        )
        
        logs = []
        for row in cursor.fetchall():
            parts = row['value'].split('|', 1)
            status = parts[0] if parts else "unknown"
            details = parts[1] if len(parts) > 1 else ""
            
            logs.append({
                'timestamp': datetime.fromisoformat(row['updated_at']) if isinstance(row['updated_at'], str) else row['updated_at'],
                'status': status,
                'details': details
            })
        
        return logs
