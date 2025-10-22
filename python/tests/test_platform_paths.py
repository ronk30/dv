"""Unit tests for platform-specific path handling."""

import os
import sys
import unittest
from unittest.mock import patch
from core.utils import normalize_root_path


class TestWindowsPaths(unittest.TestCase):
    """Test Windows-specific path handling."""
    
    @patch('os.path.exists')
    @patch('os.path.abspath')
    def test_windows_drive_letter_extraction(self, mock_abspath, mock_exists):
        """Test extraction of Windows drive letter."""
        mock_exists.return_value = True
        mock_abspath.return_value = "\\Users\\test"
        
        with patch('core.utils.re.match') as mock_match:
            mock_match.return_value = True
            with patch('core.utils.os.path.sep', '\\'):
                root, drive = normalize_root_path("C:\\Users\\test")
        
        self.assertIn("C:", drive)
    
    @patch('os.path.exists')
    @patch('os.path.abspath')
    def test_unix_no_drive_letter(self, mock_abspath, mock_exists):
        """Test Unix paths have no drive letter."""
        mock_exists.return_value = True
        mock_abspath.return_value = "/tmp/test"
        
        root, drive = normalize_root_path("/tmp/test")
        
        self.assertEqual(drive, "")
        self.assertFalse(root.endswith(os.path.sep))


class TestRootPath(unittest.TestCase):
    """Test root path special handling."""
    
    @patch('os.path.exists')
    def test_root_path_special_case(self, mock_exists):
        """Test root path gets special treatment."""
        mock_exists.return_value = True
        
        root, drive = normalize_root_path("/")
        
        self.assertTrue("." in root)


class TestPathNormalization(unittest.TestCase):
    """Test general path normalization."""
    
    @patch('os.path.exists')
    @patch('os.path.abspath')
    def test_trailing_separator_removed(self, mock_abspath, mock_exists):
        """Test trailing path separator is removed."""
        mock_exists.return_value = True
        mock_abspath.return_value = "/tmp/test/"
        
        root, drive = normalize_root_path("/tmp/test/")
        
        self.assertFalse(root.endswith(os.path.sep))
    
    @patch('os.path.exists')
    @patch('os.path.abspath')
    def test_path_made_absolute(self, mock_abspath, mock_exists):
        """Test relative paths are made absolute."""
        mock_exists.return_value = True
        mock_abspath.return_value = "/absolute/path/to/test"
        
        root, drive = normalize_root_path("relative/path")
        
        self.assertEqual(root, "/absolute/path/to/test")


if __name__ == '__main__':
    unittest.main()
