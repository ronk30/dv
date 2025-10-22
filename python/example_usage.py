#!/usr/bin/env python3

"""Example usage of the DV scanner package.

This script demonstrates how to use the refactored scanner
programmatically instead of through the CLI.
"""

import sys
import json
from pathlib import Path

from core.scanner import scan_directory
from core.serialization import serialize_tree, deserialize_tree
from core.utils import get_random_token, get_root_based_token


def example_basic_scan():
    """Example 1: Basic directory scan."""
    print("Example 1: Basic directory scan")
    print("-" * 50)
    
    tree, metadata = scan_directory(
        root="/tmp",
        processes=2,
        depth=5,
        modtime=False
    )
    
    print(f"Scanned directory: {tree['scanned_dir']}")
    print(f"Total size: {tree['root']['size']:,} bytes")
    print(f"Total files: {tree['root']['count']:,}")
    print(f"Tree depth: {metadata.tree_depth}")
    print(f"Number of top-level directories: {len(tree['root']['children'])}")
    print()


def example_scan_with_modtime():
    """Example 2: Scan with modification time tracking."""
    print("Example 2: Scan with modification time tracking")
    print("-" * 50)
    
    tree, metadata = scan_directory(
        root="/tmp",
        processes=2,
        depth=5,
        modtime=True,
        fade=True
    )
    
    print(f"Scanned directory: {tree['scanned_dir']}")
    print(f"Total size: {tree['root']['size']:,} bytes")
    print(f"Total files: {tree['root']['count']:,}")
    print(f"Oldest modification: {metadata.oldest_dir}")
    print(f"Newest modification: {metadata.newest_dir}")
    print(f"Fade enabled: {tree['fade_on']}")
    print()


def example_serialization():
    """Example 3: Serialization and deserialization."""
    print("Example 3: Serialization and deserialization")
    print("-" * 50)
    
    tree, metadata = scan_directory(
        root="/tmp",
        processes=2,
        depth=3,
        modtime=True
    )
    
    json_str = serialize_tree(tree)
    print(f"JSON size: {len(json_str):,} bytes")
    
    restored = deserialize_tree(json_str)
    print(f"Successfully restored tree")
    print(f"Root size matches: {restored['root']['size'] == tree['root']['size']}")
    print()


def example_token_generation():
    """Example 4: Token generation for unique identifiers."""
    print("Example 4: Token generation")
    print("-" * 50)
    
    random_token = get_random_token()
    print(f"Random token: {random_token}")
    
    deterministic_token = get_root_based_token("/tmp")
    print(f"Deterministic token for /tmp: {deterministic_token}")
    
    same_token = get_root_based_token("/tmp")
    print(f"Same path generates same token: {deterministic_token == same_token}")
    print()


def example_tree_traversal():
    """Example 5: Traversing the directory tree."""
    print("Example 5: Traversing the directory tree")
    print("-" * 50)
    
    tree, metadata = scan_directory(
        root="/tmp",
        processes=2,
        depth=3,
        modtime=False
    )
    
    def print_node(node, indent=0):
        """Recursively print tree structure."""
        prefix = "  " * indent
        size_mb = node['size'] / (1024 * 1024)
        print(f"{prefix}{node['name']}: {size_mb:.2f} MB, {node['count']} files")
        
        for child_name in sorted(node['children'].keys())[:5]:
            child = node['children'][child_name]
            print_node(child, indent + 1)
        
        if len(node['children']) > 5:
            print(f"{prefix}  ... and {len(node['children']) - 5} more")
    
    print_node(tree['root'])
    print()


def example_metadata_access():
    """Example 6: Accessing scan metadata."""
    print("Example 6: Accessing scan metadata")
    print("-" * 50)
    
    tree, metadata = scan_directory(
        root="/tmp",
        processes=2,
        depth=5,
        modtime=True
    )
    
    print(f"Metadata fields:")
    for key, value in metadata.to_dict().items():
        if isinstance(value, (int, float)) and value > 1000000000:
            if key.endswith('_bytes'):
                print(f"  {key}: {value / (1024**3):.2f} GB")
            else:
                from datetime import datetime
                print(f"  {key}: {datetime.fromtimestamp(value)}")
        else:
            print(f"  {key}: {value}")
    print()
    
    print(f"Tree metadata fields:")
    metadata_keys = [k for k in tree.keys() if k != 'root']
    for key in metadata_keys:
        print(f"  {key}: {tree[key]}")
    print()


def main():
    """Run all examples."""
    print("=" * 50)
    print("DV Scanner Package - Usage Examples")
    print("=" * 50)
    print()
    
    examples = [
        example_basic_scan,
        example_scan_with_modtime,
        example_serialization,
        example_token_generation,
        example_tree_traversal,
        example_metadata_access,
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"Error in {example.__name__}: {e}")
            import traceback
            traceback.print_exc()
            print()
    
    print("=" * 50)
    print("Examples complete!")
    print("=" * 50)


if __name__ == "__main__":
    main()
