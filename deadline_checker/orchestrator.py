"""Main orchestrator for Course Deadline Checker."""

from datetime import datetime
from typing import Optional
from deadline_checker.models import CheckResult, CategorizedAssignments
from deadline_checker.config.config_manager import ConfigManager
from deadline_checker.storage.data_store import DataStore
from deadline_checker.auth.session_manager import SessionManager
from deadline_checker.processing.assignment_processor import AssignmentProcessor
from deadline_checker.notification.formatter import NotificationFormatter
from deadline_checker.notification.sender import NotificationSender
from deadline_checker.scheduling.scheduler import Scheduler


class DeadlineChecker:
    """Main orchestrator that coordinates all components."""
    
    def __init__(self, config_path: Optional[str] = None, db_path: Optional[str] = None):
        """
        Initialize DeadlineChecker.
        
        Args:
            config_path: Path to configuration file.
            db_path: Path to database file.
        """
        self.config_manager = ConfigManager(config_path)
        
        # Determine database path
        if db_path is None:
            db_path = str(ConfigManager.DEFAULT_DATABASE_FILE)
        
        self.data_store = DataStore(db_path)
        self.notification_sender = NotificationSender()
        self.scheduler = Scheduler()
        
        self.session_manager: Optional[SessionManager] = None
        self.consecutive_failures = 0
        self.max_consecutive_failures = 3
    
    def initialize(self) -> None:
        """
        Initialize the system for first-time setup.
        
        This method should be called during the init command.
        """
        if not self.config_manager.is_first_run():
            print("System is already initialized.")
            return
        
        print("Welcome to Course Deadline Checker!")
        print("Let's set up your system.\n")
        
        # Prompt for credentials
        portal_url = input("Enter your LMS portal URL: ").strip()
        email = input("Enter your email: ").strip()
        password = input("Enter your password: ").strip()
        
        # Prompt for notification settings
        print("\nNotification Settings:")
        print("1. Email")
        print("2. Telegram")
        print("3. WhatsApp")
        channel_choice = input("Choose notification channel (1-3): ").strip()
        
        channel_map = {"1": "email", "2": "telegram", "3": "whatsapp"}
        channel = channel_map.get(channel_choice, "email")
        
        recipient = input(f"Enter your {channel} address/ID: ").strip()
        notification_time = input("Enter notification time (HH:MM, 24-hour format): ").strip()
        
        # Initialize configuration
        self.config_manager.initialize_first_run(
            portal_url=portal_url,
            email=email,
            password=password,
            notification_channel=channel,
            recipient=recipient,
            notification_time=notification_time
        )
        
        print("\n✅ System initialized successfully!")
        print("Run 'deadline-checker start' to begin monitoring.")
    
    def run_check_cycle(self) -> CheckResult:
        """
        Execute a complete deadline check cycle.
        
        Returns:
            CheckResult with execution details.
        """
        timestamp = datetime.now()
        errors = []
        
        try:
            # Load configuration
            config = self.config_manager.load_config()
            
            # Initialize session manager if needed
            if self.session_manager is None:
                self.session_manager = SessionManager(
                    config.credentials,
                    max_retries=config.max_retries
                )
            
            # Authenticate and get session
            session = self.session_manager.get_session()
            
            # Scrape assignments (placeholder - would use actual scraper)
            assignments = self._scrape_assignments(session)
            
            # Save assignments to database
            self.data_store.save_assignments(assignments)
            
            # Auto-complete submitted assignments
            AssignmentProcessor.auto_complete_submitted(assignments, self.data_store)
            
            # Get completed assignments
            completed_ids = self.data_store.get_completed_assignments()
            
            # Apply user completions
            active_assignments = AssignmentProcessor.apply_user_completions(
                assignments, completed_ids
            )
            
            # Categorize by urgency
            categorized = AssignmentProcessor.categorize_by_urgency(active_assignments)
            
            # Detect new assignments
            previous_assignments = self.data_store.load_assignments(
                since=self.data_store.get_last_check_time()
            )
            new_assignments = AssignmentProcessor.detect_new_assignments(
                assignments, previous_assignments
            )
            categorized.newly_added = new_assignments
            
            # Update last check time
            self.data_store.update_last_check_time(timestamp)
            
            # Log successful check
            self.data_store.log_check_execution(
                "success",
                timestamp,
                f"Found {len(assignments)} assignments"
            )
            
            # Reset failure counter on success
            self.consecutive_failures = 0
            
            return CheckResult(
                success=True,
                assignments_found=len(assignments),
                new_assignments=len(new_assignments),
                errors=[],
                timestamp=timestamp
            )
            
        except Exception as e:
            errors.append(str(e))
            self.consecutive_failures += 1
            
            # Log failed check
            self.data_store.log_check_execution(
                "failure",
                timestamp,
                f"Error: {str(e)}"
            )
            
            # Send error notification
            self.handle_error(e)
            
            return CheckResult(
                success=False,
                assignments_found=0,
                new_assignments=0,
                errors=errors,
                timestamp=timestamp
            )
    
    def _scrape_assignments(self, session):
        """
        Scrape assignments from LMS (placeholder).
        
        In real implementation, this would use the scraping module.
        For now, returns empty list.
        """
        # Placeholder - would use actual scraper based on platform
        return []
    
    def send_daily_summary(self) -> bool:
        """
        Send daily summary notification.
        
        Returns:
            True if successful, False otherwise.
        """
        try:
            # Load configuration
            config = self.config_manager.load_config()
            
            # Load assignments
            assignments = self.data_store.load_assignments()
            
            # Get completed assignments
            completed_ids = self.data_store.get_completed_assignments()
            
            # Apply user completions
            active_assignments = AssignmentProcessor.apply_user_completions(
                assignments, completed_ids
            )
            
            # Categorize by urgency
            categorized = AssignmentProcessor.categorize_by_urgency(active_assignments)
            
            # Detect new assignments since last notification
            last_check = self.data_store.get_last_check_time()
            if last_check:
                recent_assignments = self.data_store.load_assignments(since=last_check)
                new_assignments = AssignmentProcessor.detect_new_assignments(
                    assignments, recent_assignments
                )
                categorized.newly_added = new_assignments
            
            # Format notification
            message = NotificationFormatter.format_daily_summary(categorized)
            
            # Send notification
            self.notification_sender.send_notification(
                message=message,
                channel=config.notification_settings.channel,
                recipient=config.notification_settings.recipient
            )
            
            return True
            
        except Exception as e:
            print(f"Failed to send daily summary: {e}")
            return False
    
    def handle_error(self, error: Exception) -> None:
        """
        Handle errors by sending notifications.
        
        Args:
            error: Exception that occurred.
        """
        try:
            config = self.config_manager.load_config()
            
            # Determine error type
            error_str = str(error).lower()
            if "authentication" in error_str or "login" in error_str:
                message = NotificationFormatter.format_authentication_failure(error)
            elif "scraping" in error_str or "extraction" in error_str:
                message = NotificationFormatter.format_scraping_failure(error)
            else:
                message = NotificationFormatter.format_error_notification(error)
            
            # Add escalation notice if multiple failures
            if self.consecutive_failures >= self.max_consecutive_failures:
                message += f"\n\n⚠️ ESCALATED: {self.consecutive_failures} consecutive failures!"
            
            # Send error notification
            self.notification_sender.send_notification(
                message=message,
                channel=config.notification_settings.channel,
                recipient=config.notification_settings.recipient
            )
            
        except Exception as e:
            print(f"Failed to send error notification: {e}")
    
    def start(self) -> None:
        """Start the deadline checker service."""
        try:
            config = self.config_manager.load_config()
            
            # Schedule periodic checks
            self.scheduler.schedule_periodic_checks(
                self.run_check_cycle,
                interval_hours=config.check_interval_hours
            )
            
            # Schedule daily notification
            self.scheduler.schedule_daily_notification(
                self.send_daily_summary,
                time=config.notification_settings.notification_time
            )
            
            # Start scheduler
            self.scheduler.start()
            
            # Run initial check
            print("Running initial check...")
            self.run_check_cycle()
            
            print("✅ Deadline Checker started successfully!")
            print(f"Checking every {config.check_interval_hours} hours")
            print(f"Daily summary at {config.notification_settings.notification_time}")
            
        except Exception as e:
            print(f"Failed to start: {e}")
            raise
    
    def stop(self) -> None:
        """Stop the deadline checker service."""
        try:
            self.scheduler.stop()
            self.data_store.close()
            print("✅ Deadline Checker stopped.")
        except Exception as e:
            print(f"Error stopping: {e}")
    
    def status(self) -> dict:
        """
        Get current system status.
        
        Returns:
            Dictionary with status information.
        """
        try:
            is_running = self.scheduler.is_running()
            last_check = self.data_store.get_last_check_time()
            recent_logs = self.data_store.get_check_logs(limit=5)
            
            return {
                'running': is_running,
                'last_check': last_check,
                'recent_logs': recent_logs,
                'consecutive_failures': self.consecutive_failures
            }
        except Exception as e:
            return {
                'running': False,
                'error': str(e)
            }
