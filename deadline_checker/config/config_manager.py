"""Configuration management for Course Deadline Checker."""

import os
import yaml
from pathlib import Path
from typing import Optional
from deadline_checker.models import Config, Credentials, NotificationSettings, NotificationChannel
from deadline_checker.config.credential_store import CredentialStore


class ConfigurationError(Exception):
    """Raised when configuration operations fail."""
    pass


class ConfigManager:
    """Manages system configuration including credentials and preferences."""
    
    DEFAULT_CONFIG_DIR = Path.home() / ".config" / "deadline-checker"
    DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.yaml"
    DEFAULT_CREDENTIALS_FILE = DEFAULT_CONFIG_DIR / "credentials.enc"
    DEFAULT_DATABASE_FILE = DEFAULT_CONFIG_DIR / "assignments.db"
    
    def __init__(self, config_path: Optional[str] = None, credential_store: Optional[CredentialStore] = None):
        """
        Initialize ConfigManager.
        
        Args:
            config_path: Path to configuration file. Uses default if None.
            credential_store: CredentialStore instance. Creates new if None.
        """
        self.config_path = Path(config_path) if config_path else self.DEFAULT_CONFIG_FILE
        self.credential_store = credential_store or CredentialStore()
        self._config: Optional[Config] = None
    
    def load_config(self) -> Config:
        """
        Load configuration from file.
        
        Returns:
            Loaded Config object.
            
        Raises:
            ConfigurationError: If configuration cannot be loaded.
        """
        try:
            if not self.config_path.exists():
                raise ConfigurationError(
                    f"Configuration file not found: {self.config_path}. "
                    "Run 'deadline-checker init' to set up."
                )
            
            # Load YAML config
            with open(self.config_path, 'r') as f:
                config_dict = yaml.safe_load(f)
            
            # Load encrypted credentials
            credentials_file = config_dict.get('credentials_file', str(self.DEFAULT_CREDENTIALS_FILE))
            credentials = self.credential_store.load_credentials(credentials_file)
            
            # Parse notification settings
            notif_dict = config_dict.get('notification', {})
            notification_settings = NotificationSettings(
                channel=NotificationChannel(notif_dict.get('channel', 'email')),
                recipient=notif_dict.get('recipient', ''),
                notification_time=notif_dict.get('time', '08:00'),
                enabled=notif_dict.get('enabled', True)
            )
            
            # Create Config object
            self._config = Config(
                credentials=credentials,
                notification_settings=notification_settings,
                check_interval_hours=config_dict.get('check_interval_hours', 6),
                retry_delay_minutes=config_dict.get('retry_delay_minutes', 30),
                max_retries=config_dict.get('max_retries', 3)
            )
            
            return self._config
            
        except (FileNotFoundError, yaml.YAMLError) as e:
            raise ConfigurationError(f"Failed to load configuration: {e}")
    
    def save_config(self, config: Config) -> None:
        """
        Save configuration to file.
        
        Args:
            config: Config object to save.
            
        Raises:
            ConfigurationError: If configuration cannot be saved.
        """
        try:
            # Ensure config directory exists
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Store encrypted credentials
            credentials_file = str(self.DEFAULT_CREDENTIALS_FILE)
            self.credential_store.store_credentials(config.credentials, credentials_file)
            
            # Create YAML config (without credentials)
            config_dict = {
                'credentials_file': credentials_file,
                'database_file': str(self.DEFAULT_DATABASE_FILE),
                'check_interval_hours': config.check_interval_hours,
                'retry_delay_minutes': config.retry_delay_minutes,
                'max_retries': config.max_retries,
                'notification': {
                    'channel': config.notification_settings.channel.value,
                    'recipient': config.notification_settings.recipient,
                    'time': config.notification_settings.notification_time,
                    'enabled': config.notification_settings.enabled
                }
            }
            
            # Write YAML config
            with open(self.config_path, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False)
            
            self._config = config
            
        except Exception as e:
            raise ConfigurationError(f"Failed to save configuration: {e}")
    
    def get_credentials(self) -> Credentials:
        """
        Get current credentials.
        
        Returns:
            Current Credentials object.
            
        Raises:
            ConfigurationError: If config not loaded.
        """
        if self._config is None:
            self._config = self.load_config()
        return self._config.credentials
    
    def update_credentials(self, credentials: Credentials) -> None:
        """
        Update stored credentials.
        
        Args:
            credentials: New credentials to store.
            
        Raises:
            ConfigurationError: If update fails.
        """
        if self._config is None:
            self._config = self.load_config()
        
        self._config.credentials = credentials
        self.save_config(self._config)
    
    def get_notification_settings(self) -> NotificationSettings:
        """
        Get current notification settings.
        
        Returns:
            Current NotificationSettings object.
            
        Raises:
            ConfigurationError: If config not loaded.
        """
        if self._config is None:
            self._config = self.load_config()
        return self._config.notification_settings
    
    def update_notification_settings(self, settings: NotificationSettings) -> None:
        """
        Update notification settings.
        
        Args:
            settings: New notification settings.
            
        Raises:
            ConfigurationError: If update fails.
        """
        if self._config is None:
            self._config = self.load_config()
        
        self._config.notification_settings = settings
        self.save_config(self._config)
    
    def is_first_run(self) -> bool:
        """
        Check if this is the first run (no config exists).
        
        Returns:
            True if config file doesn't exist, False otherwise.
        """
        return not self.config_path.exists()
    
    def initialize_first_run(self, portal_url: str, email: str, password: str,
                            notification_channel: str, recipient: str,
                            notification_time: str = "08:00") -> None:
        """
        Initialize configuration for first-time setup.
        
        Args:
            portal_url: LMS portal URL.
            email: User email for login.
            password: User password for login.
            notification_channel: Notification channel (email/telegram/whatsapp).
            recipient: Notification recipient (email address, chat_id, or phone).
            notification_time: Time for daily notifications (HH:MM format).
            
        Raises:
            ConfigurationError: If initialization fails.
        """
        try:
            credentials = Credentials(
                portal_url=portal_url,
                email=email,
                password=password
            )
            
            notification_settings = NotificationSettings(
                channel=NotificationChannel(notification_channel),
                recipient=recipient,
                notification_time=notification_time,
                enabled=True
            )
            
            config = Config(
                credentials=credentials,
                notification_settings=notification_settings
            )
            
            self.save_config(config)
            
        except Exception as e:
            raise ConfigurationError(f"Failed to initialize configuration: {e}")
