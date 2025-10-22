#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from visualization.sunburst import SunburstVisualizer
from visualization.sample_data import get_sample_tree_data


def main():
    print("=== Disk Usage Sunburst Visualization Demo ===\n")
    
    sample_data = get_sample_tree_data()
    
    print("Creating visualizer with sample data...")
    viz = SunburstVisualizer(sample_data, metric="size")
    
    summary = viz.get_summary()
    print("\n--- Scan Summary ---")
    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n--- Size-based Visualization ---")
    output_file_size = "/tmp/sunburst_size.html"
    viz.save_html(
        output_file_size,
        title="Disk Usage by Size",
        age_threshold=0.5,
        colorscale="viridis",
        show_controls=True,
        width=1200,
        height=900
    )
    print(f"Saved: {output_file_size}")
    
    print("\n--- Count-based Visualization ---")
    viz_count = SunburstVisualizer(sample_data, metric="count")
    output_file_count = "/tmp/sunburst_count.html"
    viz_count.save_html(
        output_file_count,
        title="Disk Usage by File Count",
        age_threshold=0.0,
        colorscale="blues",
        show_controls=True,
        width=1200,
        height=900
    )
    print(f"Saved: {output_file_count}")
    
    print("\n--- Testing Different Color Schemes ---")
    for scheme in ["sunset", "turbo", "greens"]:
        output_file = f"/tmp/sunburst_{scheme}.html"
        viz.save_html(
            output_file,
            title=f"Disk Usage - {scheme.title()} Theme",
            age_threshold=0.7,
            colorscale=scheme,
            show_controls=True,
            width=1200,
            height=900
        )
        print(f"Saved: {output_file}")
    
    print("\n--- Without Interactive Controls ---")
    output_file_simple = "/tmp/sunburst_simple.html"
    viz.save_html(
        output_file_simple,
        title="Disk Usage (Simple)",
        show_controls=False,
        width=1000,
        height=800
    )
    print(f"Saved: {output_file_simple}")
    
    print("\n=== Demo Complete ===")
    print("\nGenerated files:")
    print("  - /tmp/sunburst_size.html (with size metrics and controls)")
    print("  - /tmp/sunburst_count.html (with count metrics)")
    print("  - /tmp/sunburst_sunset.html (sunset theme)")
    print("  - /tmp/sunburst_turbo.html (turbo theme)")
    print("  - /tmp/sunburst_greens.html (greens theme)")
    print("  - /tmp/sunburst_simple.html (no controls)")
    print("\nOpen any of these files in a web browser to view the interactive visualization.")


if __name__ == "__main__":
    main()
