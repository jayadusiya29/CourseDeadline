"""Session management with automatic re-authentication."""

import time
from typing import Callable, TypeVar, Any
from functools import wraps
from deadline_checker.auth.authenticator import (
    LMSAuthenticator, Session, AuthenticationError, SessionExpiredError, get_authenticator
)
from deadline_checker.models import Credentials


T = TypeVar('T')


class SessionManager:
    """Manages LMS sessions with automatic re-authentication."""
    
    def __init__(self, credentials: Credentials, max_retries: int = 3):
        """
        Initialize SessionManager.
        
        Args:
            credentials: User credentials for authentication.
            max_retries: Maximum number of retry attempts.
        """
        self.credentials = credentials
        self.max_retries = max_retries
        self.authenticator = get_authenticator(credentials.portal_url)
        self._session: Session | None = None
    
    def get_session(self) -> Session:
        """
        Get current session, authenticating if necessary.
        
        Returns:
            Valid Session object.
            
        Raises:
            AuthenticationError: If authentication fails.
        """
        if self._session is None or not self.authenticator.is_authenticated(self._session):
            self._session = self._authenticate_with_retry()
        
        return self._session
    
    def _authenticate_with_retry(self) -> Session:
        """
        Authenticate with exponential backoff retry logic.
        
        Returns:
            Authenticated Session.
            
        Raises:
            AuthenticationError: If all retry attempts fail.
        """
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return self.authenticator.authenticate(self.credentials)
            except AuthenticationError as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    # Exponential backoff: 1s, 2s, 4s, etc.
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
        
        raise AuthenticationError(
            f"Authentication failed after {self.max_retries} attempts: {last_error}"
        )
    
    def refresh_session(self) -> Session:
        """
        Refresh the current session.
        
        Returns:
            Refreshed Session.
            
        Raises:
            AuthenticationError: If refresh fails.
        """
        if self._session is None:
            return self.get_session()
        
        try:
            self._session = self.authenticator.refresh_session(self._session)
            return self._session
        except AuthenticationError:
            # If refresh fails, try full re-authentication
            self._session = None
            return self.get_session()
    
    def invalidate_session(self) -> None:
        """Invalidate the current session."""
        if self._session:
            self.authenticator.logout(self._session)
            self._session = None
    
    def execute_with_session(self, operation: Callable[[Session], T]) -> T:
        """
        Execute an operation with automatic session management.
        
        If the operation fails due to session expiration, automatically
        re-authenticates and retries the operation.
        
        Args:
            operation: Function that takes a Session and returns a result.
            
        Returns:
            Result of the operation.
            
        Raises:
            AuthenticationError: If re-authentication fails.
            Exception: Any exception raised by the operation.
        """
        session = self.get_session()
        
        try:
            return operation(session)
        except SessionExpiredError:
            # Session expired, refresh and retry
            session = self.refresh_session()
            return operation(session)


def with_auto_reauth(func: Callable) -> Callable:
    """
    Decorator for automatic re-authentication on session expiration.
    
    The decorated function should accept a SessionManager as its first argument.
    
    Args:
        func: Function to decorate.
        
    Returns:
        Decorated function with automatic re-authentication.
    """
    @wraps(func)
    def wrapper(session_manager: SessionManager, *args, **kwargs) -> Any:
        try:
            return func(session_manager, *args, **kwargs)
        except SessionExpiredError:
            # Refresh session and retry
            session_manager.refresh_session()
            return func(session_manager, *args, **kwargs)
    
    return wrapper
