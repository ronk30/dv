#!/apps/base/python3/bin/python

"""DV - Directory Visualization Scanner

Legacy entry point maintained for backward compatibility.
This script uses the refactored core package while preserving
the original command-line interface and behavior.
"""

import os
import sys
import argparse
import multiprocessing

from core.models import DotDict, ScanConfig
from core.scanner import DirectoryScanner
from core.utils import (
    get_random_token,
    get_root_based_token,
    normalize_root_path
)
from core.serialization import (
    serialize_tree,
    write_scan_file,
    write_scan_output
)
from core.server import start_server


DV_LOCATION = os.path.dirname(os.path.realpath(__file__))
WWW_LOCATION = os.path.join(os.path.dirname(DV_LOCATION), "www")


def parseArgs():
    """parseArgs will parse sys.argv to create a mapping of args that can be accessed via the dot operator
    """

    HELP = DotDict({
        "processes": "Number of processes to scan with (defaults to 5)",
        "depth": "Depth of directory tree to show in browser (defaults to 10)",
        "unique": "If passed, the 'unique' flag generates a new plot with a unique URL instead of overwriting the previous scan",
        "modtime": "If passed, the 'modtime' flag adds the most recent modification time of any file in each directory to the generated plot",
        "fade": "If passed, the 'fade' flag will make directories in the generated plot appear more gray if their files haven't been touched for a long time",
        "save": "A directory containing the generated plot and web page will be placed on disk at the specified location, after the scan finishes",
        "save_and_host": "The same as -s, but after scanning, dv will start a server to serve the newly generated plot",
        "port": "If using --save-and-host, specifies the port of the dv webserver. Defaults to 8000"
    })

    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=str, help="Directory for dv to scan")
    parser.add_argument("--processes", "-p", nargs="?", type=int, default=5, help=HELP.processes)
    parser.add_argument("--depth", "-d", nargs="?", type=int, default=10, help=HELP.depth)
    parser.add_argument("-u", "--unique", action="store_true", help=HELP.unique)
    parser.add_argument("-m", "--modtime", action="store_true", help=HELP.modtime)
    parser.add_argument("-f", "--fade", action="store_true", help=HELP.fade)
    parser.add_argument("-s", "--save", help=HELP.save)
    parser.add_argument("-sh", "--save-and-host", help=HELP.save_and_host)
    parser.add_argument("--port", default=8000, type=int, help=HELP.port)
    parser.add_argument("--multiprocessing-fork", help=argparse.SUPPRESS)

    args = parser.parse_args()

    if args.save_and_host:
        args.save = args.save_and_host
    if args.save:
        args.save = os.path.realpath(args.save)

    return args


def main():
    """Main entry point for the DV scanner."""
    multiprocessing.freeze_support()
    args = parseArgs()

    if args.save and not os.path.exists(WWW_LOCATION):
        sys.exit("Web dir '{}' not found".format(WWW_LOCATION))

    if args.unique:
        get_token = get_random_token
    else:
        get_token = lambda: get_root_based_token(args.directory)

    normalized_root, drive_letter = normalize_root_path(args.directory)
    
    config = ScanConfig(
        root=normalized_root,
        processes=args.processes,
        depth=args.depth,
        modtime=args.modtime,
        fade=args.fade,
        drive_letter=drive_letter
    )

    scanner = DirectoryScanner(config)
    tree, metadata = scanner.scan()

    file_json = serialize_tree(tree)
    token = get_token()

    if args.save:
        output_path = write_scan_output(
            token,
            file_json,
            args.save,
            WWW_LOCATION
        )
    else:
        write_scan_file(token, file_json)

    print("Your plot can be found at:")
    if args.save_and_host:
        dir_path = os.path.join(args.save, "dv_" + token)
        print("[Ctrl+C to stop]")
        print("http://localhost:{}?id=local".format(args.port))
        try:
            start_server(dir_path, port=args.port)
        except KeyboardInterrupt:
            sys.exit("\nStopped")
    elif args.save:
        dir_path = os.path.join(args.save, "dv_" + token)
        print(dir_path)
    else:
        print("https://engineering.arm.gov/dv?id=%s" % token)


if __name__ == "__main__":
    main()
