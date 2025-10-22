#!/usr/bin/env python3

"""Smoke test to verify refactored scanner matches expected output format.

This script creates a temporary directory structure, scans it with the
refactored scanner, and verifies the output format matches expectations.
"""

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from core.scanner import scan_directory
from core.serialization import serialize_tree, deserialize_tree


def create_test_directory():
    """Create a test directory structure."""
    tmpdir = tempfile.mkdtemp(prefix="dv_smoke_test_")
    
    os.makedirs(os.path.join(tmpdir, "dir1", "subdir1"))
    os.makedirs(os.path.join(tmpdir, "dir1", "subdir2"))
    os.makedirs(os.path.join(tmpdir, "dir2"))
    os.makedirs(os.path.join(tmpdir, "dir3", "deep", "nested"))
    
    with open(os.path.join(tmpdir, "file1.txt"), "w") as f:
        f.write("test content 1" * 100)
    
    with open(os.path.join(tmpdir, "dir1", "file2.txt"), "w") as f:
        f.write("test content 2" * 200)
    
    with open(os.path.join(tmpdir, "dir1", "subdir1", "file3.txt"), "w") as f:
        f.write("test content 3" * 50)
    
    with open(os.path.join(tmpdir, "dir2", "file4.txt"), "w") as f:
        f.write("test content 4" * 150)
    
    with open(os.path.join(tmpdir, "dir3", "deep", "nested", "file5.txt"), "w") as f:
        f.write("test content 5" * 75)
    
    return tmpdir


def verify_tree_structure(tree):
    """Verify the tree has expected structure and fields."""
    errors = []
    
    if "root" not in tree:
        errors.append("Missing 'root' key")
        return errors
    
    root = tree["root"]
    required_fields = ["name", "size", "count", "children"]
    for field in required_fields:
        if field not in root:
            errors.append(f"Missing required field '{field}' in root")
    
    if root["size"] <= 0:
        errors.append(f"Expected positive size, got {root['size']}")
    
    if root["count"] <= 0:
        errors.append(f"Expected positive count, got {root['count']}")
    
    required_metadata = [
        "tree_depth", "max_depth", "scanned_dir", "scan_time",
        "mtime_on", "path_sep", "drive_letter", "fade_on",
        "fs_total_bytes"
    ]
    for field in required_metadata:
        if field not in tree:
            errors.append(f"Missing metadata field '{field}'")
    
    return errors


def verify_node_structure(node, path="root"):
    """Recursively verify node structure."""
    errors = []
    
    required_fields = ["name", "size", "count", "children"]
    for field in required_fields:
        if field not in node:
            errors.append(f"Missing field '{field}' in node at {path}")
    
    if not isinstance(node["children"], dict):
        errors.append(f"Children field is not dict at {path}")
    
    for child_name, child in node["children"].items():
        child_path = f"{path}/{child_name}"
        errors.extend(verify_node_structure(child, child_path))
    
    return errors


def verify_modtime_fields(tree):
    """Verify modtime fields are present when enabled."""
    errors = []
    
    if not tree.get("mtime_on"):
        return errors
    
    def check_node(node, path="root"):
        node_errors = []
        if "mtime" not in node:
            node_errors.append(f"Missing 'mtime' field in node at {path}")
        
        for child_name, child in node["children"].items():
            child_path = f"{path}/{child_name}"
            node_errors.extend(check_node(child, child_path))
        
        return node_errors
    
    errors.extend(check_node(tree["root"]))
    
    if tree.get("fade_on"):
        if "oldest_dir" not in tree:
            errors.append("Missing 'oldest_dir' metadata with fade enabled")
        if "newest_dir" not in tree:
            errors.append("Missing 'newest_dir' metadata with fade enabled")
    
    return errors


def test_basic_scan():
    """Test basic directory scan."""
    print("Test 1: Basic scan without modtime...")
    tmpdir = create_test_directory()
    
    try:
        tree, metadata = scan_directory(tmpdir, processes=2, depth=10, modtime=False)
        
        errors = verify_tree_structure(tree)
        errors.extend(verify_node_structure(tree["root"]))
        
        if errors:
            print("  FAILED:")
            for error in errors:
                print(f"    - {error}")
            return False
        
        print("  PASSED")
        return True
    finally:
        shutil.rmtree(tmpdir)


def test_scan_with_modtime():
    """Test scan with modification time tracking."""
    print("Test 2: Scan with modtime enabled...")
    tmpdir = create_test_directory()
    
    try:
        tree, metadata = scan_directory(tmpdir, processes=2, depth=10, modtime=True)
        
        errors = verify_tree_structure(tree)
        errors.extend(verify_node_structure(tree["root"]))
        errors.extend(verify_modtime_fields(tree))
        
        if errors:
            print("  FAILED:")
            for error in errors:
                print(f"    - {error}")
            return False
        
        print("  PASSED")
        return True
    finally:
        shutil.rmtree(tmpdir)


def test_scan_with_fade():
    """Test scan with fade effect."""
    print("Test 3: Scan with fade enabled...")
    tmpdir = create_test_directory()
    
    try:
        tree, metadata = scan_directory(tmpdir, processes=2, depth=10, fade=True)
        
        errors = verify_tree_structure(tree)
        errors.extend(verify_node_structure(tree["root"]))
        errors.extend(verify_modtime_fields(tree))
        
        if not tree.get("fade_on"):
            errors.append("fade_on flag not set in tree")
        
        if errors:
            print("  FAILED:")
            for error in errors:
                print(f"    - {error}")
            return False
        
        print("  PASSED")
        return True
    finally:
        shutil.rmtree(tmpdir)


def test_serialization_round_trip():
    """Test serialization and deserialization."""
    print("Test 4: Serialization round trip...")
    tmpdir = create_test_directory()
    
    try:
        tree, metadata = scan_directory(tmpdir, processes=2, depth=10, modtime=True)
        
        json_str = serialize_tree(tree)
        restored_tree = deserialize_tree(json_str)
        
        errors = []
        if tree != restored_tree:
            errors.append("Restored tree does not match original")
        
        errors.extend(verify_tree_structure(restored_tree))
        errors.extend(verify_node_structure(restored_tree["root"]))
        
        if errors:
            print("  FAILED:")
            for error in errors:
                print(f"    - {error}")
            return False
        
        print("  PASSED")
        return True
    finally:
        shutil.rmtree(tmpdir)


def test_depth_limit():
    """Test depth limiting."""
    print("Test 5: Depth limit enforcement...")
    tmpdir = create_test_directory()
    
    try:
        tree, metadata = scan_directory(tmpdir, processes=2, depth=2, modtime=False)
        
        errors = []
        if tree.get("max_depth") != 2:
            errors.append(f"Expected max_depth=2, got {tree.get('max_depth')}")
        
        def check_depth(node, current_depth=0, path="root"):
            depth_errors = []
            if current_depth > 2 and node["children"]:
                depth_errors.append(f"Found children beyond depth 2 at {path}")
            
            for child_name, child in node["children"].items():
                child_path = f"{path}/{child_name}"
                depth_errors.extend(check_depth(child, current_depth + 1, child_path))
            
            return depth_errors
        
        errors.extend(check_depth(tree["root"]))
        
        if errors:
            print("  FAILED:")
            for error in errors:
                print(f"    - {error}")
            return False
        
        print("  PASSED")
        return True
    finally:
        shutil.rmtree(tmpdir)


def main():
    """Run all smoke tests."""
    print("=" * 60)
    print("DV Scanner Smoke Tests")
    print("=" * 60)
    print()
    
    tests = [
        test_basic_scan,
        test_scan_with_modtime,
        test_scan_with_fade,
        test_serialization_round_trip,
        test_depth_limit
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
        print()
    
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
