"""Serialization and deserialization functions for scan data."""

import os
import json
import gzip
import shutil
from typing import Dict, Any, Optional


def serialize_tree(tree: Dict[str, Any]) -> str:
    """Serialize tree to JSON string.
    
    Args:
        tree: Tree dictionary to serialize
        
    Returns:
        str: JSON string representation
    """
    return json.dumps(tree)


def deserialize_tree(json_str: str) -> Dict[str, Any]:
    """Deserialize JSON string to tree dictionary.
    
    Args:
        json_str: JSON string to deserialize
        
    Returns:
        Dict: Tree dictionary
    """
    return json.loads(json_str)


def write_gzipped_json(data: str, file_path: str):
    """Write data as gzipped JSON file.
    
    Args:
        data: JSON string data to write
        file_path: Path to write file to
    """
    with gzip.open(file_path, "wb") as fi:
        fi.write(bytes(data, encoding="utf-8"))


def write_scan_file(
    run_id: str,
    data: str,
    file_root: str = "/data/tmp/dv",
    use_token_filename: bool = True
):
    """Write scan data to gzipped JSON file.
    
    Args:
        run_id: Unique identifier for this scan
        data: JSON string data
        file_root: Root directory to write to
        use_token_filename: If True, use dv_{run_id}.json, else scan.json
    """
    if use_token_filename:
        file_name = "dv_{}.json".format(run_id)
    else:
        file_name = "scan.json"
    
    write_path = os.path.join(file_root, file_name)
    write_gzipped_json(data, write_path)


def write_scan_output(
    run_id: str,
    data: str,
    output_dir: str,
    www_location: str,
    create_subdirectory: bool = True
):
    """Write complete scan output including web files.
    
    Args:
        run_id: Unique identifier for this scan
        data: JSON string data
        output_dir: Directory to write output to
        www_location: Location of www directory to copy
        create_subdirectory: If True, create dv_{run_id} subdirectory
        
    Returns:
        str: Path to output directory
    """
    if create_subdirectory:
        dir_path = os.path.join(output_dir, "dv_" + run_id)
    else:
        dir_path = output_dir
    
    if os.path.exists(dir_path):
        shutil.rmtree(dir_path)
    
    shutil.copytree(www_location, dir_path)
    
    scan_path = os.path.join(dir_path, "scan.json")
    write_gzipped_json(data, scan_path)
    
    return dir_path
