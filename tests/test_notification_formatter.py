"""Tests for NotificationFormatter."""

from datetime import datetime, timedelta
import pytest
from deadline_checker.notification.formatter import NotificationFormatter
from deadline_checker.models import Assignment, AssignmentStatus, CategorizedAssignments


class TestNotificationFormatter:
    """Test suite for NotificationFormatter."""
    
    def test_format_daily_summary_with_all_categories(self):
        """Test formatting summary with all categories populated."""
        now = datetime.now()
        
        due_today = [
            Assignment(
                id="1",
                title="Math Homework",
                course_name="Math 101",
                due_date=now.replace(hour=23, minute=59),
                status=AssignmentStatus.PENDING
            )
        ]
        
        due_week = [
            Assignment(
                id="2",
                title="Essay",
                course_name="English 201",
                due_date=now + timedelta(days=3),
                status=AssignmentStatus.PENDING
            )
        ]
        
        newly_added = [
            Assignment(
                id="3",
                title="Lab Report",
                course_name="Chemistry 301",
                due_date=now + timedelta(days=5),
                status=AssignmentStatus.PENDING
            )
        ]
        
        categorized = CategorizedAssignments(
            due_today=due_today,
            due_this_week=due_week,
            newly_added=newly_added
        )
        
        message = NotificationFormatter.format_daily_summary(categorized)
        
        assert "Course Deadline Summary" in message
        assert "DUE TODAY" in message
        assert "Math Homework" in message
        assert "DUE THIS WEEK" in message
        assert "Essay" in message
        assert "NEW ASSIGNMENTS" in message
        assert "Lab Report" in message
    
    def test_format_daily_summary_only_due_today(self):
        """Test formatting summary with only due today assignments."""
        now = datetime.now()
        
        due_today = [
            Assignment(
                id="1",
                title="Assignment",
                course_name="Course",
                due_date=now,
                status=AssignmentStatus.PENDING
            )
        ]
        
        categorized = CategorizedAssignments(
            due_today=due_today,
            due_this_week=[],
            newly_added=[]
        )
        
        message = NotificationFormatter.format_daily_summary(categorized)
        
        assert "DUE TODAY" in message
        assert "DUE THIS WEEK" not in message
        assert "NEW ASSIGNMENTS" not in message
    
    def test_format_no_deadlines_message(self):
        """Test formatting when no deadlines exist."""
        categorized = CategorizedAssignments(
            due_today=[],
            due_this_week=[],
            newly_added=[]
        )
        
        message = NotificationFormatter.format_daily_summary(categorized)
        
        assert "No upcoming deadlines" in message
        assert "all caught up" in message.lower()
    
    def test_format_due_date_today(self):
        """Test formatting due date for today."""
        now = datetime.now()
        today = now.replace(hour=14, minute=30)
        
        formatted = NotificationFormatter._format_due_date(today)
        
        assert "Today at" in formatted
        assert "02:30 PM" in formatted
    
    def test_format_due_date_tomorrow(self):
        """Test formatting due date for tomorrow."""
        tomorrow = datetime.now() + timedelta(days=1)
        tomorrow = tomorrow.replace(hour=10, minute=0)
        
        formatted = NotificationFormatter._format_due_date(tomorrow)
        
        assert "Tomorrow at" in formatted
        assert "10:00 AM" in formatted
    
    def test_format_due_date_this_week(self):
        """Test formatting due date within this week."""
        in_3_days = datetime.now() + timedelta(days=3)
        in_3_days = in_3_days.replace(hour=17, minute=0)
        
        formatted = NotificationFormatter._format_due_date(in_3_days)
        
        # Should include day name
        day_name = in_3_days.strftime('%A')
        assert day_name in formatted
        assert "05:00 PM" in formatted
    
    def test_format_due_date_beyond_week(self):
        """Test formatting due date beyond this week."""
        in_10_days = datetime.now() + timedelta(days=10)
        in_10_days = in_10_days.replace(hour=23, minute=59)
        
        formatted = NotificationFormatter._format_due_date(in_10_days)
        
        # Should include full date
        month = in_10_days.strftime('%B')
        assert month in formatted
        assert "11:59 PM" in formatted
    
    def test_format_error_notification_authentication(self):
        """Test formatting authentication error."""
        error = Exception("Authentication failed: invalid credentials")
        
        message = NotificationFormatter.format_error_notification(error, "Authentication")
        
        assert "Authentication Error" in message
        assert "invalid credentials" in message
        assert "Suggested Actions" in message
        assert "Verify your portal URL" in message
        assert "retry automatically" in message
    
    def test_format_error_notification_scraping(self):
        """Test formatting scraping error."""
        error = Exception("Scraping failed: unable to extract data")
        
        message = NotificationFormatter.format_error_notification(error, "Scraping")
        
        assert "Scraping Error" in message
        assert "unable to extract data" in message
        assert "portal layout may have changed" in message
    
    def test_format_error_notification_network(self):
        """Test formatting network error."""
        error = Exception("Network connection timeout")
        
        message = NotificationFormatter.format_error_notification(error)
        
        assert "Error" in message
        assert "Network connection timeout" in message
        assert "Check your internet connection" in message
    
    def test_format_authentication_failure(self):
        """Test formatting authentication failure."""
        error = Exception("Login failed")
        
        message = NotificationFormatter.format_authentication_failure(error)
        
        assert "Authentication Error" in message
        assert "Login failed" in message
    
    def test_format_scraping_failure(self):
        """Test formatting scraping failure."""
        error = Exception("Extraction error")
        
        message = NotificationFormatter.format_scraping_failure(error)
        
        assert "Scraping Error" in message
        assert "Extraction error" in message
    
    def test_format_assignment_includes_all_details(self):
        """Test that formatted assignment includes all details."""
        assignment = Assignment(
            id="1",
            title="Final Project",
            course_name="Computer Science 401",
            due_date=datetime.now() + timedelta(days=2),
            status=AssignmentStatus.PENDING
        )
        
        formatted = NotificationFormatter._format_assignment(assignment)
        
        assert "Final Project" in formatted
        assert "Computer Science 401" in formatted
        assert "at" in formatted  # Time should be included


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
