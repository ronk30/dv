# DV Scanner - Python Package

A refactored Python package for scanning directories and generating visualization data.

## Package Structure

```
python/
├── __init__.py              # Package root
├── dv.py                    # Legacy CLI entry point (backward compatible)
├── icon.ico                 # Icon resource
├── core/                    # Core package modules
│   ├── __init__.py
│   ├── models.py            # Data structures (DotDict, TreeNode, ScanConfig, ScanMetadata)
│   ├── scanner.py           # Directory scanning with multiprocessing
│   ├── utils.py             # Utility functions (token generation, path normalization)
│   ├── serialization.py     # JSON serialization/deserialization
│   └── server.py            # HTTP server for hosting results
└── tests/                   # Test suite
    ├── __init__.py
    ├── test_models.py       # Unit tests for models
    ├── test_utils.py        # Unit tests for utilities
    ├── test_serialization.py # Unit tests for serialization
    └── smoke_test.py        # Integration smoke tests
```

## Usage

### Command-Line Interface (Legacy)

The original `dv.py` CLI is preserved for backward compatibility:

```bash
# Basic scan
python3 dv.py /path/to/directory

# Scan with options
python3 dv.py /path/to/directory -d 10 -p 5 -m -f

# Save output to directory
python3 dv.py /path/to/directory -s /output/path

# Save and host with web server
python3 dv.py /path/to/directory -sh /output/path --port 8000
```

Options:
- `-p, --processes`: Number of worker processes (default: 5)
- `-d, --depth`: Maximum tree depth to scan (default: 10)
- `-m, --modtime`: Track modification times
- `-f, --fade`: Enable fade effect for old files (implies -m)
- `-u, --unique`: Generate unique URL instead of overwriting
- `-s, --save`: Save output to directory
- `-sh, --save-and-host`: Save and start web server
- `--port`: Web server port (default: 8000)

### Programmatic API

The refactored package provides a clean API for integration:

```python
from core.scanner import scan_directory
from core.serialization import serialize_tree, write_scan_output

# Scan a directory
tree, metadata = scan_directory(
    root="/path/to/directory",
    processes=5,
    depth=10,
    modtime=True,
    fade=False
)

# Access results
print(f"Total size: {tree['root']['size']} bytes")
print(f"Total files: {tree['root']['count']}")
print(f"Tree depth: {metadata.tree_depth}")
print(f"Filesystem total: {metadata.fs_total_bytes}")

# Serialize to JSON
json_data = serialize_tree(tree)

# Write complete output with web files
output_path = write_scan_output(
    run_id="my_scan",
    data=json_data,
    output_dir="/output/path",
    www_location="/path/to/www"
)
```

### Advanced Usage with Scanner Class

```python
from core.models import ScanConfig
from core.scanner import DirectoryScanner
from core.utils import normalize_root_path

# Create configuration
root, drive_letter = normalize_root_path("/path/to/directory")
config = ScanConfig(
    root=root,
    processes=5,
    depth=10,
    modtime=True,
    fade=False,
    drive_letter=drive_letter
)

# Create and run scanner
scanner = DirectoryScanner(config)
tree, metadata = scanner.scan()
```

## Output Format

The scanner produces a JSON structure with the following format:

```json
{
  "root": {
    "name": "root",
    "size": 1234567890,
    "count": 12345,
    "mtime": 1609459200,
    "children": {
      "subdir": {
        "name": "subdir",
        "size": 123456,
        "count": 123,
        "mtime": 1609459200,
        "children": {}
      }
    }
  },
  "tree_depth": 8,
  "max_depth": 10,
  "scanned_dir": "/path/to/directory",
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

## Features Preserved

The refactored package maintains all original functionality:

- **Multiprocessing**: Parallel directory scanning with configurable worker count
- **Depth limiting**: Control how deep to scan the directory tree
- **Modification time tracking**: Optional tracking of most recent file modifications
- **Fade effect**: Age-based visualization fading for old directories
- **Pruning**: Automatic removal of negligible nodes
- **Platform support**: Cross-platform with Windows drive letter support
- **Gzip compression**: Automatic compression of output JSON
- **Web hosting**: Built-in HTTP server for viewing results

## Testing

Run unit tests:
```bash
cd python
python3 -m unittest discover -s tests -p "test_*.py" -v
```

Run smoke tests:
```bash
cd python
python3 tests/smoke_test.py
```

## Metadata

All scans include comprehensive metadata:
- `tree_depth`: Actual depth of scanned tree
- `max_depth`: Maximum depth limit applied
- `scanned_dir`: Root directory that was scanned
- `scan_time`: Unix timestamp of scan
- `mtime_on`: Whether modification times were tracked
- `fade_on`: Whether fade effect is enabled
- `oldest_dir`: Oldest modification time found (if mtime enabled)
- `newest_dir`: Newest modification time found (if mtime enabled)
- `fs_total_bytes`: Total filesystem capacity
- `path_sep`: OS path separator used
- `drive_letter`: Windows drive letter (if applicable)
