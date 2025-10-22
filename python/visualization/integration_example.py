#!/usr/bin/env python3
"""
Integration Example: Using Sunburst Visualizer with dv.py Scanner Output

This script demonstrates how to visualize the output from the dv.py scanner
using the Plotly-based sunburst visualization.

Usage:
    # First, run a scan with dv.py:
    python python/dv.py /path/to/scan -m -s /output/dir

    # Then visualize the results:
    python python/visualization/integration_example.py /output/dir/dv_xxxxx/scan.json
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from visualization.sunburst import SunburstVisualizer


def main():
    parser = argparse.ArgumentParser(
        description="Visualize dv.py scan results with interactive Plotly sunburst"
    )
    parser.add_argument(
        "scan_file",
        help="Path to scan.json or scan.json.gz file from dv.py"
    )
    parser.add_argument(
        "-o", "--output",
        default="disk_usage_visualization.html",
        help="Output HTML file path (default: disk_usage_visualization.html)"
    )
    parser.add_argument(
        "-m", "--metric",
        choices=["size", "count"],
        default="size",
        help="Primary metric to visualize (default: size)"
    )
    parser.add_argument(
        "-a", "--age-threshold",
        type=float,
        default=0.5,
        help="Age-based fading threshold 0.0-1.0 (default: 0.5, 0=off)"
    )
    parser.add_argument(
        "-c", "--colorscheme",
        choices=list(SunburstVisualizer.COLOR_SCHEMES.keys()),
        default="viridis",
        help="Color scheme (default: viridis)"
    )
    parser.add_argument(
        "--no-controls",
        action="store_true",
        help="Disable interactive controls"
    )
    parser.add_argument(
        "-w", "--width",
        type=int,
        default=1200,
        help="Figure width in pixels (default: 1200)"
    )
    parser.add_argument(
        "-H", "--height",
        type=int,
        default=900,
        help="Figure height in pixels (default: 900)"
    )
    parser.add_argument(
        "--auto-open",
        action="store_true",
        help="Automatically open the visualization in a browser"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print summary information"
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.scan_file):
        print(f"Error: File not found: {args.scan_file}")
        sys.exit(1)
    
    print(f"Loading scan data from: {args.scan_file}")
    viz = SunburstVisualizer.from_json_file(args.scan_file, metric=args.metric)
    
    if args.summary:
        print("\n=== Scan Summary ===")
        summary = viz.get_summary()
        for key, value in summary.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print()
    
    print(f"Creating visualization...")
    print(f"  Metric: {args.metric}")
    print(f"  Color scheme: {args.colorscheme}")
    print(f"  Age threshold: {args.age_threshold}")
    print(f"  Dimensions: {args.width}x{args.height}")
    print(f"  Interactive controls: {not args.no_controls}")
    
    output_path = viz.save_html(
        args.output,
        age_threshold=args.age_threshold,
        colorscale=args.colorscheme,
        show_controls=not args.no_controls,
        width=args.width,
        height=args.height,
        auto_open=args.auto_open
    )
    
    print(f"\n✓ Visualization saved to: {output_path}")
    
    file_size = os.path.getsize(output_path)
    print(f"  File size: {file_size / (1024*1024):.2f} MB")
    
    if not args.auto_open:
        print(f"\nOpen {output_path} in a web browser to view the interactive visualization.")


if __name__ == "__main__":
    main()
