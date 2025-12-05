# Implementation Plan

- [x] 1. Set up project structure and dependencies



  - Create Python package structure with modules for config, auth, scraping, processing, storage, notification, and scheduling
  - Set up pyproject.toml with dependencies: playwright, beautifulsoup4, apscheduler, cryptography, pyyaml, python-telegram-bot, twilio, hypothesis, pytest
  - Create CLI entry point using argparse or click
  - _Requirements: All_

- [ ] 2. Implement credential storage and encryption
  - [x] 2.1 Create CredentialStore class with encryption/decryption methods



    - Implement Fernet-based encryption for credentials
    - Add methods to generate and manage encryption keys
    - Implement secure file I/O with restrictive permissions (0600)
    - _Requirements: 1.3, 1.4, 11.1, 11.5_
  
  - [ ]* 2.2 Write property test for credential encryption round trip
    - **Property 1: Credential encryption round trip**
    - **Validates: Requirements 1.3**
  
  - [ ]* 2.3 Write property test for credential update persistence
    - **Property 2: Credential update persistence**
    - **Validates: Requirements 1.5**
  
  - [ ]* 2.4 Write property test for restrictive file permissions
    - **Property 26: Restrictive file permissions**
    - **Validates: Requirements 11.5**
  
  - [ ]* 2.5 Write unit test for AES-256 encryption usage
    - Verify the encryption algorithm is AES-256 or equivalent
    - _Requirements: 1.4, 11.1_

- [ ] 3. Implement configuration management
  - [x] 3.1 Create Config and related data models


    - Define dataclasses for Config, Credentials, NotificationSettings, NotificationChannel
    - Implement validation logic for configuration values
    - _Requirements: 1.1, 1.2, 1.5, 7.1, 7.2, 7.3, 10.1_
  
  - [x] 3.2 Create ConfigManager class


    - Implement YAML-based configuration loading and saving
    - Integrate with CredentialStore for secure credential handling
    - Add first-time setup flow that prompts for portal URL and credentials
    - _Requirements: 1.1, 1.2, 1.5_
  
  - [ ]* 3.3 Write unit tests for first-time setup flow
    - Test that system prompts for portal URL on first run
    - Test that system prompts for credentials on first run
    - _Requirements: 1.1, 1.2_

- [ ] 4. Implement data storage layer
  - [x] 4.1 Create SQLite database schema


    - Define tables for assignments, user_completions, and system_state
    - Implement database initialization and migration logic
    - _Requirements: 3.5, 9.2_
  
  - [x] 4.2 Create DataStore class



    - Implement methods to save and load assignments
    - Add methods to track user completion status
    - Implement last check time tracking
    - _Requirements: 3.5, 4.3, 9.2, 9.5_
  
  - [ ]* 4.3 Write property test for assignment data round trip
    - **Property 5: Assignment data round trip**
    - **Validates: Requirements 3.5**
  
  - [ ]* 4.4 Write property test for completion status persistence
    - **Property 15: Completion status persistence**
    - **Validates: Requirements 9.2**
  
  - [ ]* 4.5 Write property test for complete data deletion
    - **Property 25: Complete data deletion**
    - **Validates: Requirements 11.4**

- [ ] 5. Implement assignment processing logic
  - [x] 5.1 Create Assignment and related data models


    - Define dataclasses for Assignment, AssignmentStatus, CategorizedAssignments
    - Implement assignment ID generation (hash of title + course + due_date)
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  
  - [x] 5.2 Create AssignmentProcessor class



    - Implement categorize_by_urgency to identify today and weekly deadlines
    - Implement detect_new_assignments to find newly added assignments
    - Implement filter_pending to exclude submitted assignments
    - Implement sort_by_deadline with alphabetical sorting for same dates
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ]* 5.3 Write property test for today's deadline identification
    - **Property 6: Today's deadline identification**
    - **Validates: Requirements 4.1, 4.4**
  
  - [ ]* 5.4 Write property test for weekly deadline identification
    - **Property 7: Weekly deadline identification**
    - **Validates: Requirements 4.2, 4.4**
  
  - [ ]* 5.5 Write property test for new assignment detection
    - **Property 8: New assignment detection**
    - **Validates: Requirements 4.3**
  
  - [ ]* 5.6 Write property test for same-date sorting consistency
    - **Property 9: Same-date sorting consistency**
    - **Validates: Requirements 4.5**

- [ ] 6. Implement LMS authentication
  - [x] 6.1 Create base LMSAuthenticator class and platform-specific implementations


    - Implement base authenticator interface
    - Create MoodleAuthenticator for Moodle login flows
    - Create GoogleClassroomAuthenticator for OAuth2 flows
    - Create GenericAuthenticator for form-based authentication
    - Add platform detection logic based on portal URL
    - _Requirements: 2.1, 2.2_
  
  - [x] 6.2 Implement session management and re-authentication



    - Add session validity checking
    - Implement automatic re-authentication on session expiration
    - Add retry logic with exponential backoff
    - _Requirements: 2.2, 2.5_
  
  - [ ]* 6.3 Write property test for session validity
    - **Property 3: Session validity after authentication**
    - **Validates: Requirements 2.2**
  
  - [ ]* 6.4 Write property test for automatic re-authentication
    - **Property 4: Automatic re-authentication on expiration**
    - **Validates: Requirements 2.5**
  
  - [ ]* 6.5 Write unit test for authentication failure notification
    - Test that auth failure triggers immediate notification
    - _Requirements: 2.3, 8.1_

- [ ] 7. Implement web scraping for assignment extraction
  - [ ] 7.1 Set up Playwright for browser automation
    - Configure Playwright with headless browser
    - Implement page navigation and waiting logic
    - Add screenshot capture for debugging failed scrapes
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  
  - [ ] 7.2 Create AssignmentScraper class with platform-specific implementations
    - Implement base scraper interface
    - Create MoodleScraper with selectors for Moodle elements
    - Create GoogleClassroomScraper using API when available
    - Create GenericScraper with heuristic-based extraction
    - Add extraction validation logic
    - _Requirements: 3.1, 3.2, 3.3, 3.4_
  
  - [ ]* 7.3 Write unit test for scraping failure notification
    - Test that scraping errors trigger immediate notification
    - _Requirements: 8.2_

- [ ] 8. Implement notification system
  - [x] 8.1 Create NotificationFormatter class


    - Implement format_daily_summary to create structured message
    - Implement format_error_notification with error details
    - Implement format_no_deadlines_message
    - Format dates in user-friendly format
    - _Requirements: 6.1, 6.2, 6.3, 6.5, 8.4_
  

  - [x] 8.2 Create NotificationSender class with channel implementations


    - Implement email sending using smtplib with TLS
    - Implement Telegram sending using python-telegram-bot
    - Implement WhatsApp sending using Twilio API
    - Add retry logic for failed deliveries
    - _Requirements: 6.4, 7.4, 7.5, 8.3_
  
  - [ ]* 8.3 Write property test for notification content completeness
    - **Property 12: Notification content completeness**
    - **Validates: Requirements 6.1, 6.2, 6.3**
  
  - [ ]* 8.4 Write property test for notification channel routing
    - **Property 13: Notification channel routing**
    - **Validates: Requirements 6.4, 7.4, 7.5**
  
  - [ ]* 8.5 Write property test for error notification details
    - **Property 14: Error notification detail inclusion**
    - **Validates: Requirements 8.4**
  
  - [ ]* 8.6 Write unit tests for notification edge cases
    - Test empty deadline list produces "no deadlines" message
    - Test notification delivery failure triggers retry
    - Test three consecutive failures escalate priority
    - _Requirements: 6.5, 8.3, 8.5_
  
  - [ ]* 8.7 Write property test for HTTPS usage
    - **Property 23: HTTPS for external communication**
    - **Validates: Requirements 11.2**

- [ ] 9. Implement user completion tracking
  - [x] 9.1 Add completion management methods to DataStore


    - Implement mark_completed to update local storage
    - Implement get_completed_assignments to retrieve completion list
    - _Requirements: 9.2, 9.3_
  
  - [x] 9.2 Integrate completion status with assignment processing



    - Update AssignmentProcessor to exclude completed assignments
    - Add automatic completion for submitted assignments
    - Implement user completion priority over LMS status
    - _Requirements: 9.3, 9.4, 9.5_
  
  - [ ]* 9.3 Write property test for completed assignment exclusion
    - **Property 16: Completed assignment exclusion**
    - **Validates: Requirements 9.3**
  
  - [ ]* 9.4 Write property test for automatic completion
    - **Property 17: Automatic completion on submission**
    - **Validates: Requirements 9.4**
  
  - [ ]* 9.5 Write property test for user completion priority
    - **Property 18: User completion priority**
    - **Validates: Requirements 9.5**

- [ ] 10. Implement scheduling system
  - [x] 10.1 Create Scheduler class using APScheduler


    - Set up APScheduler with persistent job store
    - Implement schedule_periodic_checks for 6-hour intervals
    - Implement schedule_daily_notification at user-specified time
    - Add job management methods (start, stop, run_check_now)
    - _Requirements: 5.1, 5.5, 10.2, 10.3, 10.4_
  
  - [x] 10.2 Implement check execution logging


    - Log each check cycle with timestamp and status
    - Store execution results in database
    - _Requirements: 5.2_
  
  - [x] 10.3 Implement retry logic for failed checks

    - Add 30-minute retry delay for failed checks
    - Implement error escalation after 3 consecutive failures
    - _Requirements: 5.3, 8.5_
  
  - [ ]* 10.4 Write property test for check execution logging
    - **Property 10: Check execution logging**
    - **Validates: Requirements 5.2**
  
  - [ ]* 10.5 Write property test for pre-notification data freshness
    - **Property 11: Pre-notification data freshness**
    - **Validates: Requirements 5.5**
  
  - [ ]* 10.6 Write property test for notification time update
    - **Property 19: Notification time update application**
    - **Validates: Requirements 10.2**
  
  - [ ]* 10.7 Write property test for notification timing accuracy
    - **Property 20: Notification timing accuracy**
    - **Validates: Requirements 10.3**
  
  - [ ]* 10.8 Write property test for multiple notification times
    - **Property 21: Multiple notification time support**
    - **Validates: Requirements 10.4**
  
  - [ ]* 10.9 Write property test for disabled notification behavior
    - **Property 22: Disabled notification behavior**
    - **Validates: Requirements 10.5**
  
  - [ ]* 10.10 Write unit test for retry logic
    - Test that failed checks retry after 30 minutes
    - _Requirements: 5.3_

- [ ] 11. Implement main orchestrator
  - [x] 11.1 Create DeadlineChecker class


    - Implement initialize method for first-time setup
    - Implement run_check_cycle to coordinate all components
    - Implement send_daily_summary for notification delivery
    - Implement handle_error for error notification and logging
    - _Requirements: All_
  
  - [x] 11.2 Integrate all components into check workflow

    - Load configuration and credentials
    - Authenticate to LMS
    - Scrape assignment data
    - Process and categorize assignments
    - Detect changes from previous check
    - Save state to database
    - Send notifications when scheduled
    - Handle errors with immediate notifications
    - _Requirements: All_

- [ ] 12. Implement CLI interface
  - [x] 12.1 Create CLI commands


    - Implement `init` command for first-time setup
    - Implement `start` command to run as background service
    - Implement `stop` command to stop service
    - Implement `check` command for manual check execution
    - Implement `status` command to view system status
    - Implement `config` command to update settings
    - _Requirements: 1.1, 1.2, 1.5, 10.1_
  
  - [x] 12.2 Add interactive prompts for configuration

    - Prompt for portal URL with validation
    - Prompt for credentials with secure password input
    - Prompt for notification channel selection
    - Prompt for notification recipient
    - Prompt for notification time
    - _Requirements: 1.1, 1.2, 7.1, 7.2, 7.3, 10.1_

- [ ] 13. Implement security features
  - [x] 13.1 Add credential log exclusion


    - Implement log sanitization to remove sensitive data
    - Add checks to prevent credential logging
    - _Requirements: 11.3_
  
  - [ ]* 13.2 Write property test for credential log exclusion
    - **Property 24: Credential log exclusion**
    - **Validates: Requirements 11.3**

- [x] 14. Checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 15. Create documentation and examples
  - [ ] 15.1 Write README with installation and usage instructions
    - Document installation process
    - Provide setup examples for different LMS platforms
    - Include troubleshooting guide
    - _Requirements: All_
  
  - [ ] 15.2 Create example configuration files
    - Provide sample config.yaml
    - Provide sample selectors.yaml for custom portals
    - _Requirements: All_

- [ ] 16. Final checkpoint - Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.
