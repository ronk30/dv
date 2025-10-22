"""Unit tests for utility functions."""

import os
import unittest
import tempfile
from core.utils import (
    get_random_token,
    get_root_based_token,
    normalize_root_path,
    get_root_dir,
    get_root_count
)


class TestTokenGeneration(unittest.TestCase):
    """Test token generation functions."""
    
    def test_random_token_length(self):
        """Test random token has correct length."""
        token = get_random_token()
        self.assertEqual(len(token), 10)
    
    def test_random_token_uniqueness(self):
        """Test random tokens are unique."""
        tokens = [get_random_token() for _ in range(100)]
        self.assertEqual(len(tokens), len(set(tokens)))
    
    def test_random_token_charset(self):
        """Test random token uses correct character set."""
        token = get_random_token()
        self.assertTrue(token.isalnum())
    
    def test_root_based_token(self):
        """Test deterministic token generation."""
        token1 = get_root_based_token("/tmp")
        token2 = get_root_based_token("/tmp")
        self.assertEqual(token1, token2)
        self.assertEqual(len(token1), 32)
    
    def test_root_based_token_different_paths(self):
        """Test different paths produce different tokens."""
        token1 = get_root_based_token("/tmp")
        token2 = get_root_based_token("/var")
        self.assertNotEqual(token1, token2)


class TestPathNormalization(unittest.TestCase):
    """Test path normalization functions."""
    
    def test_normalize_existing_path(self):
        """Test normalization of existing path."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root, drive = normalize_root_path(tmpdir)
            self.assertTrue(os.path.isabs(root))
            self.assertFalse(root.endswith(os.path.sep))
    
    def test_normalize_nonexistent_path(self):
        """Test normalization of non-existent path."""
        with self.assertRaises(SystemExit):
            normalize_root_path("/nonexistent/path/that/does/not/exist")
    
    def test_get_root_dir_shallow(self):
        """Test get_root_dir for shallow paths."""
        root = get_root_dir("/")
        self.assertEqual(root, "/")
        
        root = get_root_dir("/tmp")
        self.assertEqual(root, "/tmp")
    
    def test_get_root_dir_deep(self):
        """Test get_root_dir for deep paths."""
        root = get_root_dir("/var/log/nginx")
        self.assertEqual(root, "/var/log")
    
    def test_get_root_count_shallow(self):
        """Test get_root_count for shallow paths."""
        count = get_root_count("/")
        self.assertTrue(count.startswith("/root"))
        
        count = get_root_count("/tmp")
        self.assertEqual(count, "/root/tmp")
    
    def test_get_root_count_deep(self):
        """Test get_root_count for deep paths."""
        count = get_root_count("/var/log/nginx")
        self.assertEqual(count, "/root")


if __name__ == '__main__':
    unittest.main()
