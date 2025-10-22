"""Unit tests for serialization functions."""

import os
import json
import gzip
import tempfile
import unittest
from core.serialization import (
    serialize_tree,
    deserialize_tree,
    write_gzipped_json,
    write_scan_file,
    write_scan_output
)


class TestSerialization(unittest.TestCase):
    """Test serialization and deserialization."""
    
    def test_serialize_tree(self):
        """Test tree serialization."""
        tree = {
            "root": {
                "name": "root",
                "size": 1000,
                "count": 10,
                "children": {}
            }
        }
        json_str = serialize_tree(tree)
        self.assertIsInstance(json_str, str)
        self.assertIn("root", json_str)
    
    def test_deserialize_tree(self):
        """Test tree deserialization."""
        json_str = '{"root": {"name": "root", "size": 1000, "count": 10, "children": {}}}'
        tree = deserialize_tree(json_str)
        self.assertIn("root", tree)
        self.assertEqual(tree["root"]["size"], 1000)
    
    def test_round_trip(self):
        """Test serialization round trip."""
        tree = {
            "root": {
                "name": "root",
                "size": 1000,
                "count": 10,
                "mtime": 1234567890,
                "children": {
                    "child": {
                        "name": "child",
                        "size": 500,
                        "count": 5,
                        "mtime": 1234567890,
                        "children": {}
                    }
                }
            },
            "max_depth": 10,
            "tree_depth": 2
        }
        json_str = serialize_tree(tree)
        restored = deserialize_tree(json_str)
        self.assertEqual(tree, restored)
    
    def test_write_gzipped_json(self):
        """Test writing gzipped JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = os.path.join(tmpdir, "test.json")
            data = '{"test": "data"}'
            write_gzipped_json(data, file_path)
            
            self.assertTrue(os.path.exists(file_path))
            
            with gzip.open(file_path, "rb") as f:
                content = f.read().decode("utf-8")
                self.assertEqual(content, data)
    
    def test_write_scan_file_with_token(self):
        """Test writing scan file with token filename."""
        with tempfile.TemporaryDirectory() as tmpdir:
            data = '{"test": "data"}'
            write_scan_file("abc123", data, tmpdir, use_token_filename=True)
            
            expected_file = os.path.join(tmpdir, "dv_abc123.json")
            self.assertTrue(os.path.exists(expected_file))
    
    def test_write_scan_file_without_token(self):
        """Test writing scan file without token filename."""
        with tempfile.TemporaryDirectory() as tmpdir:
            data = '{"test": "data"}'
            write_scan_file("abc123", data, tmpdir, use_token_filename=False)
            
            expected_file = os.path.join(tmpdir, "scan.json")
            self.assertTrue(os.path.exists(expected_file))
    
    def test_write_scan_output(self):
        """Test writing complete scan output."""
        with tempfile.TemporaryDirectory() as tmpdir:
            www_dir = os.path.join(tmpdir, "www")
            os.makedirs(www_dir)
            
            with open(os.path.join(www_dir, "index.html"), "w") as f:
                f.write("<html></html>")
            
            output_dir = os.path.join(tmpdir, "output")
            os.makedirs(output_dir)
            
            data = '{"test": "data"}'
            result_path = write_scan_output("abc123", data, output_dir, www_dir)
            
            self.assertTrue(os.path.exists(result_path))
            self.assertTrue(os.path.exists(os.path.join(result_path, "scan.json")))
            self.assertTrue(os.path.exists(os.path.join(result_path, "index.html")))


if __name__ == '__main__':
    unittest.main()
