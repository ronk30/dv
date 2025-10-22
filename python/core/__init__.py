"""DV Core - Directory Visualization Scanner Core Package

This package provides the core functionality for scanning directories
and generating visualization data.
"""

from .models import DotDict, TreeNode, ScanConfig, ScanMetadata
from .scanner import DirectoryScanner
from .utils import get_random_token, get_root_based_token, normalize_root_path
from .serialization import serialize_tree, deserialize_tree, write_scan_output

__all__ = [
    'DotDict',
    'TreeNode',
    'ScanConfig',
    'ScanMetadata',
    'DirectoryScanner',
    'get_random_token',
    'get_root_based_token',
    'normalize_root_path',
    'serialize_tree',
    'deserialize_tree',
    'write_scan_output',
]

__version__ = '1.0.0'
