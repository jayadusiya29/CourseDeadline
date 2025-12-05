"""Tests for CredentialStore."""

import os
import tempfile
from pathlib import Path
import pytest
from deadline_checker.config.credential_store import CredentialStore, EncryptionError
from deadline_checker.models import Credentials


class TestCredentialStore:
    """Test suite for CredentialStore."""
    
    def test_generate_key(self):
        """Test key generation."""
        store = CredentialStore()
        key = store.generate_encryption_key()
        
        assert key is not None
        assert isinstance(key, bytes)
        assert len(key) > 0
    
    def test_encrypt_decrypt_round_trip(self):
        """Test that encrypting then decrypting returns original credentials."""
        store = CredentialStore()
        
        original = Credentials(
            portal_url="https://example.com",
            email="test@example.com",
            password="secret123"
        )
        
        # Encrypt
        encrypted = store.encrypt_credentials(original)
        assert isinstance(encrypted, bytes)
        assert len(encrypted) > 0
        
        # Decrypt
        decrypted = store.decrypt_credentials(encrypted)
        
        # Verify
        assert decrypted.portal_url == original.portal_url
        assert decrypted.email == original.email
        assert decrypted.password == original.password
    
    def test_store_and_load_credentials(self):
        """Test storing and loading credentials from file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = os.path.join(tmpdir, "test_creds.enc")
            store = CredentialStore()
            
            original = Credentials(
                portal_url="https://moodle.example.com",
                email="student@university.edu",
                password="MyP@ssw0rd!"
            )
            
            # Store
            store.store_credentials(original, file_path)
            
            # Verify file exists
            assert Path(file_path).exists()
            
            # Load
            loaded = store.load_credentials(file_path)
            
            # Verify
            assert loaded.portal_url == original.portal_url
            assert loaded.email == original.email
            assert loaded.password == original.password
    
    def test_file_permissions_on_unix(self):
        """Test that credential files have restrictive permissions on Unix."""
        if os.name == 'nt':  # Skip on Windows
            pytest.skip("File permission test only applicable on Unix-like systems")
        
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = os.path.join(tmpdir, "test_creds.enc")
            store = CredentialStore()
            
            credentials = Credentials(
                portal_url="https://test.com",
                email="test@test.com",
                password="test123"
            )
            
            store.store_credentials(credentials, file_path)
            
            # Check permissions (should be 0600)
            stat_info = os.stat(file_path)
            permissions = stat_info.st_mode & 0o777
            assert permissions == 0o600, f"Expected 0600, got {oct(permissions)}"
    
    def test_load_nonexistent_file_raises_error(self):
        """Test that loading from nonexistent file raises error."""
        store = CredentialStore()
        
        with pytest.raises(EncryptionError, match="not found"):
            store.load_credentials("/nonexistent/path/creds.enc")
    
    def test_decrypt_invalid_data_raises_error(self):
        """Test that decrypting invalid data raises error."""
        store = CredentialStore()
        
        with pytest.raises(EncryptionError, match="Failed to decrypt"):
            store.decrypt_credentials(b"invalid encrypted data")
    
    def test_different_keys_cannot_decrypt(self):
        """Test that credentials encrypted with one key cannot be decrypted with another."""
        # Create stores with explicitly different keys
        key1 = CredentialStore.generate_encryption_key()
        key2 = CredentialStore.generate_encryption_key()
        
        store1 = CredentialStore(key1)
        store2 = CredentialStore(key2)
        
        credentials = Credentials(
            portal_url="https://test.com",
            email="test@test.com",
            password="test123"
        )
        
        encrypted = store1.encrypt_credentials(credentials)
        
        with pytest.raises(EncryptionError):
            store2.decrypt_credentials(encrypted)
