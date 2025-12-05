"""Tests for data models."""

from datetime import datetime
import pytest
from deadline_checker.models import (
    Assignment, AssignmentStatus, generate_assignment_id,
    CategorizedAssignments, Credentials, NotificationChannel, NotificationSettings
)


class TestModels:
    """Test suite for data models."""
    
    def test_generate_assignment_id_consistent(self):
        """Test that same inputs generate same ID."""
        title = "Math Homework"
        course = "Math 101"
        due_date = datetime(2024, 12, 10, 23, 59)
        
        id1 = generate_assignment_id(title, course, due_date)
        id2 = generate_assignment_id(title, course, due_date)
        
        assert id1 == id2
    
    def test_generate_assignment_id_different_for_different_inputs(self):
        """Test that different inputs generate different IDs."""
        due_date = datetime(2024, 12, 10, 23, 59)
        
        id1 = generate_assignment_id("Assignment 1", "Course A", due_date)
        id2 = generate_assignment_id("Assignment 2", "Course A", due_date)
        id3 = generate_assignment_id("Assignment 1", "Course B", due_date)
        
        assert id1 != id2
        assert id1 != id3
        assert id2 != id3
    
    def test_generate_assignment_id_length(self):
        """Test that generated ID has reasonable length."""
        id_val = generate_assignment_id(
            "Test Assignment",
            "Test Course",
            datetime(2024, 12, 10, 23, 59)
        )
        
        assert len(id_val) == 16
        assert isinstance(id_val, str)
    
    def test_assignment_creation(self):
        """Test creating Assignment object."""
        assignment = Assignment(
            id="test-123",
            title="Test Assignment",
            course_name="Test Course",
            due_date=datetime(2024, 12, 10, 23, 59),
            status=AssignmentStatus.PENDING,
            url="https://example.com/assignment"
        )
        
        assert assignment.id == "test-123"
        assert assignment.title == "Test Assignment"
        assert assignment.course_name == "Test Course"
        assert assignment.status == AssignmentStatus.PENDING
        assert assignment.url == "https://example.com/assignment"
    
    def test_assignment_status_enum(self):
        """Test AssignmentStatus enum values."""
        assert AssignmentStatus.PENDING.value == "pending"
        assert AssignmentStatus.SUBMITTED.value == "submitted"
    
    def test_notification_channel_enum(self):
        """Test NotificationChannel enum values."""
        assert NotificationChannel.EMAIL.value == "email"
        assert NotificationChannel.TELEGRAM.value == "telegram"
        assert NotificationChannel.WHATSAPP.value == "whatsapp"
    
    def test_categorized_assignments(self):
        """Test CategorizedAssignments structure."""
        due_today = [
            Assignment(
                id="1",
                title="Today Assignment",
                course_name="Course A",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        due_week = [
            Assignment(
                id="2",
                title="Week Assignment",
                course_name="Course B",
                due_date=datetime.now(),
                status=AssignmentStatus.PENDING
            )
        ]
        
        newly_added = []
        
        categorized = CategorizedAssignments(
            due_today=due_today,
            due_this_week=due_week,
            newly_added=newly_added
        )
        
        assert len(categorized.due_today) == 1
        assert len(categorized.due_this_week) == 1
        assert len(categorized.newly_added) == 0
    
    def test_credentials_model(self):
        """Test Credentials dataclass."""
        creds = Credentials(
            portal_url="https://moodle.example.com",
            email="student@example.com",
            password="secret123"
        )
        
        assert creds.portal_url == "https://moodle.example.com"
        assert creds.email == "student@example.com"
        assert creds.password == "secret123"
    
    def test_notification_settings_model(self):
        """Test NotificationSettings dataclass."""
        settings = NotificationSettings(
            channel=NotificationChannel.EMAIL,
            recipient="user@example.com",
            notification_time="08:00",
            enabled=True
        )
        
        assert settings.channel == NotificationChannel.EMAIL
        assert settings.recipient == "user@example.com"
        assert settings.notification_time == "08:00"
        assert settings.enabled is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
