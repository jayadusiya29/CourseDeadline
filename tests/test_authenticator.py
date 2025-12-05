"""Tests for LMS authenticators."""

import pytest
from deadline_checker.auth.authenticator import (
    LMSAuthenticator, MoodleAuthenticator, GoogleClassroomAuthenticator,
    GenericAuthenticator, get_authenticator, AuthenticationError, Session
)
from deadline_checker.models import Credentials


class TestLMSAuthenticator:
    """Test suite for LMS authenticators."""
    
    def test_detect_platform_moodle(self):
        """Test detecting Moodle platform."""
        assert LMSAuthenticator.detect_platform("https://moodle.university.edu") == "moodle"
        assert LMSAuthenticator.detect_platform("https://learn.moodle.com") == "moodle"
    
    def test_detect_platform_google_classroom(self):
        """Test detecting Google Classroom platform."""
        assert LMSAuthenticator.detect_platform("https://classroom.google.com") == "google_classroom"
        assert LMSAuthenticator.detect_platform("https://google.classroom.edu") == "google_classroom"
    
    def test_detect_platform_generic(self):
        """Test detecting generic platform."""
        assert LMSAuthenticator.detect_platform("https://custom-lms.university.edu") == "generic"
        assert LMSAuthenticator.detect_platform("https://learn.example.com") == "generic"
    
    def test_get_authenticator_moodle(self):
        """Test getting Moodle authenticator."""
        auth = get_authenticator("https://moodle.test.com")
        assert isinstance(auth, MoodleAuthenticator)
    
    def test_get_authenticator_google_classroom(self):
        """Test getting Google Classroom authenticator."""
        auth = get_authenticator("https://classroom.google.com")
        assert isinstance(auth, GoogleClassroomAuthenticator)
    
    def test_get_authenticator_generic(self):
        """Test getting generic authenticator."""
        auth = get_authenticator("https://custom.lms.com")
        assert isinstance(auth, GenericAuthenticator)


class TestSession:
    """Test suite for Session class."""
    
    def test_session_creation(self):
        """Test creating a session."""
        session_data = {'token': 'test_token'}
        session = Session(session_data, 'moodle')
        
        assert session.session_data == session_data
        assert session.platform == 'moodle'
        assert session.is_valid is True
    
    def test_session_invalidate(self):
        """Test invalidating a session."""
        session = Session({'token': 'test'}, 'moodle')
        assert session.is_valid is True
        
        session.invalidate()
        assert session.is_valid is False


class TestMoodleAuthenticator:
    """Test suite for MoodleAuthenticator."""
    
    def test_authenticate_success(self):
        """Test successful Moodle authentication."""
        auth = MoodleAuthenticator()
        credentials = Credentials(
            portal_url="https://moodle.test.com",
            email="student@test.com",
            password="password123"
        )
        
        session = auth.authenticate(credentials)
        
        assert isinstance(session, Session)
        assert session.platform == 'moodle'
        assert session.is_valid is True
    
    def test_is_authenticated_valid_session(self):
        """Test checking valid Moodle session."""
        auth = MoodleAuthenticator()
        session = Session({'cookies': {'MoodleSession': 'token'}}, 'moodle')
        
        assert auth.is_authenticated(session) is True
    
    def test_is_authenticated_invalid_session(self):
        """Test checking invalid Moodle session."""
        auth = MoodleAuthenticator()
        session = Session({'cookies': {}}, 'moodle')
        session.invalidate()
        
        assert auth.is_authenticated(session) is False
    
    def test_logout(self):
        """Test Moodle logout."""
        auth = MoodleAuthenticator()
        session = Session({'cookies': {'MoodleSession': 'token'}}, 'moodle')
        
        auth.logout(session)
        assert session.is_valid is False


class TestGoogleClassroomAuthenticator:
    """Test suite for GoogleClassroomAuthenticator."""
    
    def test_authenticate_success(self):
        """Test successful Google Classroom authentication."""
        auth = GoogleClassroomAuthenticator()
        credentials = Credentials(
            portal_url="https://classroom.google.com",
            email="student@gmail.com",
            password="password123"
        )
        
        session = auth.authenticate(credentials)
        
        assert isinstance(session, Session)
        assert session.platform == 'google_classroom'
        assert 'access_token' in session.session_data
    
    def test_is_authenticated_valid_session(self):
        """Test checking valid Google Classroom session."""
        auth = GoogleClassroomAuthenticator()
        session = Session({'access_token': 'token123'}, 'google_classroom')
        
        assert auth.is_authenticated(session) is True
    
    def test_is_authenticated_invalid_session(self):
        """Test checking invalid Google Classroom session."""
        auth = GoogleClassroomAuthenticator()
        session = Session({}, 'google_classroom')
        session.invalidate()
        
        assert auth.is_authenticated(session) is False
    
    def test_refresh_session_with_token(self):
        """Test refreshing Google Classroom session."""
        auth = GoogleClassroomAuthenticator()
        session = Session({
            'access_token': 'old_token',
            'refresh_token': 'refresh_token'
        }, 'google_classroom')
        
        refreshed = auth.refresh_session(session)
        assert isinstance(refreshed, Session)
    
    def test_refresh_session_without_token_raises_error(self):
        """Test refreshing without refresh token raises error."""
        auth = GoogleClassroomAuthenticator()
        session = Session({'access_token': 'token'}, 'google_classroom')
        
        with pytest.raises(AuthenticationError):
            auth.refresh_session(session)


class TestGenericAuthenticator:
    """Test suite for GenericAuthenticator."""
    
    def test_authenticate_success(self):
        """Test successful generic authentication."""
        auth = GenericAuthenticator()
        credentials = Credentials(
            portal_url="https://custom.lms.com",
            email="student@test.com",
            password="password123"
        )
        
        session = auth.authenticate(credentials)
        
        assert isinstance(session, Session)
        assert session.platform == 'generic'
        assert session.is_valid is True
    
    def test_is_authenticated_valid_session(self):
        """Test checking valid generic session."""
        auth = GenericAuthenticator()
        session = Session({'cookies': {'PHPSESSID': 'session_id'}}, 'generic')
        
        assert auth.is_authenticated(session) is True
    
    def test_is_authenticated_invalid_session(self):
        """Test checking invalid generic session."""
        auth = GenericAuthenticator()
        session = Session({}, 'generic')
        session.invalidate()
        
        assert auth.is_authenticated(session) is False
    
    def test_logout(self):
        """Test generic logout."""
        auth = GenericAuthenticator()
        session = Session({'cookies': {'PHPSESSID': 'id'}}, 'generic')
        
        auth.logout(session)
        assert session.is_valid is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
