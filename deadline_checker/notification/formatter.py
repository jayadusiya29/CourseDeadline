"""Notification message formatting."""

from datetime import datetime
from typing import List
from deadline_checker.models import Assignment, CategorizedAssignments


class NotificationFormatter:
    """Formats assignment data into human-readable notification messages."""
    
    @staticmethod
    def format_daily_summary(categorized: CategorizedAssignments) -> str:
        """
        Format daily summary notification.
        
        Args:
            categorized: Categorized assignments.
            
        Returns:
            Formatted notification message.
        """
        lines = ["📚 Course Deadline Summary", ""]
        
        # Due today section
        if categorized.due_today:
            lines.append("🔴 DUE TODAY:")
            for assignment in categorized.due_today:
                lines.append(NotificationFormatter._format_assignment(assignment))
            lines.append("")
        
        # Due this week section
        if categorized.due_this_week:
            lines.append("📅 DUE THIS WEEK:")
            for assignment in categorized.due_this_week:
                lines.append(NotificationFormatter._format_assignment(assignment))
            lines.append("")
        
        # Newly added section
        if categorized.newly_added:
            lines.append("✨ NEW ASSIGNMENTS:")
            for assignment in categorized.newly_added:
                lines.append(NotificationFormatter._format_assignment(assignment))
            lines.append("")
        
        # If no deadlines at all
        if not categorized.due_today and not categorized.due_this_week and not categorized.newly_added:
            return NotificationFormatter.format_no_deadlines_message()
        
        return "\n".join(lines).strip()
    
    @staticmethod
    def _format_assignment(assignment: Assignment) -> str:
        """
        Format a single assignment.
        
        Args:
            assignment: Assignment to format.
            
        Returns:
            Formatted assignment string.
        """
        due_str = NotificationFormatter._format_due_date(assignment.due_date)
        return f"  • {assignment.title} ({assignment.course_name}) - {due_str}"
    
    @staticmethod
    def _format_due_date(due_date: datetime) -> str:
        """
        Format due date in user-friendly format.
        
        Args:
            due_date: Due date to format.
            
        Returns:
            Formatted date string.
        """
        now = datetime.now()
        today = now.date()
        due_day = due_date.date()
        
        # Check if today
        if due_day == today:
            return f"Today at {due_date.strftime('%I:%M %p')}"
        
        # Check if tomorrow
        from datetime import timedelta
        tomorrow = today + timedelta(days=1)
        if due_day == tomorrow:
            return f"Tomorrow at {due_date.strftime('%I:%M %p')}"
        
        # Check if this week (within 7 days)
        days_until = (due_day - today).days
        if 0 < days_until <= 7:
            day_name = due_date.strftime('%A')
            return f"{day_name} at {due_date.strftime('%I:%M %p')}"
        
        # Otherwise, full date
        return due_date.strftime('%B %d at %I:%M %p')
    
    @staticmethod
    def format_error_notification(error: Exception, error_type: str = "Error") -> str:
        """
        Format error notification with details and suggestions.
        
        Args:
            error: Exception that occurred.
            error_type: Type of error (e.g., "Authentication", "Scraping").
            
        Returns:
            Formatted error notification.
        """
        lines = [
            f"⚠️ {error_type} Error",
            "",
            f"An error occurred: {str(error)}",
            "",
            "Suggested Actions:",
        ]
        
        # Add context-specific suggestions
        error_str = str(error).lower()
        
        if "authentication" in error_str or "login" in error_str or "credential" in error_str:
            lines.extend([
                "  • Verify your portal URL is correct",
                "  • Check that your email and password are correct",
                "  • Ensure your account is not locked",
                "  • Try logging in manually to verify credentials"
            ])
        elif "scraping" in error_str or "extraction" in error_str:
            lines.extend([
                "  • The portal layout may have changed",
                "  • Check if the portal is accessible",
                "  • Verify you have access to the courses"
            ])
        elif "network" in error_str or "connection" in error_str:
            lines.extend([
                "  • Check your internet connection",
                "  • Verify the portal is online",
                "  • Try again in a few minutes"
            ])
        else:
            lines.extend([
                "  • Check the system logs for more details",
                "  • Try running a manual check",
                "  • Contact support if the issue persists"
            ])
        
        lines.append("")
        lines.append("The system will retry automatically.")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_no_deadlines_message() -> str:
        """
        Format message when no deadlines exist.
        
        Returns:
            Formatted no deadlines message.
        """
        return "✅ No upcoming deadlines! You're all caught up. 🎉"
    
    @staticmethod
    def format_authentication_failure(error: Exception) -> str:
        """
        Format authentication failure notification.
        
        Args:
            error: Authentication error.
            
        Returns:
            Formatted notification.
        """
        return NotificationFormatter.format_error_notification(error, "Authentication")
    
    @staticmethod
    def format_scraping_failure(error: Exception) -> str:
        """
        Format scraping failure notification.
        
        Args:
            error: Scraping error.
            
        Returns:
            Formatted notification.
        """
        return NotificationFormatter.format_error_notification(error, "Scraping")
