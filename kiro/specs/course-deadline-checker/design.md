# Design Document

## Overview

The Course Deadline Checker is a Python-based automation system that periodically monitors Learning Management System (LMS) portals for assignment deadlines and delivers structured notifications to users. The system employs web scraping techniques to extract assignment data, maintains local state for change detection, and integrates with multiple notification channels to deliver timely reminders.

The architecture follows a modular design with clear separation between authentication, data extraction, storage, scheduling, and notification components. This separation enables support for multiple LMS platforms through pluggable scrapers and allows users to switch notification channels without affecting core functionality.

## Architecture

The system consists of five primary layers:

1. **Configuration Layer**: Manages user credentials, portal URLs, notification preferences, and system settings
2. **Authentication Layer**: Handles LMS login, session management, and credential security
3. **Extraction Layer**: Scrapes assignment data from LMS portals using platform-specific adapters
4. **Processing Layer**: Analyzes deadlines, detects changes, categorizes urgency, and manages local state
5. **Notification Layer**: Formats and delivers summaries through configured channels

The system operates on a scheduled execution model, running checks every 6 hours and sending daily summaries at user-specified times. All components communicate through well-defined interfaces, enabling independent testing and future extensibility.

### Technology Stack

- **Language**: Python 3.9+
- **Web Scraping**: Playwright (for JavaScript-heavy LMS portals) with fallback to BeautifulSoup for static content
- **Scheduling**: APScheduler for cron-like job scheduling
- **Storage**: SQLite for assignment history and state management
- **Encryption**: cryptography library (Fernet symmetric encryption)
- **Notifications**: 
  - Email: smtplib with TLS
  - Telegram: python-telegram-bot
  - WhatsApp: Twilio API
- **Configuration**: YAML files with encrypted credential storage

## Components and Interfaces

### 1. Configuration Manager

**Responsibility**: Load, validate, and manage system configuration including credentials and preferences.

**Interface**:
```python
class ConfigManager:
    def load_config() -> Config
    def save_config(config: Config) -> None
    def get_credentials() -> Credentials
    def update_credentials(credentials: Credentials) -> None
    def get_notification_settings() -> NotificationSettings
    def update_notification_settings(settings: NotificationSettings) -> None
```

**Key Behaviors**:
- Encrypts credentials before writing to disk
- Decrypts credentials only in memory
- Validates configuration schema on load
- Creates default configuration on first run

### 2. Credential Store

**Responsibility**: Securely encrypt, decrypt, and manage sensitive authentication data.

**Interface**:
```python
class CredentialStore:
    def encrypt_credentials(credentials: Credentials) -> bytes
    def decrypt_credentials(encrypted_data: bytes) -> Credentials
    def store_credentials(credentials: Credentials, file_path: str) -> None
    def load_credentials(file_path: str) -> Credentials
    def generate_encryption_key() -> bytes
```

**Key Behaviors**:
- Uses Fernet (AES-128 in CBC mode) for symmetric encryption
- Stores encryption key in system keyring or environment variable
- Never logs or persists decrypted credentials
- Sets restrictive file permissions (0600) on credential files

### 3. LMS Authenticator

**Responsibility**: Handle login flows for different LMS platforms.

**Interface**:
```python
class LMSAuthenticator:
    def authenticate(portal_url: str, credentials: Credentials) -> Session
    def is_authenticated(session: Session) -> bool
    def refresh_session(session: Session) -> Session
    def logout(session: Session) -> None
```

**Platform-Specific Implementations**:
- `MoodleAuthenticator`: Handles Moodle login forms and tokens
- `GoogleClassroomAuthenticator`: Uses OAuth2 flow for Google Classroom
- `GenericAuthenticator`: Attempts form-based authentication for custom portals

**Key Behaviors**:
- Detects LMS platform from portal URL
- Handles CSRF tokens and session cookies
- Implements retry logic with exponential backoff
- Raises `AuthenticationError` on failure

### 4. Assignment Scraper

**Responsibility**: Extract assignment data from LMS portal pages.

**Interface**:
```python
class AssignmentScraper:
    def scrape_assignments(session: Session) -> List[Assignment]
    def detect_platform(portal_url: str) -> str
    def validate_extraction(assignments: List[Assignment]) -> bool
```

**Platform-Specific Implementations**:
- `MoodleScraper`: Navigates Moodle dashboard and course pages
- `GoogleClassroomScraper`: Uses Google Classroom API when available
- `GenericScraper`: Attempts heuristic-based extraction for unknown platforms

**Key Behaviors**:
- Uses Playwright for JavaScript-rendered content
- Implements selectors for common LMS elements
- Validates extracted data completeness
- Handles pagination for courses with many assignments
- Raises `ScrapingError` when extraction fails

### 5. Assignment Processor

**Responsibility**: Analyze deadlines, detect changes, and categorize assignments by urgency.

**Interface**:
```python
class AssignmentProcessor:
    def categorize_by_urgency(assignments: List[Assignment]) -> CategorizedAssignments
    def detect_new_assignments(current: List[Assignment], previous: List[Assignment]) -> List[Assignment]
    def filter_pending(assignments: List[Assignment]) -> List[Assignment]
    def sort_by_deadline(assignments: List[Assignment]) -> List[Assignment]
```

**Key Behaviors**:
- Identifies assignments due today (within 24 hours)
- Identifies assignments due within next 7 days
- Compares assignment IDs to detect new additions
- Excludes submitted assignments from urgent categories
- Sorts assignments by due date, then by course name

### 6. Data Store

**Responsibility**: Persist assignment history and user completion status.

**Interface**:
```python
class DataStore:
    def save_assignments(assignments: List[Assignment]) -> None
    def load_assignments(since: datetime) -> List[Assignment]
    def mark_completed(assignment_id: str) -> None
    def get_completed_assignments() -> List[str]
    def get_last_check_time() -> datetime
    def update_last_check_time(timestamp: datetime) -> None
```

**Schema**:
```sql
CREATE TABLE assignments (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    course_name TEXT NOT NULL,
    due_date TIMESTAMP NOT NULL,
    status TEXT NOT NULL,
    first_seen TIMESTAMP NOT NULL,
    last_updated TIMESTAMP NOT NULL
);

CREATE TABLE user_completions (
    assignment_id TEXT PRIMARY KEY,
    marked_completed_at TIMESTAMP NOT NULL,
    FOREIGN KEY (assignment_id) REFERENCES assignments(id)
);

CREATE TABLE system_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP NOT NULL
);
```

**Key Behaviors**:
- Uses SQLite for lightweight local storage
- Maintains assignment history for change detection
- Tracks user-marked completions separately from LMS status
- Stores last successful check timestamp

### 7. Notification Formatter

**Responsibility**: Format assignment data into human-readable notification messages.

**Interface**:
```python
class NotificationFormatter:
    def format_daily_summary(categorized: CategorizedAssignments) -> str
    def format_error_notification(error: Exception) -> str
    def format_no_deadlines_message() -> str
```

**Key Behaviors**:
- Creates structured text with clear sections
- Includes assignment title, course, due date/time
- Highlights urgent deadlines (due today)
- Lists new assignments separately
- Formats dates in user-friendly format (e.g., "Today at 11:59 PM", "Monday, Dec 9 at 5:00 PM")

### 8. Notification Sender

**Responsibility**: Deliver formatted messages through configured channels.

**Interface**:
```python
class NotificationSender:
    def send_notification(message: str, channel: NotificationChannel) -> bool
    def send_email(message: str, recipient: str) -> bool
    def send_telegram(message: str, chat_id: str) -> bool
    def send_whatsapp(message: str, phone_number: str) -> bool
```

**Key Behaviors**:
- Supports multiple notification channels
- Implements retry logic for failed deliveries
- Logs delivery status for debugging
- Returns success/failure status
- Raises `NotificationError` after max retries exceeded

### 9. Scheduler

**Responsibility**: Manage periodic execution of deadline checks and notifications.

**Interface**:
```python
class Scheduler:
    def schedule_periodic_checks(interval_hours: int) -> None
    def schedule_daily_notification(time: str) -> None
    def start() -> None
    def stop() -> None
    def run_check_now() -> None
```

**Key Behaviors**:
- Uses APScheduler with persistent job store
- Runs deadline checks every 6 hours
- Sends daily summary at user-specified time
- Implements retry logic for failed checks (30-minute delay)
- Ensures only one check runs at a time (prevents overlapping)

### 10. Main Orchestrator

**Responsibility**: Coordinate all components to execute the complete workflow.

**Interface**:
```python
class DeadlineChecker:
    def run_check_cycle() -> CheckResult
    def send_daily_summary() -> bool
    def handle_error(error: Exception) -> None
    def initialize() -> None
```

**Workflow**:
1. Load configuration and credentials
2. Authenticate to LMS portal
3. Scrape assignment data
4. Process and categorize assignments
5. Detect changes from previous check
6. Save current state to database
7. Send notifications if scheduled
8. Handle errors and send alerts

## Data Models

### Assignment
```python
@dataclass
class Assignment:
    id: str  # Unique identifier (hash of title + course + due_date)
    title: str
    course_name: str
    due_date: datetime
    status: AssignmentStatus  # PENDING or SUBMITTED
    url: Optional[str]  # Link to assignment page
```

### AssignmentStatus
```python
class AssignmentStatus(Enum):
    PENDING = "pending"
    SUBMITTED = "submitted"
```

### CategorizedAssignments
```python
@dataclass
class CategorizedAssignments:
    due_today: List[Assignment]
    due_this_week: List[Assignment]
    newly_added: List[Assignment]
```

### Credentials
```python
@dataclass
class Credentials:
    portal_url: str
    email: str
    password: str
```

### NotificationChannel
```python
class NotificationChannel(Enum):
    EMAIL = "email"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
```

### NotificationSettings
```python
@dataclass
class NotificationSettings:
    channel: NotificationChannel
    recipient: str  # Email address, Telegram chat_id, or WhatsApp phone number
    notification_time: str  # HH:MM format (24-hour)
    enabled: bool
```

### Config
```python
@dataclass
class Config:
    credentials: Credentials
    notification_settings: NotificationSettings
    check_interval_hours: int = 6
    retry_delay_minutes: int = 30
    max_retries: int = 3
```

### CheckResult
```python
@dataclass
class CheckResult:
    success: bool
    assignments_found: int
    new_assignments: int
    errors: List[str]
    timestamp: datetime
```

## Correc
tness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

After analyzing the acceptance criteria, several properties are redundant or can be consolidated. For example:
- Properties 3.1-3.4 (extracting individual fields) are subsumed by Property 3.5 (round-trip serialization)
- Properties 6.1-6.3 (notification content) can be combined into a single comprehensive property
- Properties 7.4-7.5 (channel-specific delivery) can be unified into one property about correct routing

The following properties represent the unique, non-redundant correctness guarantees:

### Property 1: Credential encryption round trip
*For any* credentials object, encrypting then decrypting should produce equivalent credentials with the same portal URL, email, and password.
**Validates: Requirements 1.3**

### Property 2: Credential update persistence
*For any* valid credentials, updating the stored credentials and then loading them should return the updated values.
**Validates: Requirements 1.5**

### Property 3: Session validity after authentication
*For any* successful authentication, the returned session should remain valid for subsequent operations until explicitly logged out or expired.
**Validates: Requirements 2.2**

### Property 4: Automatic re-authentication on expiration
*For any* expired session, attempting an operation should trigger automatic re-authentication and retry the operation successfully.
**Validates: Requirements 2.5**

### Property 5: Assignment data round trip
*For any* list of assignments, serializing to JSON then deserializing should produce an equivalent list with all fields preserved (title, course, due date, status).
**Validates: Requirements 3.5**

### Property 6: Today's deadline identification
*For any* set of assignments, filtering for "due today" should return only assignments with due dates within 24 hours of the current time, excluding submitted assignments.
**Validates: Requirements 4.1, 4.4**

### Property 7: Weekly deadline identification
*For any* set of assignments, filtering for "due this week" should return only assignments with due dates within 7 days of the current time, excluding submitted assignments.
**Validates: Requirements 4.2, 4.4**

### Property 8: New assignment detection
*For any* two sets of assignments (previous and current), the detected new assignments should be exactly those present in current but not in previous, based on assignment ID.
**Validates: Requirements 4.3**

### Property 9: Same-date sorting consistency
*For any* set of assignments with identical due dates, sorting should order them alphabetically by course name in a stable manner.
**Validates: Requirements 4.5**

### Property 10: Check execution logging
*For any* check cycle execution, a log entry should be created containing the execution timestamp and result status.
**Validates: Requirements 5.2**

### Property 11: Pre-notification data freshness
*For any* configured notification time, the most recent check should have completed within the check interval before the notification is sent.
**Validates: Requirements 5.5**

### Property 12: Notification content completeness
*For any* notification summary, it should contain all assignments due today, all assignments due within 7 days, and all newly detected assignments since the last notification.
**Validates: Requirements 6.1, 6.2, 6.3**

### Property 13: Notification channel routing
*For any* configured notification channel, notifications should be delivered using the correct delivery mechanism (SMTP for email, Telegram API for Telegram, Twilio for WhatsApp).
**Validates: Requirements 6.4, 7.4, 7.5**

### Property 14: Error notification detail inclusion
*For any* error that triggers a notification, the notification message should contain the error type, error message, and suggested resolution steps.
**Validates: Requirements 8.4**

### Property 15: Completion status persistence
*For any* assignment marked as completed by the user, loading the assignment data should show it as completed in local storage.
**Validates: Requirements 9.2**

### Property 16: Completed assignment exclusion
*For any* set of assignments where some are marked completed, the notification summary should exclude all completed assignments.
**Validates: Requirements 9.3**

### Property 17: Automatic completion on submission
*For any* assignment with status "submitted" from the LMS, the system should automatically mark it as completed in local storage.
**Validates: Requirements 9.4**

### Property 18: User completion priority
*For any* assignment marked completed by the user, the local completion status should be preserved even if the LMS shows it as pending.
**Validates: Requirements 9.5**

### Property 19: Notification time update application
*For any* change to the notification time setting, the next scheduled notification should occur at the new time, not the old time.
**Validates: Requirements 10.2**

### Property 20: Notification timing accuracy
*For any* configured notification time, the actual delivery should occur within 5 minutes of the specified time.
**Validates: Requirements 10.3**

### Property 21: Multiple notification time support
*For any* configuration with multiple notification times, a summary should be sent at each specified time.
**Validates: Requirements 10.4**

### Property 22: Disabled notification behavior
*For any* period when notifications are disabled, data collection should continue but no notifications should be sent.
**Validates: Requirements 10.5**

### Property 23: HTTPS for external communication
*For any* request to external services (notification APIs, LMS portals), the connection should use HTTPS protocol.
**Validates: Requirements 11.2**

### Property 24: Credential log exclusion
*For any* log file generated by the system, it should not contain plaintext passwords or decrypted credential data.
**Validates: Requirements 11.3**

### Property 25: Complete data deletion
*For any* data deletion request, all credential files, assignment data, and user completion records should be removed from storage.
**Validates: Requirements 11.4**

### Property 26: Restrictive file permissions
*For any* credential file created on disk, the file permissions should be set to 0600 (owner read/write only) on Unix-like systems.
**Validates: Requirements 11.5**

## Error Handling

The system implements comprehensive error handling across all components:

### Authentication Errors
- **AuthenticationError**: Raised when login fails due to invalid credentials or portal issues
- **SessionExpiredError**: Raised when session becomes invalid during operations
- **Handling**: Send immediate notification to user, log error details, retry with exponential backoff

### Scraping Errors
- **ScrapingError**: Raised when assignment data cannot be extracted
- **PlatformDetectionError**: Raised when LMS platform cannot be identified
- **Handling**: Send immediate notification, log HTML snapshot for debugging, attempt generic scraper fallback

### Notification Errors
- **NotificationError**: Raised when message delivery fails
- **ChannelConfigurationError**: Raised when notification channel is misconfigured
- **Handling**: Log failure, retry after 15 minutes, escalate after 3 failures

### Storage Errors
- **EncryptionError**: Raised when credential encryption/decryption fails
- **DatabaseError**: Raised when SQLite operations fail
- **Handling**: Log error, attempt recovery, notify user if unrecoverable

### Scheduling Errors
- **SchedulerError**: Raised when job scheduling fails
- **Handling**: Log error, attempt to reschedule, notify user if persistent

### Error Escalation
- After 3 consecutive check cycle failures, send high-priority notification
- Include detailed error information and troubleshooting steps
- Suggest manual intervention (e.g., "Please verify your portal credentials")

### Graceful Degradation
- If scraping fails, use cached data for notifications with staleness warning
- If notification delivery fails, queue messages for retry
- If database is locked, retry operations with exponential backoff

## Testing Strategy

The system employs a dual testing approach combining unit tests for specific scenarios and property-based tests for universal correctness guarantees.

### Unit Testing

Unit tests verify specific examples, edge cases, and integration points:

**Configuration and Security**:
- First-time setup flow prompts for credentials
- AES-256 encryption algorithm is used for credential storage
- File permissions are set to 0600 on credential files
- Empty notification list produces "no deadlines" message

**Error Handling**:
- Authentication failure triggers immediate notification
- Login failure sends notification with error details
- Scraping failure sends notification with error details
- Notification delivery failure triggers retry after 15 minutes
- Three consecutive failures escalate notification priority

**Channel Selection**:
- Email can be selected as notification channel
- WhatsApp can be selected as notification channel
- Telegram can be selected as notification channel
- Notification time can be configured by user

**Framework**: pytest with fixtures for test data and mocks for external services

### Property-Based Testing

Property-based tests verify universal properties across all inputs using Hypothesis (Python's leading PBT library):

**Configuration**: Each property test runs a minimum of 100 iterations to ensure thorough coverage of the input space.

**Tagging**: Each property-based test includes a comment tag in this format:
```python
# Feature: course-deadline-checker, Property 1: Credential encryption round trip
```

**Test Coverage**:

1. **Property 1: Credential encryption round trip** - Generate random credentials, encrypt, decrypt, verify equality
2. **Property 2: Credential update persistence** - Generate random credentials, update, load, verify new values
3. **Property 3: Session validity after authentication** - Generate random sessions, verify validity for operations
4. **Property 4: Automatic re-authentication on expiration** - Simulate expired sessions, verify re-auth occurs
5. **Property 5: Assignment data round trip** - Generate random assignments, serialize, deserialize, verify equality
6. **Property 6: Today's deadline identification** - Generate assignments with various due dates, verify today filter
7. **Property 7: Weekly deadline identification** - Generate assignments with various due dates, verify 7-day filter
8. **Property 8: New assignment detection** - Generate two assignment sets, verify new ones detected correctly
9. **Property 9: Same-date sorting consistency** - Generate assignments with same dates, verify alphabetical sorting
10. **Property 10: Check execution logging** - Run checks, verify log entries created with timestamp and status
11. **Property 11: Pre-notification data freshness** - Verify checks complete before notification time
12. **Property 12: Notification content completeness** - Generate assignments, verify all categories in summary
13. **Property 13: Notification channel routing** - Generate notifications, verify correct channel used
14. **Property 14: Error notification detail inclusion** - Generate errors, verify details in notifications
15. **Property 15: Completion status persistence** - Mark random assignments complete, verify storage
16. **Property 16: Completed assignment exclusion** - Mark some complete, verify excluded from notifications
17. **Property 17: Automatic completion on submission** - Generate submitted assignments, verify auto-completion
18. **Property 18: User completion priority** - Mark complete locally, verify preserved despite LMS status
19. **Property 19: Notification time update application** - Change time, verify next notification uses new time
20. **Property 20: Notification timing accuracy** - Verify notifications within 5-minute window
21. **Property 21: Multiple notification time support** - Configure multiple times, verify all honored
22. **Property 22: Disabled notification behavior** - Disable notifications, verify data collection continues
23. **Property 23: HTTPS for external communication** - Verify all external requests use HTTPS
24. **Property 24: Credential log exclusion** - Generate logs, verify no plaintext credentials
25. **Property 25: Complete data deletion** - Request deletion, verify all data removed
26. **Property 26: Restrictive file permissions** - Create credential files, verify 0600 permissions

**Generators**: Custom Hypothesis strategies for generating valid assignments, credentials, dates, and configurations

**Framework**: Hypothesis with pytest integration

### Integration Testing

Integration tests verify end-to-end workflows:
- Complete check cycle from authentication to notification
- Multi-platform scraper switching
- Notification delivery through all channels
- Error recovery and retry mechanisms

### Test Data

Test fixtures include:
- Sample HTML from Moodle, Google Classroom, and generic LMS portals
- Mock API responses for notification services
- Sample assignment data with various due dates and statuses
- Configuration files for different scenarios

## Deployment and Configuration

### Installation

```bash
pip install course-deadline-checker
```

### First-Time Setup

```bash
deadline-checker init
```

Prompts for:
- Portal URL
- Email and password
- Notification channel (email/WhatsApp/Telegram)
- Notification recipient
- Preferred notification time

### Configuration File

Located at `~/.config/deadline-checker/config.yaml`:

```yaml
credentials_file: ~/.config/deadline-checker/credentials.enc
database_file: ~/.config/deadline-checker/assignments.db
check_interval_hours: 6
retry_delay_minutes: 30
max_retries: 3

notification:
  channel: email  # or telegram, whatsapp
  recipient: user@example.com
  time: "08:00"  # 24-hour format
  enabled: true
```

### Running the Service

```bash
# Start as background service
deadline-checker start

# Run single check manually
deadline-checker check

# View status
deadline-checker status

# Stop service
deadline-checker stop
```

### Platform-Specific Notes

**Moodle**: Supports standard Moodle installations. May require adjustments for heavily customized themes.

**Google Classroom**: Requires OAuth2 setup. Follow interactive authentication flow on first run.

**Custom Portals**: Uses heuristic-based scraping. May require manual selector configuration in `~/.config/deadline-checker/selectors.yaml`.

## Security Considerations

1. **Credential Storage**: Passwords encrypted with Fernet (AES-128 CBC). Encryption key stored in system keyring or environment variable `DEADLINE_CHECKER_KEY`.

2. **File Permissions**: All configuration and data files restricted to user account (0600 on Unix).

3. **Network Security**: All external communications use HTTPS with certificate verification.

4. **Logging**: Credentials never logged. Error logs sanitized to remove sensitive data.

5. **Memory Safety**: Decrypted credentials held in memory only during active use, cleared after operations.

6. **API Keys**: Notification service API keys stored encrypted alongside credentials.

## Future Enhancements

- Support for additional LMS platforms (Canvas, Blackboard, Schoology)
- Mobile app for on-the-go deadline management
- Calendar integration (Google Calendar, Outlook)
- Smart notifications based on assignment priority and estimated completion time
- Collaborative features for study groups
- Analytics dashboard showing deadline patterns and completion rates
- Voice assistant integration (Alexa, Google Assistant)
- Browser extension for quick deadline checking
