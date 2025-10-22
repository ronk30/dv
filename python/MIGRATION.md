# Migration Guide

This document describes the refactoring of the DV scanner from a single-file script to a reusable Python package.

## What Changed?

### Package Structure

The original single file (`dv.py` - 377 lines) has been refactored into a modular package structure:

```
python/
├── __init__.py              # Package root with public API
├── dv.py                    # Preserved CLI entry point (128 lines)
├── core/                    # Core functionality package
│   ├── __init__.py
│   ├── models.py            # Data structures (116 lines)
│   ├── scanner.py           # Scanning logic (272 lines)
│   ├── utils.py             # Utility functions (108 lines)
│   ├── serialization.py     # I/O operations (90 lines)
│   └── server.py            # HTTP server (38 lines)
└── tests/                   # Test suite
    ├── test_models.py       # 124 lines
    ├── test_utils.py        # 95 lines
    ├── test_serialization.py # 97 lines
    ├── test_platform_paths.py # 79 lines
    └── smoke_test.py        # 370 lines
```

### Backward Compatibility

**100% backward compatible** - The original CLI interface is preserved:

```bash
# All original commands work exactly as before
python3 dv.py /path/to/scan -d 10 -p 5 -m -f
python3 dv.py /path/to/scan -s /output/path
python3 dv.py /path/to/scan -sh /output/path --port 8000
```

The output JSON format is **exactly the same** - all metadata fields and tree structure are preserved.

### What's New?

1. **Clean Programmatic API**
   - Use the scanner as a Python library
   - No need to run as a subprocess
   - Direct access to tree and metadata objects

2. **Modular Design**
   - Separated concerns (scanning, serialization, server, utils)
   - Easier to test and maintain
   - Clear data models

3. **Comprehensive Tests**
   - 34 unit tests covering all modules
   - 5 integration smoke tests
   - Platform-specific path handling tests

4. **Better Documentation**
   - Module docstrings
   - Type hints (where Python 3 standard library allows)
   - Usage examples

## Migration Examples

### If you were calling dv.py as a subprocess:

**Before:**
```python
import subprocess
subprocess.run([
    'python3', 'dv.py', '/path/to/scan',
    '-d', '10', '-p', '5', '-m'
])
```

**After (Option 1 - Still works!):**
```python
import subprocess
subprocess.run([
    'python3', 'dv.py', '/path/to/scan',
    '-d', '10', '-p', '5', '-m'
])
```

**After (Option 2 - Better!):**
```python
from core.scanner import scan_directory
from core.serialization import serialize_tree

tree, metadata = scan_directory(
    root='/path/to/scan',
    processes=5,
    depth=10,
    modtime=True
)

json_data = serialize_tree(tree)
```

### If you were importing functions from dv.py:

**Before:**
```python
from dv import getRandomToken, scanDir
# This would have been problematic due to global state
```

**After:**
```python
from core.utils import get_random_token
from core.scanner import DirectoryScanner
from core.models import ScanConfig

# Clean, stateless functions
token = get_random_token()

# Or use the scanner class
config = ScanConfig(root='/path', processes=5, depth=10)
scanner = DirectoryScanner(config)
tree, metadata = scanner.scan()
```

### If you were parsing dv.py output:

**Before:**
```python
import json
import gzip

with gzip.open('scan.json', 'rb') as f:
    data = json.loads(f.read())
    
size = data['root']['size']
count = data['root']['count']
```

**After (Still works exactly the same!):**
```python
import json
import gzip

with gzip.open('scan.json', 'rb') as f:
    data = json.loads(f.read())
    
size = data['root']['size']
count = data['root']['count']
```

## API Reference

### High-Level API

```python
from core.scanner import scan_directory

tree, metadata = scan_directory(
    root='/path/to/scan',      # Required: path to scan
    processes=5,                # Optional: number of worker processes
    depth=10,                   # Optional: max tree depth
    modtime=False,              # Optional: track modification times
    fade=False                  # Optional: enable fade effect (implies modtime)
)
```

### Low-Level API

```python
from core.models import ScanConfig
from core.scanner import DirectoryScanner

config = ScanConfig(
    root='/path/to/scan',
    processes=5,
    depth=10,
    modtime=True,
    fade=False,
    drive_letter=''  # For Windows
)

scanner = DirectoryScanner(config)
tree, metadata = scanner.scan()
```

### Serialization

```python
from core.serialization import (
    serialize_tree,
    deserialize_tree,
    write_scan_output
)

# Convert to JSON
json_str = serialize_tree(tree)

# Parse from JSON
tree = deserialize_tree(json_str)

# Write complete output with web files
output_path = write_scan_output(
    run_id='unique_id',
    data=json_str,
    output_dir='/output/path',
    www_location='/path/to/www'
)
```

### Utilities

```python
from core.utils import (
    get_random_token,
    get_root_based_token,
    normalize_root_path
)

# Generate random token
token = get_random_token()  # Returns 10-char string

# Generate deterministic token
token = get_root_based_token('/path')  # Returns MD5 hash

# Normalize path (handles Windows drive letters)
root, drive_letter = normalize_root_path('/path/to/scan')
```

## Key Improvements

### 1. No Global State

**Before:** Functions relied on global `args` and `collection_vars`
```python
def scaffoldDir(path, scaffold, depth=1):
    if args.drive_letter:  # Global reference
        path = path.replace(args.drive_letter, "", 1)
```

**After:** Functions take explicit parameters
```python
def _scaffold_directory_tree(self, path: str, scaffold: Dict, depth: int = 1):
    if self.config.drive_letter:  # Instance attribute
        path = path.replace(self.config.drive_letter, "", 1)
```

### 2. Testable Components

**Before:** Hard to test individual functions
```python
# scanDir depended on global queue objects
def scanDir(in_queue, out_queue, drive_letter):
    # Complex logic intertwined with I/O
```

**After:** Clean separation of concerns
```python
# Worker function for multiprocessing
def scan_directory_worker(in_queue, out_queue, drive_letter: str):
    # Pure function - easy to test

# Scanner class with dependency injection
class DirectoryScanner:
    def __init__(self, config: ScanConfig):
        self.config = config
```

### 3. Data Models

**Before:** Dictionary manipulation
```python
new_node = {"name": base_path, "size": 0, "count": 0, "children": {}}
if(args.modtime):
    new_node["mtime"] = 0
```

**After:** Proper data classes
```python
class TreeNode:
    def __init__(self, name: str, include_modtime: bool = False):
        self.name = name
        self.size = 0
        self.count = 0
        self.children = {}
        if include_modtime:
            self.mtime = 0
    
    def to_dict(self) -> Dict[str, Any]:
        # Conversion logic
```

## Output Format Verification

The refactored scanner produces **exactly the same output format**:

```json
{
  "root": {
    "name": "root",
    "size": 1234567890,
    "count": 12345,
    "mtime": 1609459200,
    "children": { ... }
  },
  "tree_depth": 8,
  "max_depth": 10,
  "scanned_dir": "/path/to/scan",
  "scan_time": 1609459200,
  "mtime_on": true,
  "path_sep": "/",
  "drive_letter": "",
  "fade_on": false,
  "oldest_dir": 1609459100,
  "newest_dir": 1609459200,
  "fs_total_bytes": 1000000000000
}
```

All field names, types, and semantics are preserved.

## Testing

### Run Unit Tests
```bash
cd python
python3 -m unittest discover -s tests -p "test_*.py" -v
```

### Run Smoke Tests
```bash
cd python
python3 tests/smoke_test.py
```

### Run Example Usage
```bash
cd python
python3 example_usage.py
```

## Questions?

See `README.md` for detailed usage documentation and examples.
