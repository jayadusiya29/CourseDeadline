"""Assignment processing and categorization logic."""

from datetime import datetime, timedelta
from typing import List, Set
from deadline_checker.models import Assignment, AssignmentStatus, CategorizedAssignments


class AssignmentProcessor:
    """Processes and categorizes assignments by urgency and status."""
    
    @staticmethod
    def categorize_by_urgency(assignments: List[Assignment]) -> CategorizedAssignments:
        """
        Categorize assignments by urgency (due today, due this week).
        
        Args:
            assignments: List of assignments to categorize.
            
        Returns:
            CategorizedAssignments with assignments sorted by urgency.
        """
        now = datetime.now()
        today_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
        week_end = now + timedelta(days=7)
        
        # Filter pending assignments only
        pending = AssignmentProcessor.filter_pending(assignments)
        
        due_today = []
        due_this_week = []
        
        for assignment in pending:
            # Check if due today (within 24 hours from now)
            if assignment.due_date <= today_end:
                due_today.append(assignment)
            # Check if due within next 7 days
            elif assignment.due_date <= week_end:
                due_this_week.append(assignment)
        
        # Sort by due date, then by course name
        due_today = AssignmentProcessor.sort_by_deadline(due_today)
        due_this_week = AssignmentProcessor.sort_by_deadline(due_this_week)
        
        return CategorizedAssignments(
            due_today=due_today,
            due_this_week=due_this_week,
            newly_added=[]  # Will be populated by detect_new_assignments
        )
    
    @staticmethod
    def detect_new_assignments(
        current: List[Assignment],
        previous: List[Assignment]
    ) -> List[Assignment]:
        """
        Detect assignments that are new (present in current but not in previous).
        
        Args:
            current: Current list of assignments.
            previous: Previous list of assignments.
            
        Returns:
            List of newly added assignments.
        """
        # Create set of previous assignment IDs for fast lookup
        previous_ids: Set[str] = {assignment.id for assignment in previous}
        
        # Find assignments in current that aren't in previous
        new_assignments = [
            assignment for assignment in current
            if assignment.id not in previous_ids
        ]
        
        return new_assignments
    
    @staticmethod
    def filter_pending(assignments: List[Assignment]) -> List[Assignment]:
        """
        Filter assignments to only include pending ones (exclude submitted).
        
        Args:
            assignments: List of assignments to filter.
            
        Returns:
            List of pending assignments only.
        """
        return [
            assignment for assignment in assignments
            if assignment.status == AssignmentStatus.PENDING
        ]
    
    @staticmethod
    def sort_by_deadline(assignments: List[Assignment]) -> List[Assignment]:
        """
        Sort assignments by due date, then alphabetically by course name.
        
        Args:
            assignments: List of assignments to sort.
            
        Returns:
            Sorted list of assignments.
        """
        return sorted(
            assignments,
            key=lambda a: (a.due_date, a.course_name.lower())
        )
    
    @staticmethod
    def exclude_completed(
        assignments: List[Assignment],
        completed_ids: List[str]
    ) -> List[Assignment]:
        """
        Exclude assignments that have been marked as completed by the user.
        
        Args:
            assignments: List of assignments.
            completed_ids: List of assignment IDs marked as completed.
            
        Returns:
            List of assignments excluding completed ones.
        """
        completed_set = set(completed_ids)
        return [
            assignment for assignment in assignments
            if assignment.id not in completed_set
        ]

    @staticmethod
    def auto_complete_submitted(
        assignments: List[Assignment],
        data_store
    ) -> None:
        """
        Automatically mark assignments as completed if LMS shows them as submitted.
        
        Args:
            assignments: List of assignments from LMS.
            data_store: DataStore instance for marking completions.
        """
        for assignment in assignments:
            if assignment.status == AssignmentStatus.SUBMITTED:
                data_store.mark_completed(assignment.id)
    
    @staticmethod
    def apply_user_completions(
        assignments: List[Assignment],
        completed_ids: List[str]
    ) -> List[Assignment]:
        """
        Apply user completion status, preserving user's local completion even if LMS shows pending.
        
        This ensures user completion priority over LMS status.
        
        Args:
            assignments: List of assignments.
            completed_ids: List of user-completed assignment IDs.
            
        Returns:
            List of assignments excluding user-completed ones.
        """
        return AssignmentProcessor.exclude_completed(assignments, completed_ids)
