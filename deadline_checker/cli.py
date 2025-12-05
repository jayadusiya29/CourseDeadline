"""Command-line interface for Course Deadline Checker."""

import argparse
import sys
import time
from deadline_checker.orchestrator import DeadlineChecker
from deadline_checker.models import NotificationChannel


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="deadline-checker",
        description="Automated LMS deadline monitoring and notification system"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Initialize the system with first-time setup")
    init_parser.add_argument("--force", action="store_true", help="Force re-initialization even if already configured")
    
    # start command
    subparsers.add_parser("start", help="Start the deadline checker service")
    
    # stop command
    subparsers.add_parser("stop", help="Stop the deadline checker service")
    
    # check command
    subparsers.add_parser("check", help="Run a manual deadline check now")
    
    # status command
    subparsers.add_parser("status", help="View system status")
    
    # config command
    config_parser = subparsers.add_parser("config", help="Update configuration settings")
    config_parser.add_argument("--notification-time", help="Set notification time (HH:MM)")
    config_parser.add_argument("--channel", choices=["email", "telegram", "whatsapp"], 
                              help="Set notification channel")
    config_parser.add_argument("--recipient", help="Set notification recipient")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute commands
    try:
        if args.command == "init":
            handle_init(args)
        elif args.command == "start":
            handle_start()
        elif args.command == "stop":
            handle_stop()
        elif args.command == "check":
            handle_check()
        elif args.command == "status":
            handle_status()
        elif args.command == "config":
            handle_config(args)
        else:
            print(f"Unknown command: {args.command}")
            return 1
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        return 130
    except Exception as e:
        print(f"Error: {e}")
        return 1


def handle_init(args):
    """Handle init command."""
    checker = DeadlineChecker()
    
    # Check if force flag is set
    force = getattr(args, 'force', False)
    
    if force and not checker.config_manager.is_first_run():
        print("⚠️  Force re-initialization requested.")
        print("This will delete existing configuration and credentials.")
        confirm = input("Are you sure? (yes/no): ").strip().lower()
        
        if confirm != "yes":
            print("Initialization cancelled.")
            return
        
        # Delete existing config files
        import os
        from pathlib import Path
        config_dir = Path.home() / ".config" / "deadline-checker"
        
        files_to_delete = [
            config_dir / "config.yaml",
            config_dir / "credentials.enc",
            config_dir / ".key"
        ]
        
        for file in files_to_delete:
            if file.exists():
                os.remove(file)
                print(f"Deleted: {file}")
    
    checker.initialize()


def handle_start():
    """Handle start command."""
    checker = DeadlineChecker()
    checker.start()
    
    try:
        print("\nPress Ctrl+C to stop...")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping...")
        checker.stop()


def handle_stop():
    """Handle stop command."""
    # In a real implementation, this would communicate with a running service
    print("Note: Use Ctrl+C to stop a running instance")
    print("Or implement a proper daemon/service management")


def handle_check():
    """Handle check command."""
    print("Running manual check...")
    checker = DeadlineChecker()
    result = checker.run_check_cycle()
    
    if result.success:
        print(f"✅ Check completed successfully")
        print(f"   Found {result.assignments_found} assignments")
        print(f"   {result.new_assignments} new assignments")
    else:
        print(f"❌ Check failed")
        for error in result.errors:
            print(f"   Error: {error}")


def handle_status():
    """Handle status command."""
    checker = DeadlineChecker()
    status = checker.status()
    
    print("System Status:")
    print(f"  Running: {'Yes' if status.get('running') else 'No'}")
    
    if 'error' in status:
        print(f"  Error: {status['error']}")
        return
    
    last_check = status.get('last_check')
    if last_check:
        print(f"  Last Check: {last_check.strftime('%Y-%m-%d %H:%M:%S')}")
    else:
        print(f"  Last Check: Never")
    
    print(f"  Consecutive Failures: {status.get('consecutive_failures', 0)}")
    
    recent_logs = status.get('recent_logs', [])
    if recent_logs:
        print("\n  Recent Checks:")
        for log in recent_logs[:5]:
            timestamp = log['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
            status_icon = "✅" if log['status'] == 'success' else "❌"
            print(f"    {status_icon} {timestamp} - {log['status']}")
            if log['details']:
                print(f"       {log['details']}")


def handle_config(args):
    """Handle config command."""
    from deadline_checker.config.config_manager import ConfigManager
    
    manager = ConfigManager()
    
    try:
        config = manager.load_config()
        
        updated = False
        
        if args.notification_time:
            config.notification_settings.notification_time = args.notification_time
            updated = True
            print(f"✅ Notification time updated to {args.notification_time}")
        
        if args.channel:
            config.notification_settings.channel = NotificationChannel(args.channel)
            updated = True
            print(f"✅ Notification channel updated to {args.channel}")
        
        if args.recipient:
            config.notification_settings.recipient = args.recipient
            updated = True
            print(f"✅ Notification recipient updated to {args.recipient}")
        
        if updated:
            manager.save_config(config)
            print("\n✅ Configuration saved successfully")
        else:
            print("No changes specified. Use --help to see available options.")
            
    except Exception as e:
        print(f"Failed to update configuration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())
