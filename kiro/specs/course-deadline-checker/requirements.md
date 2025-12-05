# Requirements Document

## Introduction

The Course Deadline Checker is an automated workflow system that monitors learning management system (LMS) portals for assignment deadlines and sends timely reminders to students. The system eliminates manual deadline checking by automatically logging into course portals, extracting assignment information, and delivering structured notifications about upcoming and new assignments.

## Glossary

- **LMS**: Learning Management System - a software application for administration, documentation, tracking, reporting, and delivery of educational courses (e.g., Moodle, Google Classroom)
- **Assignment**: A task or piece of work assigned to a student as part of a course
- **Deadline**: The date and time by which an assignment must be submitted
- **Portal**: The web-based interface of the LMS where students access course materials and assignments
- **Scraping**: The automated process of extracting data from web pages
- **Notification Channel**: The communication method used to send reminders (email, WhatsApp, or Telegram)
- **System**: The Course Deadline Checker automation workflow
- **User**: The student who uses the Course Deadline Checker to monitor their assignments

## Requirements

### Requirement 1

**User Story:** As a user, I want to configure my LMS portal credentials, so that the system can access my course information on my behalf.

#### Acceptance Criteria

1. WHEN the system starts for the first time, THE System SHALL prompt the User for the portal URL
2. WHEN the system starts for the first time, THE System SHALL prompt the User for login credentials including email and password
3. WHEN credentials are provided, THE System SHALL store them using secure encryption
4. WHERE credential storage is implemented, THE System SHALL use industry-standard encryption algorithms to protect sensitive data
5. WHEN the User requests credential updates, THE System SHALL allow modification of stored portal URL and login details

### Requirement 2

**User Story:** As a user, I want the system to automatically log into my LMS portal, so that I don't have to manually access it to check deadlines.

#### Acceptance Criteria

1. WHEN the scheduled check time arrives, THE System SHALL authenticate to the LMS using stored credentials
2. WHEN authentication succeeds, THE System SHALL maintain the session for data extraction
3. IF authentication fails, THEN THE System SHALL send an immediate notification to the User with failure details
4. WHEN the LMS uses multi-factor authentication, THE System SHALL handle the authentication flow appropriately
5. WHEN the session expires during data extraction, THE System SHALL re-authenticate automatically

### Requirement 3

**User Story:** As a user, I want the system to extract all assignment information from my courses, so that I have a complete view of my deadlines.

#### Acceptance Criteria

1. WHEN logged into the portal, THE System SHALL extract the assignment title for each assignment
2. WHEN logged into the portal, THE System SHALL extract the course name or subject name for each assignment
3. WHEN logged into the portal, THE System SHALL extract the due date and time for each assignment
4. WHEN logged into the portal, THE System SHALL extract the submission status indicating whether the assignment is pending or submitted
5. WHEN extraction completes, THE System SHALL store all assignment data in structured JSON format

### Requirement 4

**User Story:** As a user, I want the system to identify which deadlines are urgent, so that I can prioritize my work effectively.

#### Acceptance Criteria

1. WHEN processing assignment data, THE System SHALL identify all assignments due on the current date
2. WHEN processing assignment data, THE System SHALL identify all assignments due within the next seven days
3. WHEN comparing current data with previous data, THE System SHALL detect assignments that were added since the last check
4. WHEN categorizing deadlines, THE System SHALL exclude assignments that have already been submitted
5. WHEN multiple assignments share the same due date, THE System SHALL sort them by course name alphabetically

### Requirement 5

**User Story:** As a user, I want the system to run automatically throughout the day, so that I always have up-to-date deadline information.

#### Acceptance Criteria

1. WHEN the system is active, THE System SHALL execute the deadline check process every six hours
2. WHEN a scheduled check begins, THE System SHALL log the execution time and status
3. IF a scheduled check fails, THEN THE System SHALL retry the check after thirty minutes
4. WHEN the system restarts, THE System SHALL resume the scheduled check cycle automatically
5. WHERE the User configures a custom notification time, THE System SHALL adjust the check schedule to ensure data is current before notification delivery

### Requirement 6

**User Story:** As a user, I want to receive a daily summary of my deadlines, so that I can plan my day and week effectively.

#### Acceptance Criteria

1. WHEN the notification time arrives, THE System SHALL compile a summary containing assignments due today
2. WHEN the notification time arrives, THE System SHALL compile a summary containing assignments due within the next seven days
3. WHEN the notification time arrives, THE System SHALL compile a summary containing newly added assignments since the last notification
4. WHEN the summary is compiled, THE System SHALL send it through the User's configured notification channel
5. WHEN no deadlines exist for the notification period, THE System SHALL send a confirmation message indicating no upcoming deadlines

### Requirement 7

**User Story:** As a user, I want to choose how I receive notifications, so that I can get reminders through my preferred communication method.

#### Acceptance Criteria

1. WHEN configuring the system, THE System SHALL allow the User to select email as a notification channel
2. WHEN configuring the system, THE System SHALL allow the User to select WhatsApp as a notification channel
3. WHEN configuring the system, THE System SHALL allow the User to select Telegram as a notification channel
4. WHEN email is selected, THE System SHALL deliver notifications to the User's specified email address
5. WHEN WhatsApp or Telegram is selected, THE System SHALL deliver notifications using the respective messaging API

### Requirement 8

**User Story:** As a user, I want to be notified immediately when the system encounters errors, so that I can take corrective action and not miss important deadlines.

#### Acceptance Criteria

1. IF login to the portal fails, THEN THE System SHALL send an immediate notification to the User
2. IF data extraction fails due to portal changes, THEN THE System SHALL send an immediate notification to the User
3. IF the notification delivery fails, THEN THE System SHALL log the failure and retry delivery after fifteen minutes
4. WHEN sending error notifications, THE System SHALL include specific error details and suggested resolution steps
5. IF three consecutive check cycles fail, THEN THE System SHALL escalate the notification priority

### Requirement 9

**User Story:** As a user, I want to mark assignments as completed in the system, so that I can track my progress independently of the LMS.

#### Acceptance Criteria

1. WHEN the User views assignment data, THE System SHALL provide an interface to mark assignments as completed
2. WHEN an assignment is marked as completed, THE System SHALL update the assignment status in local storage
3. WHEN an assignment is marked as completed, THE System SHALL exclude it from future deadline notifications
4. WHEN the LMS shows an assignment as submitted, THE System SHALL automatically mark it as completed
5. WHEN the User marks an assignment as completed but the LMS shows it as pending, THE System SHALL preserve the User's local completion status

### Requirement 10

**User Story:** As a user, I want to customize when I receive notifications, so that reminders arrive at times that work best for my schedule.

#### Acceptance Criteria

1. WHEN configuring notification preferences, THE System SHALL allow the User to specify a preferred notification time
2. WHEN the User changes the notification time, THE System SHALL apply the new time starting from the next notification cycle
3. WHEN the notification time is set, THE System SHALL deliver the daily summary within five minutes of the specified time
4. WHERE multiple notification times are configured, THE System SHALL send summaries at each specified time
5. WHEN the User disables notifications temporarily, THE System SHALL continue collecting data but suppress notification delivery

### Requirement 11

**User Story:** As a user, I want my credentials and personal data to remain secure, so that my account information is protected from unauthorized access.

#### Acceptance Criteria

1. WHEN storing credentials, THE System SHALL encrypt passwords using AES-256 encryption or equivalent
2. WHEN transmitting data to external services, THE System SHALL use secure HTTPS connections
3. WHEN accessing stored credentials, THE System SHALL decrypt them only in memory and never write them to logs
4. WHEN the User requests data deletion, THE System SHALL remove all stored credentials and assignment data permanently
5. WHERE credential files exist on disk, THE System SHALL set file permissions to restrict access to the User's account only
