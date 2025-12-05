"""Tests for NotificationSender."""

import pytest
from unittest.mock import patch, MagicMock
from deadline_checker.notification.sender import NotificationSender, NotificationError
from deadline_checker.models import NotificationChannel


class TestNotificationSender:
    """Test suite for NotificationSender."""
    
    def test_send_email_development_mode(self, capsys):
        """Test sending email in development mode (no SMTP server)."""
        sender = NotificationSender()
        
        result = sender.send_email(
            message="Test message",
            recipient="test@example.com",
            subject="Test Subject"
        )
        
        assert result is True
        
        # Check console output
        captured = capsys.readouterr()
        assert "[EMAIL]" in captured.out
        assert "test@example.com" in captured.out
        assert "Test message" in captured.out
    
    def test_send_telegram_development_mode(self, capsys):
        """Test sending Telegram message in development mode."""
        sender = NotificationSender()
        
        result = sender.send_telegram(
            message="Test message",
            chat_id="123456789"
        )
        
        assert result is True
        
        # Check console output
        captured = capsys.readouterr()
        assert "[TELEGRAM]" in captured.out
        assert "123456789" in captured.out
        assert "Test message" in captured.out
    
    def test_send_whatsapp_development_mode(self, capsys):
        """Test sending WhatsApp message in development mode."""
        sender = NotificationSender()
        
        result = sender.send_whatsapp(
            message="Test message",
            phone_number="+1234567890"
        )
        
        assert result is True
        
        # Check console output
        captured = capsys.readouterr()
        assert "[WHATSAPP]" in captured.out
        assert "+1234567890" in captured.out
        assert "Test message" in captured.out
    
    def test_send_notification_email_channel(self, capsys):
        """Test send_notification with email channel."""
        sender = NotificationSender()
        
        result = sender.send_notification(
            message="Test",
            channel=NotificationChannel.EMAIL,
            recipient="test@example.com"
        )
        
        assert result is True
        captured = capsys.readouterr()
        assert "[EMAIL]" in captured.out
    
    def test_send_notification_telegram_channel(self, capsys):
        """Test send_notification with Telegram channel."""
        sender = NotificationSender()
        
        result = sender.send_notification(
            message="Test",
            channel=NotificationChannel.TELEGRAM,
            recipient="123456"
        )
        
        assert result is True
        captured = capsys.readouterr()
        assert "[TELEGRAM]" in captured.out
    
    def test_send_notification_whatsapp_channel(self, capsys):
        """Test send_notification with WhatsApp channel."""
        sender = NotificationSender()
        
        result = sender.send_notification(
            message="Test",
            channel=NotificationChannel.WHATSAPP,
            recipient="+1234567890"
        )
        
        assert result is True
        captured = capsys.readouterr()
        assert "[WHATSAPP]" in captured.out
    
    def test_send_notification_retry_on_failure(self):
        """Test that send_notification retries on failure."""
        sender = NotificationSender(max_retries=3, retry_delay=0)
        
        call_count = 0
        
        def mock_send_email(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Temporary failure")
            return True
        
        sender.send_email = mock_send_email
        
        result = sender.send_notification(
            message="Test",
            channel=NotificationChannel.EMAIL,
            recipient="test@example.com"
        )
        
        assert result is True
        assert call_count == 3
    
    def test_send_notification_fails_after_max_retries(self):
        """Test that send_notification fails after max retries."""
        sender = NotificationSender(max_retries=2, retry_delay=0)
        
        def mock_send_email(*args, **kwargs):
            raise Exception("Persistent failure")
        
        sender.send_email = mock_send_email
        
        with pytest.raises(NotificationError) as exc_info:
            sender.send_notification(
                message="Test",
                channel=NotificationChannel.EMAIL,
                recipient="test@example.com"
            )
        
        assert "after 2 attempts" in str(exc_info.value)
    
    def test_email_message_structure(self, capsys):
        """Test that email message has proper structure."""
        sender = NotificationSender()
        
        sender.send_email(
            message="Test body",
            recipient="user@example.com",
            subject="Custom Subject"
        )
        
        captured = capsys.readouterr()
        assert "user@example.com" in captured.out
        assert "Custom Subject" in captured.out
        assert "Test body" in captured.out
    
    def test_telegram_message_format(self, capsys):
        """Test Telegram message format."""
        sender = NotificationSender()
        
        message = "Line 1\nLine 2\nLine 3"
        sender.send_telegram(message, "123456")
        
        captured = capsys.readouterr()
        assert "Line 1" in captured.out
        assert "Line 2" in captured.out
        assert "Line 3" in captured.out
    
    def test_whatsapp_phone_number_format(self, capsys):
        """Test WhatsApp with different phone number formats."""
        sender = NotificationSender()
        
        sender.send_whatsapp("Test", "+1-234-567-8900")
        
        captured = capsys.readouterr()
        assert "+1-234-567-8900" in captured.out


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
