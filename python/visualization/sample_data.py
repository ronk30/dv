import time


def get_sample_tree_data():
    current_time = int(time.time())
    one_week_ago = current_time - (7 * 24 * 60 * 60)
    one_month_ago = current_time - (30 * 24 * 60 * 60)
    one_year_ago = current_time - (365 * 24 * 60 * 60)
    
    return {
        "tree_depth": 3,
        "max_depth": 10,
        "scanned_dir": "/sample/project",
        "scan_time": current_time,
        "mtime_on": True,
        "path_sep": "/",
        "drive_letter": "",
        "fade_on": True,
        "oldest_dir": one_year_ago,
        "newest_dir": current_time,
        "fs_total_bytes": 500000000000,
        "root": {
            "name": "root",
            "size": 15728640,
            "count": 1250,
            "mtime": current_time,
            "children": {
                "src": {
                    "name": "src",
                    "size": 5242880,
                    "count": 450,
                    "mtime": one_week_ago,
                    "children": {
                        "components": {
                            "name": "components",
                            "size": 2097152,
                            "count": 120,
                            "mtime": one_week_ago,
                            "children": {}
                        },
                        "utils": {
                            "name": "utils",
                            "size": 1048576,
                            "count": 80,
                            "mtime": one_month_ago,
                            "children": {}
                        },
                        "models": {
                            "name": "models",
                            "size": 2097152,
                            "count": 250,
                            "mtime": current_time,
                            "children": {}
                        }
                    }
                },
                "tests": {
                    "name": "tests",
                    "size": 3145728,
                    "count": 320,
                    "mtime": one_week_ago,
                    "children": {
                        "unit": {
                            "name": "unit",
                            "size": 1572864,
                            "count": 200,
                            "mtime": one_week_ago,
                            "children": {}
                        },
                        "integration": {
                            "name": "integration",
                            "size": 1572864,
                            "count": 120,
                            "mtime": one_month_ago,
                            "children": {}
                        }
                    }
                },
                "docs": {
                    "name": "docs",
                    "size": 1048576,
                    "count": 80,
                    "mtime": one_month_ago,
                    "children": {}
                },
                "node_modules": {
                    "name": "node_modules",
                    "size": 5242880,
                    "count": 350,
                    "mtime": one_year_ago,
                    "children": {
                        "package_a": {
                            "name": "package_a",
                            "size": 2621440,
                            "count": 180,
                            "mtime": one_year_ago,
                            "children": {}
                        },
                        "package_b": {
                            "name": "package_b",
                            "size": 2621440,
                            "count": 170,
                            "mtime": one_year_ago,
                            "children": {}
                        }
                    }
                },
                "build": {
                    "name": "build",
                    "size": 1048576,
                    "count": 50,
                    "mtime": current_time,
                    "children": {}
                }
            }
        }
    }
