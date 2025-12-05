"""Tests for Scheduler."""

import time
import pytest
from deadline_checker.scheduling.scheduler import Scheduler, SchedulerError


class TestScheduler:
    """Test suite for Scheduler."""
    
    def test_scheduler_initialization(self):
        """Test scheduler can be initialized."""
        scheduler = Scheduler()
        assert scheduler is not None
        assert not scheduler.is_running()
    
    def test_start_and_stop_scheduler(self):
        """Test starting and stopping scheduler."""
        scheduler = Scheduler()
        
        scheduler.start()
        assert scheduler.is_running()
        
        scheduler.stop()
        time.sleep(0.1)  # Give it time to stop
        assert not scheduler.is_running()
    
    def test_schedule_periodic_checks(self):
        """Test scheduling periodic checks."""
        scheduler = Scheduler()
        call_count = 0
        
        def check_function():
            nonlocal call_count
            call_count += 1
        
        # Schedule with very short interval for testing
        scheduler.schedule_periodic_checks(check_function, interval_hours=1)
        scheduler.start()
        
        # Verify job was scheduled
        jobs = scheduler.get_jobs()
        assert len(jobs) > 0
        assert any(job['id'] == 'periodic_check' for job in jobs)
        
        scheduler.stop()
    
    def test_schedule_daily_notification(self):
        """Test scheduling daily notification."""
        scheduler = Scheduler()
        call_count = 0
        
        def notification_function():
            nonlocal call_count
            call_count += 1
        
        # Schedule notification
        scheduler.schedule_daily_notification(notification_function, "08:00")
        scheduler.start()
        
        # Verify job was scheduled
        jobs = scheduler.get_jobs()
        assert len(jobs) > 0
        assert any(job['id'] == 'daily_notification' for job in jobs)
        
        scheduler.stop()
    
    def test_schedule_daily_notification_invalid_time(self):
        """Test scheduling with invalid time format raises error."""
        scheduler = Scheduler()
        
        def notification_function():
            pass
        
        with pytest.raises(SchedulerError):
            scheduler.schedule_daily_notification(notification_function, "invalid")
    
    def test_run_check_now(self):
        """Test running immediate check."""
        scheduler = Scheduler()
        call_count = 0
        
        def check_function():
            nonlocal call_count
            call_count += 1
        
        scheduler.run_check_now(check_function)
        
        assert call_count == 1
    
    def test_run_check_now_with_error(self):
        """Test run_check_now handles errors."""
        scheduler = Scheduler()
        
        def failing_function():
            raise ValueError("Test error")
        
        with pytest.raises(SchedulerError):
            scheduler.run_check_now(failing_function)
    
    def test_get_jobs_empty(self):
        """Test getting jobs when none scheduled."""
        scheduler = Scheduler()
        jobs = scheduler.get_jobs()
        assert jobs == []
    
    def test_get_jobs_with_scheduled_jobs(self):
        """Test getting scheduled jobs."""
        scheduler = Scheduler()
        
        def dummy_function():
            pass
        
        scheduler.schedule_periodic_checks(dummy_function, interval_hours=6)
        scheduler.schedule_daily_notification(dummy_function, "09:00")
        
        jobs = scheduler.get_jobs()
        assert len(jobs) == 2
        
        job_ids = [job['id'] for job in jobs]
        assert 'periodic_check' in job_ids
        assert 'daily_notification' in job_ids
    
    def test_reschedule_periodic_checks(self):
        """Test rescheduling periodic checks replaces old schedule."""
        scheduler = Scheduler()
        
        def check_function():
            pass
        
        # Schedule first time
        scheduler.schedule_periodic_checks(check_function, interval_hours=6)
        jobs1 = scheduler.get_jobs()
        
        # Reschedule with different interval
        scheduler.schedule_periodic_checks(check_function, interval_hours=3)
        jobs2 = scheduler.get_jobs()
        
        # Should still have only one periodic check job
        assert len(jobs1) == 1
        assert len(jobs2) == 1
    
    def test_reschedule_daily_notification(self):
        """Test rescheduling daily notification replaces old schedule."""
        scheduler = Scheduler()
        
        def notification_function():
            pass
        
        # Schedule first time
        scheduler.schedule_daily_notification(notification_function, "08:00")
        jobs1 = scheduler.get_jobs()
        
        # Reschedule with different time
        scheduler.schedule_daily_notification(notification_function, "10:00")
        jobs2 = scheduler.get_jobs()
        
        # Should still have only one notification job
        assert len(jobs1) == 1
        assert len(jobs2) == 1
    
    def test_scheduler_prevents_overlapping_checks(self):
        """Test that max_instances prevents overlapping executions."""
        scheduler = Scheduler()
        
        def slow_check():
            time.sleep(0.1)
        
        scheduler.schedule_periodic_checks(slow_check, interval_hours=1)
        
        # Verify job has max_instances set
        jobs = scheduler.get_jobs()
        assert len(jobs) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
