"""Unit tests for data models."""

import unittest
from core.models import DotDict, TreeNode, ScanConfig, ScanMetadata


class TestDotDict(unittest.TestCase):
    """Test DotDict functionality."""
    
    def test_dot_access(self):
        """Test dot notation access."""
        d = DotDict({"foo": "bar", "baz": 123})
        self.assertEqual(d.foo, "bar")
        self.assertEqual(d.baz, 123)
    
    def test_set_attr(self):
        """Test setting attributes."""
        d = DotDict()
        d.key = "value"
        self.assertEqual(d["key"], "value")


class TestTreeNode(unittest.TestCase):
    """Test TreeNode functionality."""
    
    def test_basic_node(self):
        """Test basic node creation."""
        node = TreeNode("test")
        self.assertEqual(node.name, "test")
        self.assertEqual(node.size, 0)
        self.assertEqual(node.count, 0)
        self.assertEqual(node.children, {})
    
    def test_node_with_modtime(self):
        """Test node with modtime."""
        node = TreeNode("test", include_modtime=True)
        self.assertTrue(hasattr(node, 'mtime'))
        self.assertEqual(node.mtime, 0)
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        node = TreeNode("root", include_modtime=True)
        node.size = 1000
        node.count = 10
        node.mtime = 1234567890
        
        child = TreeNode("child", include_modtime=True)
        child.size = 500
        child.count = 5
        node.children["child"] = child
        
        data = node.to_dict()
        self.assertEqual(data["name"], "root")
        self.assertEqual(data["size"], 1000)
        self.assertEqual(data["count"], 10)
        self.assertEqual(data["mtime"], 1234567890)
        self.assertIn("child", data["children"])
        self.assertEqual(data["children"]["child"]["size"], 500)
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        data = {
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
        }
        
        node = TreeNode.from_dict(data)
        self.assertEqual(node.name, "root")
        self.assertEqual(node.size, 1000)
        self.assertEqual(node.count, 10)
        self.assertEqual(node.mtime, 1234567890)
        self.assertIn("child", node.children)


class TestScanConfig(unittest.TestCase):
    """Test ScanConfig functionality."""
    
    def test_basic_config(self):
        """Test basic configuration."""
        config = ScanConfig("/tmp")
        self.assertEqual(config.root, "/tmp")
        self.assertEqual(config.processes, 5)
        self.assertEqual(config.depth, 10)
        self.assertFalse(config.modtime)
        self.assertFalse(config.fade)
    
    def test_fade_enables_modtime(self):
        """Test that fade flag enables modtime."""
        config = ScanConfig("/tmp", fade=True)
        self.assertTrue(config.modtime)
        self.assertTrue(config.fade)
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        config = ScanConfig("/tmp", processes=10, depth=5)
        data = config.to_dict()
        self.assertEqual(data["root"], "/tmp")
        self.assertEqual(data["processes"], 10)
        self.assertEqual(data["depth"], 5)


class TestScanMetadata(unittest.TestCase):
    """Test ScanMetadata functionality."""
    
    def test_initial_values(self):
        """Test initial metadata values."""
        metadata = ScanMetadata()
        self.assertEqual(metadata.tree_depth, 0)
        self.assertGreater(metadata.oldest_dir, 0)
        self.assertEqual(metadata.newest_dir, 0)
        self.assertEqual(metadata.scan_time, 0)
        self.assertEqual(metadata.fs_total_bytes, 0)
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        metadata = ScanMetadata()
        metadata.tree_depth = 5
        metadata.scan_time = 1234567890
        data = metadata.to_dict()
        self.assertEqual(data["tree_depth"], 5)
        self.assertEqual(data["scan_time"], 1234567890)


if __name__ == '__main__':
    unittest.main()
