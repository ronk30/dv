#!/usr/bin/env python3

"""Verification script to ensure output format matches original specification.

This script verifies that the refactored scanner produces output with all
expected fields and the correct structure.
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


def verify_output_format():
    """Verify the output format matches the expected structure."""
    
    print("=" * 70)
    print("DV Scanner Output Format Verification")
    print("=" * 70)
    print()
    
    tmpdir = tempfile.mkdtemp(prefix="dv_verify_")
    
    try:
        os.makedirs(os.path.join(tmpdir, "dir1", "subdir"))
        os.makedirs(os.path.join(tmpdir, "dir2"))
        
        with open(os.path.join(tmpdir, "file1.txt"), "w") as f:
            f.write("test" * 100)
        with open(os.path.join(tmpdir, "dir1", "file2.txt"), "w") as f:
            f.write("test" * 200)
        with open(os.path.join(tmpdir, "dir1", "subdir", "file3.txt"), "w") as f:
            f.write("test" * 50)
        
        print(f"Created test directory: {tmpdir}")
        print()
        
        tree, metadata = scan_directory(
            root=tmpdir,
            processes=2,
            depth=10,
            modtime=True,
            fade=True
        )
        
        print("Verifying output structure...")
        print("-" * 70)
        
        errors = []
        warnings = []
        
        print("\n1. Root-level metadata fields:")
        required_metadata = [
            'tree_depth', 'max_depth', 'scanned_dir', 'scan_time',
            'mtime_on', 'path_sep', 'drive_letter', 'fade_on',
            'oldest_dir', 'newest_dir', 'fs_total_bytes'
        ]
        
        for field in required_metadata:
            if field in tree:
                print(f"   ✓ {field}: {tree[field]}")
            else:
                errors.append(f"Missing metadata field: {field}")
                print(f"   ✗ {field}: MISSING")
        
        print("\n2. Root node structure:")
        if 'root' not in tree:
            errors.append("Missing 'root' key in tree")
            print("   ✗ root: MISSING")
        else:
            root = tree['root']
            required_root_fields = ['name', 'size', 'count', 'children']
            
            for field in required_root_fields:
                if field in root:
                    value = root[field]
                    if field == 'children':
                        value = f"<dict with {len(value)} entries>"
                    print(f"   ✓ {field}: {value}")
                else:
                    errors.append(f"Missing root field: {field}")
                    print(f"   ✗ {field}: MISSING")
            
            if tree['mtime_on'] and 'mtime' not in root:
                errors.append("modtime enabled but 'mtime' missing from root")
                print(f"   ✗ mtime: MISSING (but mtime_on=True)")
            elif 'mtime' in root:
                print(f"   ✓ mtime: {root['mtime']}")
        
        print("\n3. Tree structure validation:")
        def validate_node(node, path="root", depth=0):
            node_errors = []
            
            if not isinstance(node, dict):
                node_errors.append(f"Node at {path} is not a dict")
                return node_errors
            
            required = ['name', 'size', 'count', 'children']
            for field in required:
                if field not in node:
                    node_errors.append(f"Node at {path} missing field: {field}")
            
            if tree['mtime_on'] and 'mtime' not in node:
                node_errors.append(f"Node at {path} missing mtime field")
            
            if 'children' in node:
                for child_name, child in node['children'].items():
                    child_path = f"{path}/{child_name}"
                    node_errors.extend(validate_node(child, child_path, depth + 1))
            
            return node_errors
        
        if 'root' in tree:
            node_errors = validate_node(tree['root'])
            if node_errors:
                errors.extend(node_errors)
                print(f"   ✗ Found {len(node_errors)} node validation errors")
            else:
                print(f"   ✓ All nodes have required fields")
        
        print("\n4. Serialization validation:")
        try:
            json_str = serialize_tree(tree)
            print(f"   ✓ Tree serializes to JSON ({len(json_str)} bytes)")
            
            restored = deserialize_tree(json_str)
            if restored == tree:
                print(f"   ✓ Deserialized tree matches original")
            else:
                errors.append("Deserialized tree does not match original")
                print(f"   ✗ Deserialized tree does not match")
        except Exception as e:
            errors.append(f"Serialization error: {e}")
            print(f"   ✗ Serialization failed: {e}")
        
        print("\n5. Value validation:")
        if 'root' in tree:
            root = tree['root']
            
            if root.get('size', 0) <= 0:
                warnings.append("Root size is 0 or negative")
                print(f"   ⚠ Root size: {root['size']} (expected > 0)")
            else:
                print(f"   ✓ Root size: {root['size']} bytes")
            
            if root.get('count', 0) <= 0:
                warnings.append("Root count is 0 or negative")
                print(f"   ⚠ Root count: {root['count']} (expected > 0)")
            else:
                print(f"   ✓ Root count: {root['count']} files")
            
            if tree.get('tree_depth', 0) <= 0:
                warnings.append("Tree depth is 0 or negative")
                print(f"   ⚠ Tree depth: {tree['tree_depth']} (expected > 0)")
            else:
                print(f"   ✓ Tree depth: {tree['tree_depth']}")
        
        print("\n6. Platform-specific fields:")
        print(f"   ✓ path_sep: '{tree.get('path_sep', 'MISSING')}'")
        print(f"   ✓ drive_letter: '{tree.get('drive_letter', '')}'")
        
        print("\n7. Optional feature flags:")
        print(f"   ✓ mtime_on: {tree.get('mtime_on', False)}")
        print(f"   ✓ fade_on: {tree.get('fade_on', False)}")
        
        if tree.get('fade_on'):
            if 'oldest_dir' not in tree or 'newest_dir' not in tree:
                errors.append("fade_on is True but oldest_dir/newest_dir missing")
                print(f"   ✗ oldest_dir/newest_dir required when fade_on=True")
            else:
                print(f"   ✓ oldest_dir: {tree['oldest_dir']}")
                print(f"   ✓ newest_dir: {tree['newest_dir']}")
        
        print()
        print("=" * 70)
        print("VERIFICATION RESULTS")
        print("=" * 70)
        
        if errors:
            print(f"\n❌ FAILED with {len(errors)} error(s):")
            for error in errors:
                print(f"   - {error}")
        else:
            print("\n✅ PASSED - Output format is correct!")
        
        if warnings:
            print(f"\n⚠ {len(warnings)} warning(s):")
            for warning in warnings:
                print(f"   - {warning}")
        
        print()
        
        return len(errors) == 0
        
    finally:
        shutil.rmtree(tmpdir)


def main():
    """Run verification."""
    success = verify_output_format()
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
