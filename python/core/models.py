"""Data models and structures for DV scanner."""

import os
import time
from typing import Dict, Any, Optional


class DotDict(dict):
    """DotDict wraps the default dictionary to provide dot operator access
    (dict.foo instead of dict["foo"])
    """
    def __getattr__(self, attr):
        return self.get(attr)
    __setattr__ = dict.__setitem__


class TreeNode:
    """Represents a node in the directory tree structure."""
    
    def __init__(self, name: str, include_modtime: bool = False):
        self.name = name
        self.size = 0
        self.count = 0
        self.children = {}
        if include_modtime:
            self.mtime = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert node to dictionary representation."""
        result = {
            "name": self.name,
            "size": self.size,
            "count": self.count,
            "children": {}
        }
        if hasattr(self, 'mtime'):
            result["mtime"] = self.mtime
        
        for key, child in self.children.items():
            if isinstance(child, TreeNode):
                result["children"][key] = child.to_dict()
            else:
                result["children"][key] = child
        
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TreeNode':
        """Create node from dictionary representation."""
        include_modtime = 'mtime' in data
        node = cls(data['name'], include_modtime=include_modtime)
        node.size = data.get('size', 0)
        node.count = data.get('count', 0)
        if include_modtime:
            node.mtime = data.get('mtime', 0)
        
        for key, child_data in data.get('children', {}).items():
            if isinstance(child_data, dict):
                node.children[key] = cls.from_dict(child_data)
            else:
                node.children[key] = child_data
        
        return node


class ScanConfig:
    """Configuration for directory scanning."""
    
    def __init__(
        self,
        root: str,
        processes: int = 5,
        depth: int = 10,
        modtime: bool = False,
        fade: bool = False,
        drive_letter: str = ""
    ):
        self.root = root
        self.processes = processes
        self.depth = depth
        self.modtime = modtime
        self.fade = fade
        self.drive_letter = drive_letter
        
        if self.fade:
            self.modtime = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            'root': self.root,
            'processes': self.processes,
            'depth': self.depth,
            'modtime': self.modtime,
            'fade': self.fade,
            'drive_letter': self.drive_letter
        }


class ScanMetadata:
    """Metadata collected during directory scan."""
    
    def __init__(self):
        self.tree_depth = 0
        self.oldest_dir = time.time()
        self.newest_dir = 0
        self.scan_time = 0
        self.fs_total_bytes = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary."""
        return {
            'tree_depth': self.tree_depth,
            'oldest_dir': self.oldest_dir,
            'newest_dir': self.newest_dir,
            'scan_time': self.scan_time,
            'fs_total_bytes': self.fs_total_bytes
        }
