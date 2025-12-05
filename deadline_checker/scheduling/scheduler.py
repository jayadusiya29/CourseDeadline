"""Scheduling system for periodic deadline checks and notifications."""

from datetime import datetime
from typing import Callable, Optional
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger


class SchedulerError(Exception):
    """Raised when scheduler operations fail."""
    pass


class Scheduler:
    """Manages periodic execution of deadline checks and notifications."""
    
    def __init__(self):
        """Initialize scheduler."""
        self.scheduler = BackgroundScheduler()
        self._check_job_id = "periodic_check"
        self._notification_job_id = "daily_notification"
    
    def schedule_periodic_checks(
        self,
        check_function: Callable,
        interval_hours: int = 6
    ) -> None:
        """
        Schedule periodic deadline checks.
        
        Args:
            check_function: Function to call for each check.
            interval_hours: Hours between checks.
            
        Raises:
            SchedulerError: If scheduling fails.
        """
        try:
            # Remove existing job if present
            if self.scheduler.get_job(self._check_job_id):
                self.scheduler.remove_job(self._check_job_id)
            
            # Add new job
            self.scheduler.add_job(
                check_function,
                trigger=IntervalTrigger(hours=interval_hours),
                id=self._check_job_id,
                name="Periodic Deadline Check",
                replace_existing=True,
                max_instances=1  # Prevent overlapping executions
            )
        except Exception as e:
            raise SchedulerError(f"Failed to schedule periodic checks: {e}")
    
    def schedule_daily_notification(
        self,
        notification_function: Callable,
        time: str
    ) -> None:
        """
        Schedule daily notification at specific time.
        
        Args:
            notification_function: Function to call for notification.
            time: Time in HH:MM format (24-hour).
            
        Raises:
            SchedulerError: If scheduling fails.
        """
        try:
            # Parse time
            hour, minute = map(int, time.split(':'))
            
            # Remove existing job if present
            if self.scheduler.get_job(self._notification_job_id):
                self.scheduler.remove_job(self._notification_job_id)
            
            # Add new job
            self.scheduler.add_job(
                notification_function,
                trigger=CronTrigger(hour=hour, minute=minute),
                id=self._notification_job_id,
                name="Daily Notification",
                replace_existing=True
            )
        except ValueError as e:
            raise SchedulerError(f"Invalid time format '{time}': {e}")
        except Exception as e:
            raise SchedulerError(f"Failed to schedule daily notification: {e}")
    
    def start(self) -> None:
        """
        Start the scheduler.
        
        Raises:
            SchedulerError: If start fails.
        """
        try:
            if not self.scheduler.running:
                self.scheduler.start()
        except Exception as e:
            raise SchedulerError(f"Failed to start scheduler: {e}")
    
    def stop(self) -> None:
        """
        Stop the scheduler.
        
        Raises:
            SchedulerError: If stop fails.
        """
        try:
            if self.scheduler.running:
                self.scheduler.shutdown(wait=False)
        except Exception as e:
            raise SchedulerError(f"Failed to stop scheduler: {e}")
    
    def run_check_now(self, check_function: Callable) -> None:
        """
        Run a check immediately (outside of schedule).
        
        Args:
            check_function: Function to call for check.
            
        Raises:
            SchedulerError: If execution fails.
        """
        try:
            check_function()
        except Exception as e:
            raise SchedulerError(f"Failed to run immediate check: {e}")
    
    def is_running(self) -> bool:
        """
        Check if scheduler is running.
        
        Returns:
            True if running, False otherwise.
        """
        return self.scheduler.running
    
    def get_jobs(self) -> list:
        """
        Get list of scheduled jobs.
        
        Returns:
            List of job information.
        """
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': getattr(job, 'next_run_time', None)
            })
        return jobs
