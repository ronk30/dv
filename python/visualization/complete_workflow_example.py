#!/usr/bin/env python3
"""
Complete Workflow Example: From Scan to Visualization

This script demonstrates the complete workflow of:
1. Using sample data (or loading real scan data)
2. Creating multiple visualization variants
3. Generating summary reports
4. Exporting results

Run this script to see all features in action.
"""

import sys
import os
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from visualization.sunburst import SunburstVisualizer
from visualization.sample_data import get_sample_tree_data


def print_section(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def create_visualizations(data, output_dir="/tmp/dv_viz_examples"):
    os.makedirs(output_dir, exist_ok=True)
    
    print_section("Creating Multiple Visualization Variants")
    
    variants = [
        {
            "name": "default",
            "metric": "size",
            "colorscheme": "viridis",
            "age_threshold": 0.5,
            "description": "Default size-based view with moderate age fading"
        },
        {
            "name": "by_count",
            "metric": "count",
            "colorscheme": "blues",
            "age_threshold": 0.0,
            "description": "File count view without age fading"
        },
        {
            "name": "aged_sunset",
            "metric": "size",
            "colorscheme": "sunset",
            "age_threshold": 0.8,
            "description": "Strong age fading with sunset colors"
        },
        {
            "name": "turbo_no_fade",
            "metric": "size",
            "colorscheme": "turbo",
            "age_threshold": 0.0,
            "description": "High-contrast turbo theme without fading"
        },
        {
            "name": "simple",
            "metric": "size",
            "colorscheme": "greens",
            "age_threshold": 0.0,
            "description": "Simple view without interactive controls"
        }
    ]
    
    results = []
    
    for variant in variants:
        viz = SunburstVisualizer(data, metric=variant["metric"])
        output_file = os.path.join(output_dir, f"viz_{variant['name']}.html")
        
        show_controls = variant['name'] != 'simple'
        
        viz.save_html(
            output_file,
            title=f"Disk Usage - {variant['name'].replace('_', ' ').title()}",
            age_threshold=variant["age_threshold"],
            colorscale=variant["colorscheme"],
            show_controls=show_controls,
            width=1200,
            height=900
        )
        
        file_size = os.path.getsize(output_file) / (1024 * 1024)
        
        print(f"\n✓ Created: {variant['name']}")
        print(f"  Description: {variant['description']}")
        print(f"  File: {output_file}")
        print(f"  Size: {file_size:.2f} MB")
        
        results.append({
            "variant": variant["name"],
            "file": output_file,
            "size_mb": file_size
        })
    
    return results


def generate_summary_report(data, output_file="/tmp/dv_viz_examples/summary.txt"):
    print_section("Generating Summary Report")
    
    viz = SunburstVisualizer(data, metric="size")
    summary = viz.get_summary()
    
    report_lines = []
    report_lines.append("=" * 70)
    report_lines.append("DISK USAGE SCAN SUMMARY REPORT")
    report_lines.append("=" * 70)
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    
    report_lines.append("OVERVIEW")
    report_lines.append("-" * 70)
    report_lines.append(f"Scanned Path:        {summary.get('scanned_path', 'N/A')}")
    report_lines.append(f"Scan Time:           {summary.get('scan_time', 'N/A')}")
    report_lines.append(f"Tree Depth:          {summary.get('tree_depth', 0)}")
    report_lines.append(f"Max Depth Scanned:   {summary.get('max_depth', 0)}")
    report_lines.append("")
    
    report_lines.append("SIZE INFORMATION")
    report_lines.append("-" * 70)
    report_lines.append(f"Total Size:          {summary.get('total_size', 'N/A')}")
    report_lines.append(f"Total Size (bytes):  {summary.get('total_size_bytes', 0):,}")
    if 'filesystem_size' in summary:
        report_lines.append(f"Filesystem Size:     {summary['filesystem_size']}")
        report_lines.append(f"Usage Percentage:    {summary.get('usage_percentage', 'N/A')}")
    report_lines.append("")
    
    report_lines.append("FILE INFORMATION")
    report_lines.append("-" * 70)
    report_lines.append(f"Total Files:         {summary.get('total_files', 0):,}")
    report_lines.append(f"Total Directories:   {summary.get('total_directories', 0):,}")
    report_lines.append("")
    
    if 'oldest_modification' in summary:
        report_lines.append("MODIFICATION TIMES")
        report_lines.append("-" * 70)
        report_lines.append(f"Oldest Modification: {summary['oldest_modification']}")
        report_lines.append(f"Newest Modification: {summary['newest_modification']}")
        report_lines.append("")
    
    report_lines.append("TOP DIRECTORIES BY SIZE")
    report_lines.append("-" * 70)
    
    sorted_dirs = sorted(
        zip(viz.labels[1:], viz.sizes[1:], viz.paths[1:]),
        key=lambda x: x[1],
        reverse=True
    )[:10]
    
    for i, (label, size, path) in enumerate(sorted_dirs, 1):
        size_str = viz._format_bytes(size)
        report_lines.append(f"{i:2d}. {size_str:>12s}  {path}")
    
    report_lines.append("")
    report_lines.append("=" * 70)
    
    report_text = "\n".join(report_lines)
    
    with open(output_file, 'w') as f:
        f.write(report_text)
    
    print(report_text)
    print(f"\n✓ Report saved to: {output_file}")
    
    return report_text


def create_index_page(results, output_dir="/tmp/dv_viz_examples"):
    print_section("Creating Index Page")
    
    index_file = os.path.join(output_dir, "index.html")
    
    html_lines = [
        "<!DOCTYPE html>",
        "<html lang='en'>",
        "<head>",
        "    <meta charset='UTF-8'>",
        "    <meta name='viewport' content='width=device-width, initial-scale=1.0'>",
        "    <title>Disk Usage Visualizations</title>",
        "    <style>",
        "        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }",
        "        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }",
        "        h1 { color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }",
        "        h2 { color: #555; margin-top: 30px; }",
        "        .viz-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; margin-top: 20px; }",
        "        .viz-card { border: 1px solid #ddd; padding: 20px; border-radius: 6px; background: #fafafa; transition: transform 0.2s; }",
        "        .viz-card:hover { transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.1); }",
        "        .viz-card h3 { margin-top: 0; color: #4CAF50; }",
        "        .viz-card a { display: inline-block; margin-top: 10px; color: #2196F3; text-decoration: none; font-weight: bold; }",
        "        .viz-card a:hover { text-decoration: underline; }",
        "        .info { background: #e3f2fd; padding: 15px; border-left: 4px solid #2196F3; margin: 20px 0; }",
        "        .success { background: #e8f5e9; padding: 15px; border-left: 4px solid #4CAF50; margin: 20px 0; }",
        "        code { background: #f5f5f5; padding: 2px 6px; border-radius: 3px; font-family: 'Courier New', monospace; }",
        "    </style>",
        "</head>",
        "<body>",
        "    <div class='container'>",
        "        <h1>🌻 Disk Usage Visualizations</h1>",
        "        <div class='success'>",
        "            <strong>✓ Success!</strong> All visualizations have been generated successfully.",
        "        </div>",
        "        <div class='info'>",
        "            <strong>ℹ️ About:</strong> This page provides access to various interactive disk usage visualizations ",
        "            generated using the Python-based Plotly sunburst module. Each visualization offers different views and ",
        "            color schemes to help analyze disk usage patterns.",
        "        </div>",
        "        <h2>Available Visualizations</h2>",
        "        <div class='viz-grid'>",
    ]
    
    viz_descriptions = {
        "default": "Default view with size-based metrics and moderate age fading using the Viridis color scheme.",
        "by_count": "File count-based view without age fading, using the Blues color scheme for a clean look.",
        "aged_sunset": "Strong age-based fading with the Sunset color scheme to highlight recently modified directories.",
        "turbo_no_fade": "High-contrast Turbo theme without age fading for maximum visual distinction between directories.",
        "simple": "Simplified view without interactive controls using the Greens color scheme."
    }
    
    for result in results:
        variant = result["variant"]
        filename = os.path.basename(result["file"])
        size = result["size_mb"]
        description = viz_descriptions.get(variant, "Disk usage visualization")
        
        html_lines.extend([
            "            <div class='viz-card'>",
            f"                <h3>{variant.replace('_', ' ').title()}</h3>",
            f"                <p>{description}</p>",
            f"                <p><small>File size: {size:.2f} MB</small></p>",
            f"                <a href='{filename}'>View Visualization →</a>",
            "            </div>",
        ])
    
    html_lines.extend([
        "        </div>",
        "        <h2>Additional Resources</h2>",
        "        <p><a href='summary.txt'>📄 View Summary Report</a></p>",
        "        <h2>Interactive Features</h2>",
        "        <ul>",
        "            <li><strong>Zoom:</strong> Click on any directory segment to zoom in</li>",
        "            <li><strong>Hover:</strong> Hover over segments to see detailed information</li>",
        "            <li><strong>Breadcrumbs:</strong> Use the path bar to navigate back up the tree</li>",
        "            <li><strong>Controls:</strong> Use the buttons and sliders to switch metrics, colors, and age fading</li>",
        "        </ul>",
        "        <h2>Usage</h2>",
        "        <p>To generate your own visualizations:</p>",
        "        <pre><code># Scan a directory\npython python/dv.py /path/to/scan -m -s /output/dir\n\n# Visualize the results\npython python/visualization/integration_example.py /output/dir/dv_xxxxx/scan.json</code></pre>",
        "    </div>",
        "</body>",
        "</html>",
    ])
    
    html_content = "\n".join(html_lines)
    
    with open(index_file, 'w') as f:
        f.write(html_content)
    
    print(f"✓ Index page created: {index_file}")
    print(f"\nOpen {index_file} in your browser to view all visualizations.")


def main():
    print("\n" + "=" * 70)
    print("  DISK USAGE VISUALIZATION - COMPLETE WORKFLOW EXAMPLE")
    print("=" * 70)
    print("\nThis script demonstrates the complete workflow from data to")
    print("multiple interactive visualizations with different configurations.\n")
    
    print_section("Loading Sample Data")
    data = get_sample_tree_data()
    print("✓ Sample data loaded successfully")
    print(f"  Scanned path: {data.get('scanned_dir')}")
    print(f"  Total size: {data['root']['size']:,} bytes")
    print(f"  Total files: {data['root']['count']:,}")
    
    output_dir = "/tmp/dv_viz_examples"
    print(f"\n✓ Output directory: {output_dir}")
    
    results = create_visualizations(data, output_dir)
    
    generate_summary_report(data, os.path.join(output_dir, "summary.txt"))
    
    create_index_page(results, output_dir)
    
    print_section("COMPLETE!")
    print(f"\nAll files have been created in: {output_dir}")
    print(f"\nQuick links:")
    print(f"  • Index page:  file://{output_dir}/index.html")
    print(f"  • Summary:     file://{output_dir}/summary.txt")
    print(f"\nTotal visualizations created: {len(results)}")
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
