"""Tests for AssignmentProcessor."""

from datetime import datetime, timedelta
import pytest
from deadline_checker.processing.assignment_processor import AssignmentProcessor
from deadline_checker.models import Assignment, AssignmentStatus


class TestAssignmentProcessor:
    """Test suite for AssignmentProcessor."""
    
    def test_categorize_by_urgency_due_today(self):
        """Test categorizing assignments due today."""
        now = datetime.now()
        today = now.replace(hour=20, minute=0, second=0, microsecond=0)
        
        assignments = [
            Assignment(
                id="1",
                title="Due Today",
                course_name="Math",
                due_date=today,
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Due Tomorrow",
                course_name="English",
                due_date=now + timedelta(days=2),
                status=AssignmentStatus.PENDING
            )
        ]
        
        categorized = AssignmentProcessor.categorize_by_urgency(assignments)
        
        assert len(categorized.due_today) == 1
        assert categorized.due_today[0].id == "1"
    
    def test_categorize_by_urgency_due_this_week(self):
        """Test categorizing assignments due within 7 days."""
        now = datetime.now()
        
        assignments = [
            Assignment(
                id="1",
                title="Due in 3 days",
                course_name="Math",
                due_date=now + timedelta(days=3),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Due in 5 days",
                course_name="English",
                due_date=now + timedelta(days=5),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="3",
                title="Due in 10 days",
                course_name="Science",
                due_date=now + timedelta(days=10),
                status=AssignmentStatus.PENDING
            )
        ]
        
        categorized = AssignmentProcessor.categorize_by_urgency(assignments)
        
        assert len(categorized.due_this_week) == 2
        assert categorized.due_this_week[0].id == "1"
        assert categorized.due_this_week[1].id == "2"
    
    def test_categorize_excludes_submitted(self):
        """Test that submitted assignments are excluded from categorization."""
        now = datetime.now()
        # Use a time that's definitely today (2 hours from now)
        today_time = now + timedelta(hours=2)
        
        assignments = [
            Assignment(
                id="1",
                title="Pending Assignment",
                course_name="Math",
                due_date=today_time,
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Submitted Assignment",
                course_name="English",
                due_date=today_time,
                status=AssignmentStatus.SUBMITTED
            )
        ]
        
        categorized = AssignmentProcessor.categorize_by_urgency(assignments)
        
        assert len(categorized.due_today) == 1
        assert categorized.due_today[0].id == "1"
    
    def test_detect_new_assignments(self):
        """Test detecting newly added assignments."""
        previous = [
            Assignment(
                id="1",
                title="Old Assignment",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        current = [
            Assignment(
                id="1",
                title="Old Assignment",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="New Assignment",
                course_name="English",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        new_assignments = AssignmentProcessor.detect_new_assignments(current, previous)
        
        assert len(new_assignments) == 1
        assert new_assignments[0].id == "2"
    
    def test_detect_new_assignments_empty_previous(self):
        """Test detecting new assignments when previous list is empty."""
        current = [
            Assignment(
                id="1",
                title="Assignment 1",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Assignment 2",
                course_name="English",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        new_assignments = AssignmentProcessor.detect_new_assignments(current, [])
        
        assert len(new_assignments) == 2
    
    def test_filter_pending(self):
        """Test filtering to only pending assignments."""
        assignments = [
            Assignment(
                id="1",
                title="Pending 1",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Submitted",
                course_name="English",
                due_date=datetime.now(),
                status=AssignmentStatus.SUBMITTED
            ),
            Assignment(
                id="3",
                title="Pending 2",
                course_name="Science",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        pending = AssignmentProcessor.filter_pending(assignments)
        
        assert len(pending) == 2
        assert pending[0].id == "1"
        assert pending[1].id == "3"
    
    def test_sort_by_deadline(self):
        """Test sorting assignments by due date."""
        now = datetime.now()
        
        assignments = [
            Assignment(
                id="3",
                title="Latest",
                course_name="Math",
                due_date=now + timedelta(days=5),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="1",
                title="Earliest",
                course_name="English",
                due_date=now + timedelta(days=1),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Middle",
                course_name="Science",
                due_date=now + timedelta(days=3),
                status=AssignmentStatus.PENDING
            )
        ]
        
        sorted_assignments = AssignmentProcessor.sort_by_deadline(assignments)
        
        assert sorted_assignments[0].id == "1"
        assert sorted_assignments[1].id == "2"
        assert sorted_assignments[2].id == "3"
    
    def test_sort_by_deadline_same_date_alphabetical(self):
        """Test sorting by course name when due dates are the same."""
        due_date = datetime.now() + timedelta(days=1)
        
        assignments = [
            Assignment(
                id="1",
                title="Assignment",
                course_name="Zoology",
                due_date=due_date,
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Assignment",
                course_name="Biology",
                due_date=due_date,
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="3",
                title="Assignment",
                course_name="Math",
                due_date=due_date,
                status=AssignmentStatus.PENDING
            )
        ]
        
        sorted_assignments = AssignmentProcessor.sort_by_deadline(assignments)
        
        assert sorted_assignments[0].course_name == "Biology"
        assert sorted_assignments[1].course_name == "Math"
        assert sorted_assignments[2].course_name == "Zoology"
    
    def test_exclude_completed(self):
        """Test excluding completed assignments."""
        assignments = [
            Assignment(
                id="1",
                title="Assignment 1",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Assignment 2",
                course_name="English",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="3",
                title="Assignment 3",
                course_name="Science",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        completed_ids = ["1", "3"]
        
        remaining = AssignmentProcessor.exclude_completed(assignments, completed_ids)
        
        assert len(remaining) == 1
        assert remaining[0].id == "2"
    
    def test_auto_complete_submitted(self):
        """Test automatic completion of submitted assignments."""
        import tempfile
        import os
        from deadline_checker.storage.data_store import DataStore
        
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test.db")
            store = DataStore(db_path)
            
            assignments = [
                Assignment(
                    id="1",
                    title="Submitted Assignment",
                    course_name="Math",
                    due_date=datetime.now(),
                    status=AssignmentStatus.SUBMITTED
                ),
                Assignment(
                    id="2",
                    title="Pending Assignment",
                    course_name="English",
                    due_date=datetime.now(),
                    status=AssignmentStatus.PENDING
                )
            ]
            
            # Save assignments first
            store.save_assignments(assignments)
            
            # Auto-complete submitted ones
            AssignmentProcessor.auto_complete_submitted(assignments, store)
            
            # Verify only submitted one is marked completed
            completed = store.get_completed_assignments()
            assert "1" in completed
            assert "2" not in completed
            
            store.close()
    
    def test_apply_user_completions(self):
        """Test applying user completion status."""
        assignments = [
            Assignment(
                id="1",
                title="Assignment 1",
                course_name="Math",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="2",
                title="Assignment 2",
                course_name="English",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            ),
            Assignment(
                id="3",
                title="Assignment 3",
                course_name="Science",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        # User marked 1 and 3 as completed
        completed_ids = ["1", "3"]
        
        remaining = AssignmentProcessor.apply_user_completions(assignments, completed_ids)
        
        assert len(remaining) == 1
        assert remaining[0].id == "2"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
