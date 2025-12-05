"""Data models for Course Deadline Checker."""

import hashlib
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import List, Optional


class AssignmentStatus(Enum):
    """Status of an assignment."""
    PENDING = "pending"
    SUBMITTED = "submitted"


class NotificationChannel(Enum):
    """Available notification channels."""
    EMAIL = "email"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"


@dataclass
class Credentials:
    """User credentials for LMS portal."""
    portal_url: str
    email: str
    password: str


@dataclass
class NotificationSettings:
    """Notification configuration."""
    channel: NotificationChannel
    recipient: str  # Email address, Telegram chat_id, or WhatsApp phone number
    notification_time: str  # HH:MM format (24-hour)
    enabled: bool = True


@dataclass
class Config:
    """System configuration."""
    credentials: Credentials
    notification_settings: NotificationSettings
    check_interval_hours: int = 6
    retry_delay_minutes: int = 30
    max_retries: int = 3


@dataclass
class Assignment:
    """Assignment information from LMS."""
    id: str  # Unique identifier (hash of title + course + due_date)
    title: str
    course_name: str
    due_date: datetime
    status: AssignmentStatus
    url: Optional[str] = None


@dataclass
class CategorizedAssignments:
    """Assignments categorized by urgency."""
    due_today: List[Assignment]
    due_this_week: List[Assignment]
    newly_added: List[Assignment]


@dataclass
class CheckResult:
    """Result of a deadline check cycle."""
    success: bool
    assignments_found: int
    new_assignments: int
    errors: List[str]
    timestamp: datetime


def generate_assignment_id(title: str, course_name: str, due_date: datetime) -> str:
    """
    Generate unique assignment ID from title, course, and due date.
    
    Args:
        title: Assignment title.
        course_name: Course name.
        due_date: Assignment due date.
        
    Returns:
        Unique assignment ID as hex string.
    """
    # Create a string combining all identifying information
    id_string = f"{title}|{course_name}|{due_date.isoformat()}"
    
    # Generate SHA-256 hash
    hash_obj = hashlib.sha256(id_string.encode('utf-8'))
    
    # Return first 16 characters of hex digest for reasonable length
    return hash_obj.hexdigest()[:16]
