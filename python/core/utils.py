"""Utility functions for DV scanner."""

import os
import re
import sys
import string
import random
import hashlib
from typing import Tuple


def get_random_token() -> str:
    """Generate a cryptographically secure 10 character token.
    
    Each character has 62 possible values (a-z, A-Z, 0-9),
    providing a total of 62^10 possible output values.
    
    Returns:
        str: Random token string
    """
    LENGTH = 10
    ID = ""
    rand_gen = random.SystemRandom()
    for _ in range(LENGTH):
        new_char = rand_gen.choice(string.ascii_letters + string.digits)
        ID += new_char
    return ID


def get_root_based_token(root: str) -> str:
    """Generate a deterministic token based on the root path.
    
    Args:
        root: Root directory path
        
    Returns:
        str: MD5 hash of the root path
    """
    md5 = hashlib.md5()
    md5.update(root.encode("utf-8"))
    return md5.hexdigest()


def normalize_root_path(directory: str) -> Tuple[str, str]:
    """Normalize root path and extract drive letter if on Windows.
    
    Args:
        directory: Directory path to normalize
        
    Returns:
        Tuple of (normalized_root, drive_letter)
        
    Raises:
        SystemExit: If the directory does not exist
    """
    root = directory
    drive_letter = ""
    
    if re.match(r"[A-Z]:\\", root):
        split_root = root.split("\\", 1)
        drive_letter = split_root[0]
        root = "\\" + split_root[1]
    
    if root == os.path.sep:
        root = "{0}.{0}".format(os.path.sep)
    else:
        root = os.path.abspath(root)
    
    if root.endswith(os.path.sep):
        root = root[:-1]
    
    if not os.path.exists(drive_letter + root):
        sys.exit("{} does not exist".format(drive_letter + root))
    
    return root, drive_letter


def get_root_dir(root: str) -> str:
    """Get the root directory for path normalization.
    
    Args:
        root: Root path
        
    Returns:
        str: Root directory path
    """
    if root.count(os.path.sep) < 2:
        return root
    else:
        return os.path.dirname(root)


def get_root_count(root: str) -> str:
    """Get the root count segment for path normalization.
    
    Args:
        root: Root path
        
    Returns:
        str: Root count segment
    """
    part_count = root.count(os.path.sep)
    root_segment = os.path.sep + "root"
    if part_count >= 2:
        return root_segment
    else:
        return root_segment + root
