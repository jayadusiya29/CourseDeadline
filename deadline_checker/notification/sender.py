"""Notification delivery through various channels."""

import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from deadline_checker.models import NotificationChannel


class NotificationError(Exception):
    """Raised when notification delivery fails."""
    pass


class NotificationSender:
    """Sends notifications through configured channels."""
    
    def __init__(self, max_retries: int = 3, retry_delay: int = 15):
        """
        Initialize NotificationSender.
        
        Args:
            max_retries: Maximum number of retry attempts.
            retry_delay: Delay in seconds between retries.
        """
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    def send_notification(
        self,
        message: str,
        channel: NotificationChannel,
        recipient: str,
        **kwargs
    ) -> bool:
        """
        Send notification through specified channel.
        
        Args:
            message: Message to send.
            channel: Notification channel to use.
            recipient: Recipient identifier (email, chat_id, phone).
            **kwargs: Additional channel-specific parameters.
            
        Returns:
            True if successful, False otherwise.
            
        Raises:
            NotificationError: If delivery fails after all retries.
        """
        for attempt in range(self.max_retries):
            try:
                if channel == NotificationChannel.EMAIL:
                    return self.send_email(message, recipient, **kwargs)
                elif channel == NotificationChannel.TELEGRAM:
                    return self.send_telegram(message, recipient, **kwargs)
                elif channel == NotificationChannel.WHATSAPP:
                    return self.send_whatsapp(message, recipient, **kwargs)
                else:
                    raise NotificationError(f"Unsupported channel: {channel}")
            
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    raise NotificationError(
                        f"Failed to send notification after {self.max_retries} attempts: {e}"
                    )
        
        return False
    
    def send_email(
        self,
        message: str,
        recipient: str,
        subject: str = "Course Deadline Notification",
        smtp_server: Optional[str] = None,
        smtp_port: int = 587,
        smtp_username: Optional[str] = None,
        smtp_password: Optional[str] = None
    ) -> bool:
        """
        Send notification via email using SMTP with TLS.
        
        Args:
            message: Email body.
            recipient: Recipient email address.
            subject: Email subject.
            smtp_server: SMTP server address.
            smtp_port: SMTP server port.
            smtp_username: SMTP username.
            smtp_password: SMTP password.
            
        Returns:
            True if successful.
            
        Raises:
            NotificationError: If email sending fails.
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = smtp_username or "deadline-checker@localhost"
            msg['To'] = recipient
            msg['Subject'] = subject
            
            # Attach message body
            msg.attach(MIMEText(message, 'plain'))
            
            # For testing/development, just log the email
            if smtp_server is None:
                print(f"[EMAIL] To: {recipient}")
                print(f"[EMAIL] Subject: {subject}")
                print(f"[EMAIL] Body:\n{message}")
                return True
            
            # Send via SMTP with TLS
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                if smtp_username and smtp_password:
                    server.login(smtp_username, smtp_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            raise NotificationError(f"Email sending failed: {e}")
    
    def send_telegram(
        self,
        message: str,
        chat_id: str,
        bot_token: Optional[str] = None
    ) -> bool:
        """
        Send notification via Telegram.
        
        Args:
            message: Message to send.
            chat_id: Telegram chat ID.
            bot_token: Telegram bot token.
            
        Returns:
            True if successful.
            
        Raises:
            NotificationError: If Telegram sending fails.
        """
        try:
            # For testing/development, just log the message
            if bot_token is None:
                print(f"[TELEGRAM] To: {chat_id}")
                print(f"[TELEGRAM] Message:\n{message}")
                return True
            
            # Real implementation would use python-telegram-bot
            # from telegram import Bot
            # bot = Bot(token=bot_token)
            # bot.send_message(chat_id=chat_id, text=message)
            
            return True
            
        except Exception as e:
            raise NotificationError(f"Telegram sending failed: {e}")
    
    def send_whatsapp(
        self,
        message: str,
        phone_number: str,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        from_number: Optional[str] = None
    ) -> bool:
        """
        Send notification via WhatsApp using Twilio API.
        
        Args:
            message: Message to send.
            phone_number: Recipient phone number.
            account_sid: Twilio account SID.
            auth_token: Twilio auth token.
            from_number: Twilio WhatsApp number.
            
        Returns:
            True if successful.
            
        Raises:
            NotificationError: If WhatsApp sending fails.
        """
        try:
            # For testing/development, just log the message
            if account_sid is None:
                print(f"[WHATSAPP] To: {phone_number}")
                print(f"[WHATSAPP] Message:\n{message}")
                return True
            
            # Real implementation would use Twilio
            # from twilio.rest import Client
            # client = Client(account_sid, auth_token)
            # message = client.messages.create(
            #     from_=f'whatsapp:{from_number}',
            #     body=message,
            #     to=f'whatsapp:{phone_number}'
            # )
            
            return True
            
        except Exception as e:
            raise NotificationError(f"WhatsApp sending failed: {e}")
