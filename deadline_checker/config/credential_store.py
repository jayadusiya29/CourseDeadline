"""Secure credential storage with encryption."""

import os
import json
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet
from deadline_checker.models import Credentials


class EncryptionError(Exception):
    """Raised when encryption or decryption fails."""
    pass


class CredentialStore:
    """Manages secure storage and retrieval of credentials."""
    
    def __init__(self, key: Optional[bytes] = None):
        """
        Initialize the credential store.
        
        Args:
            key: Encryption key. If None, will attempt to load from environment
                 variable DEADLINE_CHECKER_KEY or generate a new one.
        """
        if key is None:
            key = self._load_or_generate_key()
        
        try:
            self._cipher = Fernet(key)
            self._key = key
        except Exception as e:
            raise EncryptionError(f"Failed to initialize encryption: {e}")
    
    def _load_or_generate_key(self) -> bytes:
        """Load encryption key from environment, key file, or generate new one."""
        # Try environment variable first
        key_str = os.environ.get("DEADLINE_CHECKER_KEY")
        if key_str:
            try:
                return key_str.encode()
            except Exception:
                pass
        
        # Try loading from key file
        key_file = Path.home() / ".config" / "deadline-checker" / ".key"
        if key_file.exists():
            return key_file.read_bytes()
        
        # Generate new key and save it
        key = Fernet.generate_key()
        key_file.parent.mkdir(parents=True, exist_ok=True)
        key_file.write_bytes(key)
        
        # Set restrictive permissions on Unix
        if os.name != 'nt':
            os.chmod(key_file, 0o600)
        
        return key
    
    @staticmethod
    def generate_encryption_key() -> bytes:
        """
        Generate a new encryption key.
        
        Returns:
            A new Fernet encryption key
        """
        return Fernet.generate_key()
    
    def encrypt_credentials(self, credentials: Credentials) -> bytes:
        """
        Encrypt credentials.
        
        Args:
            credentials: Credentials object to encrypt
            
        Returns:
            Encrypted credentials as bytes
            
        Raises:
            EncryptionError: If encryption fails
        """
        try:
            # Convert credentials to JSON
            creds_dict = {
                "portal_url": credentials.portal_url,
                "email": credentials.email,
                "password": credentials.password
            }
            creds_json = json.dumps(creds_dict)
            
            # Encrypt
            encrypted = self._cipher.encrypt(creds_json.encode())
            return encrypted
            
        except Exception as e:
            raise EncryptionError(f"Failed to encrypt credentials: {e}")
    
    def decrypt_credentials(self, encrypted_data: bytes) -> Credentials:
        """
        Decrypt credentials.
        
        Args:
            encrypted_data: Encrypted credentials bytes
            
        Returns:
            Decrypted Credentials object
            
        Raises:
            EncryptionError: If decryption fails
        """
        try:
            # Decrypt
            decrypted = self._cipher.decrypt(encrypted_data)
            creds_dict = json.loads(decrypted.decode())
            
            # Create Credentials object
            return Credentials(
                portal_url=creds_dict["portal_url"],
                email=creds_dict["email"],
                password=creds_dict["password"]
            )
            
        except Exception as e:
            raise EncryptionError(f"Failed to decrypt credentials: {e}")
    
    def store_credentials(self, credentials: Credentials, file_path: str) -> None:
        """
        Encrypt and store credentials to file.
        
        Args:
            credentials: Credentials to store
            file_path: Path to store encrypted credentials
            
        Raises:
            EncryptionError: If encryption or file operations fail
        """
        try:
            # Encrypt credentials
            encrypted = self.encrypt_credentials(credentials)
            
            # Ensure directory exists
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to file
            path.write_bytes(encrypted)
            
            # Set restrictive permissions (0600) on Unix-like systems
            if os.name != 'nt':  # Not Windows
                os.chmod(file_path, 0o600)
            
        except EncryptionError:
            raise
        except Exception as e:
            raise EncryptionError(f"Failed to store credentials: {e}")
    
    def load_credentials(self, file_path: str) -> Credentials:
        """
        Load and decrypt credentials from file.
        
        Args:
            file_path: Path to encrypted credentials file
            
        Returns:
            Decrypted Credentials object
            
        Raises:
            EncryptionError: If file operations or decryption fail
        """
        try:
            # Read encrypted data
            path = Path(file_path)
            if not path.exists():
                raise EncryptionError(f"Credentials file not found: {file_path}")
            
            encrypted = path.read_bytes()
            
            # Decrypt and return
            return self.decrypt_credentials(encrypted)
            
        except EncryptionError:
            raise
        except Exception as e:
            raise EncryptionError(f"Failed to load credentials: {e}")
    
    def get_key(self) -> bytes:
        """
        Get the current encryption key.
        
        Returns:
            The encryption key as bytes
        """
        return self._key
