"""Directory scanning logic with multiprocessing support."""

import os
import time
import math
import shutil
import multiprocessing
from typing import Dict, List, Any, Tuple, Optional

from .models import ScanConfig, ScanMetadata, TreeNode
from .utils import get_root_dir, get_root_count


def scan_directory_worker(in_queue, out_queue, drive_letter: str):
    """Worker process for scanning directories.
    
    Args:
        in_queue: Input queue containing paths to scan
        out_queue: Output queue for scan results
        drive_letter: Windows drive letter prefix (empty on Unix)
    """
    while True:
        total_bytes = 0
        total_files = 0
        newest_time = 0
        try:
            path = in_queue.get(False)
        except Exception:
            time.sleep(0.05)
            continue
        if path == "__DONE__":
            out_queue.put("__DONE__")
            return

        try:
            item_gen = os.scandir(drive_letter + path)
        except (FileNotFoundError, PermissionError):
            continue

        for item in item_gen:
            try:
                if item.is_dir(follow_symlinks=False):
                    continue
                stat_result = item.stat(follow_symlinks=False)
                item_size = stat_result.st_size
                if stat_result.st_mtime > newest_time:
                    newest_time = int(stat_result.st_mtime)

                total_bytes += item_size
                total_files += 1
            except (FileNotFoundError, PermissionError):
                pass

        if drive_letter:
            path = path.replace(drive_letter, "", 1)
        out_queue.put([path, total_bytes, total_files, newest_time])


class DirectoryScanner:
    """Main scanner class for directory visualization."""
    
    def __init__(self, config: ScanConfig):
        """Initialize scanner with configuration.
        
        Args:
            config: Scan configuration object
        """
        self.config = config
        self.metadata = ScanMetadata()
        self.scaffold = None
        self.work_queue = None
        self.done_queue = None
        self.processes = []
        self.root_dir = None
        self.root_append = None
    
    def scan(self) -> Tuple[Dict[str, Any], ScanMetadata]:
        """Perform directory scan and return tree with metadata.
        
        Returns:
            Tuple of (tree_dict, metadata)
        """
        manager = multiprocessing.Manager()
        self.work_queue = manager.Queue()
        self.done_queue = manager.Queue()
        
        self.root_dir = get_root_dir(self.config.root)
        self.root_append = get_root_count(self.config.root)
        
        self._start_worker_processes()
        
        self.scaffold = {
            "root": {
                "name": "root",
                "size": 0,
                "count": 0,
                "children": {}
            }
        }
        if self.config.modtime:
            self.scaffold["root"]["mtime"] = 0
        
        self._scaffold_directory_tree(
            self.config.drive_letter + self.config.root,
            self.scaffold["root"]
        )
        
        for _ in range(self.config.processes):
            self.work_queue.put("__DONE__")
        
        self._join_scan_results()
        self._set_metadata()
        self._prune_tree()
        
        return self.scaffold, self.metadata
    
    def _start_worker_processes(self):
        """Start multiprocessing workers for directory scanning."""
        self.processes = []
        for _ in range(self.config.processes):
            new_proc = multiprocessing.Process(
                target=scan_directory_worker,
                args=(self.work_queue, self.done_queue, self.config.drive_letter)
            )
            self.processes.append(new_proc)
            new_proc.daemon = True
            new_proc.start()
    
    def _scaffold_directory_tree(self, path: str, scaffold: Dict, depth: int = 1):
        """Build directory tree structure recursively.
        
        Args:
            path: Current directory path
            scaffold: Current scaffold node
            depth: Current tree depth
        """
        if self.config.drive_letter:
            path = path.replace(self.config.drive_letter, "", 1)
        
        if depth > self.metadata.tree_depth:
            self.metadata.tree_depth = depth
        
        base_path = os.path.basename(path)
        
        new_node = {"name": base_path, "size": 0, "count": 0, "children": {}}
        if self.config.modtime:
            new_node["mtime"] = 0
        
        scaffold["children"][base_path] = new_node
        
        try:
            item_gen = os.scandir(self.config.drive_letter + path)
        except Exception:
            return
        
        self.work_queue.put(path)
        
        for item in item_gen:
            try:
                if item.is_dir(follow_symlinks=False):
                    self._scaffold_directory_tree(item.path, new_node, depth=depth + 1)
            except (FileNotFoundError, PermissionError):
                pass
    
    def _join_scan_results(self):
        """Aggregate results from worker processes."""
        done_procs = 0
        while True:
            try:
                next_node = self.done_queue.get(False)
            except Exception:
                continue
            if next_node == "__DONE__":
                done_procs += 1
                if done_procs == self.config.processes:
                    break
                continue
            self._join_node(next_node)
        
        for proc in self.processes:
            proc.join(timeout=0.5)
    
    def _join_node(self, node: List):
        """Join a single node result into the tree.
        
        Args:
            node: List of [path, bytes, files, mtime]
        """
        node[0] = self.root_append + node[0].replace(self.root_dir, "", 1)
        path_parts = node[0].split(os.path.sep)[1:]
        current = self.scaffold
        for depth, part in enumerate(path_parts):
            if depth + 1 > self.config.depth:
                break
            
            current = current[part]
            current["size"] += node[1]
            current["count"] += node[2]
            if self.config.modtime and node[3] > current["mtime"]:
                if node[3] > self.metadata.newest_dir:
                    self.metadata.newest_dir = node[3]
                if node[3] < self.metadata.oldest_dir:
                    self.metadata.oldest_dir = node[3]
                current["mtime"] = node[3]
            
            current = current["children"]
    
    def _set_metadata(self):
        """Set metadata fields in the scaffold."""
        self.scaffold["tree_depth"] = self.metadata.tree_depth
        self.scaffold["max_depth"] = self.config.depth
        self.scaffold["scanned_dir"] = self.config.root
        self.scaffold["scan_time"] = int(time.time())
        self.metadata.scan_time = self.scaffold["scan_time"]
        self.scaffold["mtime_on"] = self.config.modtime
        self.scaffold["path_sep"] = os.path.sep
        self.scaffold["drive_letter"] = self.config.drive_letter
        
        self.scaffold["fade_on"] = self.config.fade
        self.scaffold["oldest_dir"] = self.metadata.oldest_dir
        self.scaffold["newest_dir"] = self.metadata.newest_dir
        
        fs_total = shutil.disk_usage(
            self.config.drive_letter + self.config.root
        ).total
        self.scaffold["fs_total_bytes"] = fs_total
        self.metadata.fs_total_bytes = fs_total
    
    def _prune_tree(self):
        """Remove negligible nodes from the tree."""
        total_size = self.scaffold["root"]["size"]
        total_count = self.scaffold["root"]["count"]
        
        self._prune_node(self.scaffold["root"], total_size, total_count)
    
    def _prune_node(self, node: Dict, total_size: int, total_count: int):
        """Recursively prune nodes that are too small to display.
        
        Args:
            node: Current node to prune
            total_size: Total size of root
            total_count: Total count of root
        """
        rm_nodes = []
        
        for key, child in node["children"].items():
            size_thickness = math.pi * 2 * (node["size"] / total_size) if total_size > 0 else 0
            count_thickness = math.pi * 2 * (node["count"] / total_count) if total_count > 0 else 0
            if size_thickness < 0.005 and count_thickness < 0.005:
                rm_nodes.append(key)
            else:
                self._prune_node(child, total_size, total_count)
        
        for rm_node in rm_nodes:
            del node["children"][rm_node]


def scan_directory(
    root: str,
    processes: int = 5,
    depth: int = 10,
    modtime: bool = False,
    fade: bool = False
) -> Tuple[Dict[str, Any], ScanMetadata]:
    """High-level function to scan a directory.
    
    Args:
        root: Root directory to scan
        processes: Number of worker processes
        depth: Maximum depth to scan
        modtime: Whether to track modification times
        fade: Whether to enable fade effect for old files
        
    Returns:
        Tuple of (tree_dict, metadata)
    """
    from .utils import normalize_root_path
    
    normalized_root, drive_letter = normalize_root_path(root)
    config = ScanConfig(
        root=normalized_root,
        processes=processes,
        depth=depth,
        modtime=modtime,
        fade=fade,
        drive_letter=drive_letter
    )
    
    scanner = DirectoryScanner(config)
    return scanner.scan()
