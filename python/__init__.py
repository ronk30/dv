"""DV - Directory Visualization Scanner

A Python package for scanning directories and generating visualization data.
"""

from .core import (
    DotDict,
    TreeNode,
    ScanConfig,
    ScanMetadata,
    DirectoryScanner,
    get_random_token,
    get_root_based_token,
    normalize_root_path,
    serialize_tree,
    deserialize_tree,
    write_scan_output,
)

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
