"""Tests for SessionManager."""

import pytest
from unittest.mock import Mock, patch
from deadline_checker.auth.session_manager import SessionManager, with_auto_reauth
from deadline_checker.auth.authenticator import (
    Session, AuthenticationError, SessionExpiredError
)
from deadline_checker.models import Credentials


class TestSessionManager:
    """Test suite for SessionManager."""
    
    def test_get_session_authenticates_on_first_call(self):
        """Test that get_session authenticates on first call."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        session = manager.get_session()
        
        assert isinstance(session, Session)
        assert session.is_valid
    
    def test_get_session_reuses_valid_session(self):
        """Test that get_session reuses valid session."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        session1 = manager.get_session()
        session2 = manager.get_session()
        
        # Should be the same session object
        assert session1 is session2
    
    def test_get_session_reauthenticates_invalid_session(self):
        """Test that get_session re-authenticates if session is invalid."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        session1 = manager.get_session()
        
        # Invalidate session
        session1.invalidate()
        
        # Should get new session
        session2 = manager.get_session()
        assert session2 is not session1
        assert session2.is_valid
    
    def test_refresh_session(self):
        """Test refreshing a session."""
        credentials = Credentials(
            portal_url="https://classroom.google.com",
            email="test@gmail.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        session1 = manager.get_session()
        
        # Refresh session
        session2 = manager.refresh_session()
        
        assert isinstance(session2, Session)
        assert session2.is_valid
    
    def test_refresh_session_without_existing_session(self):
        """Test refreshing when no session exists."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        
        # Refresh without getting session first
        session = manager.refresh_session()
        
        assert isinstance(session, Session)
        assert session.is_valid
    
    def test_invalidate_session(self):
        """Test invalidating a session."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        session = manager.get_session()
        
        assert session.is_valid
        
        manager.invalidate_session()
        
        assert not session.is_valid
        assert manager._session is None
    
    def test_execute_with_session_success(self):
        """Test executing operation with session."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        
        def operation(session: Session) -> str:
            return f"Success with {session.platform}"
        
        result = manager.execute_with_session(operation)
        
        assert result == "Success with moodle"
    
    def test_execute_with_session_auto_refresh_on_expiration(self):
        """Test that execute_with_session auto-refreshes on expiration."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        call_count = 0
        
        def operation(session: Session) -> str:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise SessionExpiredError("Session expired")
            return "Success after refresh"
        
        result = manager.execute_with_session(operation)
        
        assert result == "Success after refresh"
        assert call_count == 2
    
    def test_authenticate_with_retry_on_failure(self):
        """Test retry logic on authentication failure."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials, max_retries=2)
        
        # Mock authenticator to fail first time, succeed second time
        original_auth = manager.authenticator.authenticate
        call_count = 0
        
        def mock_authenticate(creds):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise AuthenticationError("First attempt failed")
            return original_auth(creds)
        
        manager.authenticator.authenticate = mock_authenticate
        
        # Should succeed on second attempt
        session = manager.get_session()
        assert isinstance(session, Session)
        assert call_count == 2
    
    def test_authenticate_fails_after_max_retries(self):
        """Test that authentication fails after max retries."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials, max_retries=2)
        
        # Mock authenticator to always fail
        def mock_authenticate(creds):
            raise AuthenticationError("Always fails")
        
        manager.authenticator.authenticate = mock_authenticate
        
        with pytest.raises(AuthenticationError) as exc_info:
            manager.get_session()
        
        assert "after 2 attempts" in str(exc_info.value)


class TestWithAutoReauthDecorator:
    """Test suite for with_auto_reauth decorator."""
    
    def test_decorator_success(self):
        """Test decorator with successful operation."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        
        @with_auto_reauth
        def test_operation(session_manager: SessionManager, value: int) -> int:
            return value * 2
        
        result = test_operation(manager, 5)
        assert result == 10
    
    def test_decorator_auto_refresh_on_expiration(self):
        """Test decorator auto-refreshes on session expiration."""
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="test@test.com",
            password="password"
        )
        
        manager = SessionManager(credentials)
        call_count = 0
        
        @with_auto_reauth
        def test_operation(session_manager: SessionManager) -> str:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                raise SessionExpiredError("Session expired")
            return "Success"
        
        result = test_operation(manager)
        
        assert result == "Success"
        assert call_count == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
