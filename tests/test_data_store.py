"""Tests for DataStore."""

import os
import tempfile
from datetime import datetime, timedelta
import pytest
from deadline_checker.storage.data_store import DataStore
from deadline_checker.models import Assignment, AssignmentStatus


class TestDataStore:
    """Test suite for DataStore."""
    
    def test_save_and_load_assignments(self):
        """Test saving and loading assignments."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Create test assignments
            assignments = [
                Assignment(
                    id="test-1",
                    title="Math Homework",
                    course_name="Math 101",
                    due_date=datetime(2024, 12, 10, 23, 59),
                    status=AssignmentStatus.PENDING,
                    url="https://example.com/assignment/1"
                ),
                Assignment(
                    id="test-2",
                    title="Essay",
                    course_name="English 201",
                    due_date=datetime(2024, 12, 15, 17, 0),
                    status=AssignmentStatus.SUBMITTED
                )
            ]
            
            # Save
            store.save_assignments(assignments)
            
            # Load
            loaded = store.load_assignments()
            
            # Verify
            assert len(loaded) == 2
            assert loaded[0].id == "test-1"
            assert loaded[0].title == "Math Homework"
            assert loaded[0].course_name == "Math 101"
            assert loaded[0].status == AssignmentStatus.PENDING
            assert loaded[1].id == "test-2"
            assert loaded[1].status == AssignmentStatus.SUBMITTED
            
            store.close()
    
    def test_save_updates_existing_assignment(self):
        """Test that saving an existing assignment updates it."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Save initial assignment
            assignment = Assignment(
                id="test-1",
                title="Original Title",
                course_name="Course A",
                due_date=datetime(2024, 12, 10, 23, 59),
                status=AssignmentStatus.PENDING
            )
            store.save_assignments([assignment])
            
            # Update and save again
            assignment.title = "Updated Title"
            assignment.status = AssignmentStatus.SUBMITTED
            store.save_assignments([assignment])
            
            # Load and verify
            loaded = store.load_assignments()
            assert len(loaded) == 1
            assert loaded[0].title == "Updated Title"
            assert loaded[0].status == AssignmentStatus.SUBMITTED
            
            store.close()
    
    def test_load_assignments_since_timestamp(self):
        """Test loading assignments updated since a specific time."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Save first batch
            old_assignment = Assignment(
                id="old-1",
                title="Old Assignment",
                course_name="Course A",
                due_date=datetime(2024, 12, 10, 23, 59),
                status=AssignmentStatus.PENDING
            )
            store.save_assignments([old_assignment])
            
            # Record timestamp
            checkpoint = datetime.now()
            
            # Wait a moment and save new batch
            import time
            time.sleep(0.1)
            
            new_assignment = Assignment(
                id="new-1",
                title="New Assignment",
                course_name="Course B",
                due_date=datetime(2024, 12, 11, 23, 59),
                status=AssignmentStatus.PENDING
            )
            store.save_assignments([new_assignment])
            
            # Load only new assignments
            recent = store.load_assignments(since=checkpoint)
            
            # Verify only new assignment is returned
            assert len(recent) == 1
            assert recent[0].id == "new-1"
            
            store.close()
    
    def test_mark_completed(self):
        """Test marking an assignment as completed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Save assignment
            assignment = Assignment(
                id="test-1",
                title="Test",
                course_name="Course",
                due_date=datetime(2024, 12, 10, 23, 59),
                status=AssignmentStatus.PENDING
            )
            store.save_assignments([assignment])
            
            # Mark as completed
            store.mark_completed("test-1")
            
            # Verify
            completed = store.get_completed_assignments()
            assert "test-1" in completed
            
            store.close()
    
    def test_get_completed_assignments(self):
        """Test getting list of completed assignments."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Save assignments
            assignments = [
                Assignment(
                    id=f"test-{i}",
                    title=f"Assignment {i}",
                    course_name="Course",
                    due_date=datetime(2024, 12, 10 + i, 23, 59),
                    status=AssignmentStatus.PENDING
                )
                for i in range(5)
            ]
            store.save_assignments(assignments)
            
            # Mark some as completed
            store.mark_completed("test-1")
            store.mark_completed("test-3")
            
            # Get completed list
            completed = store.get_completed_assignments()
            
            # Verify
            assert len(completed) == 2
            assert "test-1" in completed
            assert "test-3" in completed
            assert "test-0" not in completed
            
            store.close()
    
    def test_get_last_check_time_none_initially(self):
        """Test that last check time is None initially."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            last_check = store.get_last_check_time()
            assert last_check is None
            
            store.close()
    
    def test_update_and_get_last_check_time(self):
        """Test updating and retrieving last check time."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Update last check time
            test_time = datetime(2024, 12, 5, 10, 30, 0)
            store.update_last_check_time(test_time)
            
            # Retrieve and verify
            last_check = store.get_last_check_time()
            assert last_check is not None
            assert last_check.year == 2024
            assert last_check.month == 12
            assert last_check.day == 5
            assert last_check.hour == 10
            assert last_check.minute == 30
            
            store.close()
    
    def test_delete_all_data(self):
        """Test deleting all data."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Add some data
            assignments = [
                Assignment(
                    id=f"test-{i}",
                    title=f"Assignment {i}",
                    course_name="Course",
                    due_date=datetime(2024, 12, 10 + i, 23, 59),
                    status=AssignmentStatus.PENDING
                )
                for i in range(3)
            ]
            store.save_assignments(assignments)
            store.mark_completed("test-1")
            store.update_last_check_time(datetime.now())
            
            # Verify data exists
            assert len(store.load_assignments()) == 3
            assert len(store.get_completed_assignments()) == 1
            assert store.get_last_check_time() is not None
            
            # Delete all data
            store.delete_all_data()
            
            # Verify data is gone
            assert len(store.load_assignments()) == 0
            assert len(store.get_completed_assignments()) == 0
            assert store.get_last_check_time() is None
            
            store.close()
    
    def test_log_check_execution(self):
        """Test logging check execution."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Log a check
            timestamp = datetime(2024, 12, 5, 10, 30, 0)
            store.log_check_execution("success", timestamp, "Found 5 assignments")
            
            # Retrieve logs
            logs = store.get_check_logs()
            
            assert len(logs) == 1
            assert logs[0]['status'] == "success"
            assert logs[0]['details'] == "Found 5 assignments"
            
            store.close()
    
    def test_get_check_logs_multiple(self):
        """Test getting multiple check logs."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            # Log multiple checks
            for i in range(5):
                timestamp = datetime(2024, 12, 5, 10 + i, 0, 0)
                store.log_check_execution("success", timestamp, f"Check {i}")
            
            # Retrieve logs
            logs = store.get_check_logs(limit=3)
            
            # Should get 3 most recent
            assert len(logs) == 3
            assert logs[0]['details'] == "Check 4"  # Most recent first
            assert logs[1]['details'] == "Check 3"
            assert logs[2]['details'] == "Check 2"
            
            store.close()
    
    def test_log_check_execution_failure(self):
        """Test logging failed check execution."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            timestamp = datetime.now()
            store.log_check_execution("failure", timestamp, "Authentication error")
            
            logs = store.get_check_logs()
            
            assert len(logs) == 1
            assert logs[0]['status'] == "failure"
            assert "Authentication error" in logs[0]['details']
            
            store.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
