# Usage Examples

This document provides comprehensive examples for using the Python-based sunburst visualization module.

## Table of Contents

1. [Quick Start](#quick-start)
2. [Using with dv.py Scanner](#using-with-dvpy-scanner)
3. [Programmatic Usage](#programmatic-usage)
4. [Interactive Controls](#interactive-controls)
5. [Customization Options](#customization-options)
6. [Advanced Examples](#advanced-examples)

## Quick Start

### Demo with Sample Data

Run the demo to generate example visualizations:

```bash
python python/visualization/demo.py
```

This creates several HTML files in `/tmp/` demonstrating different features:
- `sunburst_size.html` - Size-based view with controls
- `sunburst_count.html` - Count-based view
- `sunburst_sunset.html` - Sunset color theme
- `sunburst_turbo.html` - Turbo color theme
- `sunburst_greens.html` - Greens color theme
- `sunburst_simple.html` - Simple view without controls

### Run Tests

Verify the installation:

```bash
python python/visualization/test_sunburst.py
```

## Using with dv.py Scanner

### Step 1: Run a Scan

First, scan a directory with the dv.py scanner:

```bash
# Basic scan with modification time tracking
python python/dv.py /path/to/scan -m -s /output/dir

# Or with all options
python python/dv.py /path/to/scan \
  --modtime \
  --fade \
  --depth 10 \
  --processes 5 \
  --save /output/dir
```

This creates a directory like `/output/dir/dv_xxxxx/` containing `scan.json`.

### Step 2: Visualize the Results

Use the integration script to create an interactive visualization:

```bash
# Basic visualization
python python/visualization/integration_example.py \
  /output/dir/dv_xxxxx/scan.json \
  -o my_visualization.html

# With all options
python python/visualization/integration_example.py \
  /output/dir/dv_xxxxx/scan.json \
  --output my_visualization.html \
  --metric size \
  --age-threshold 0.7 \
  --colorscheme sunset \
  --width 1400 \
  --height 1000 \
  --summary \
  --auto-open
```

### Command-Line Options

```
positional arguments:
  scan_file             Path to scan.json or scan.json.gz file

optional arguments:
  -o, --output          Output HTML file (default: disk_usage_visualization.html)
  -m, --metric          Primary metric: size or count (default: size)
  -a, --age-threshold   Age fading 0.0-1.0 (default: 0.5, 0=off)
  -c, --colorscheme     Color scheme (default: viridis)
  --no-controls         Disable interactive controls
  -w, --width           Figure width in pixels (default: 1200)
  -H, --height          Figure height in pixels (default: 900)
  --auto-open           Open in browser automatically
  --summary             Print summary information
```

## Programmatic Usage

### Basic Usage

```python
from visualization.sunburst import SunburstVisualizer
from visualization.sample_data import get_sample_tree_data

# Load sample data
data = get_sample_tree_data()

# Create visualizer
viz = SunburstVisualizer(data, metric="size")

# Save to HTML
viz.save_html("output.html")
```

### Loading from File

```python
from visualization.sunburst import SunburstVisualizer

# Load from JSON or gzipped JSON
viz = SunburstVisualizer.from_json_file("scan.json.gz", metric="size")

# Create and customize
viz.save_html(
    "visualization.html",
    title="My Disk Usage Analysis",
    age_threshold=0.6,
    colorscale="blues",
    width=1400,
    height=1000
)
```

### Getting Summary Information

```python
viz = SunburstVisualizer.from_json_file("scan.json")

summary = viz.get_summary()
print(f"Total Size: {summary['total_size']}")
print(f"Total Files: {summary['total_files']}")
print(f"Scanned Path: {summary['scanned_path']}")
print(f"Usage: {summary.get('usage_percentage', 'N/A')}")
```

### Displaying in Jupyter Notebook

```python
from visualization.sunburst import SunburstVisualizer

viz = SunburstVisualizer.from_json_file("scan.json")
viz.show(age_threshold=0.5, colorscale="viridis")
```

## Interactive Controls

When `show_controls=True` (default), the visualization includes:

### 1. Metric Toggle (Top Left)
- **Size**: View by disk space usage (bytes)
- **Count**: View by number of files

### 2. Color Scheme Picker (Top Center)
Available schemes:
- **Viridis**: Perceptually uniform (default)
- **Blues**: Cool tones
- **Greens**: Nature-inspired
- **Oranges**: Warm tones
- **Purples**: Rich purples
- **RdBu**: Red-Blue diverging
- **Sunset**: Warm gradient
- **Turbo**: Rainbow with high contrast

### 3. Age Fading Slider (Bottom)
Controls the intensity of age-based fading:
- **0%**: No fading (all directories same opacity)
- **50%**: Moderate fading
- **100%**: Maximum fading (old files appear very faded)

## Customization Options

### Size vs Count Views

```python
# Size-based visualization
viz_size = SunburstVisualizer(data, metric="size")
viz_size.save_html("by_size.html")

# Count-based visualization
viz_count = SunburstVisualizer(data, metric="count")
viz_count.save_html("by_count.html")
```

### Age-Based Fading

```python
# No age fading
viz.save_html("no_fade.html", age_threshold=0.0)

# Moderate age fading
viz.save_html("moderate_fade.html", age_threshold=0.5)

# Strong age fading
viz.save_html("strong_fade.html", age_threshold=1.0)
```

### Color Schemes

```python
# Try different color schemes
schemes = ["viridis", "blues", "sunset", "turbo"]
for scheme in schemes:
    viz.save_html(
        f"viz_{scheme}.html",
        colorscale=scheme,
        title=f"Disk Usage - {scheme.title()}"
    )
```

### Figure Dimensions

```python
# Small figure
viz.save_html("small.html", width=800, height=600)

# Large figure
viz.save_html("large.html", width=1600, height=1200)

# Ultra-wide
viz.save_html("wide.html", width=2000, height=800)
```

### Disable Controls

For a cleaner, simpler visualization:

```python
viz.save_html(
    "simple.html",
    show_controls=False,
    width=1000,
    height=800
)
```

## Advanced Examples

### Example 1: Batch Processing Multiple Scans

```python
import os
import glob
from visualization.sunburst import SunburstVisualizer

# Process all scan files in a directory
scan_dir = "/path/to/scans"
output_dir = "/path/to/output"

for scan_file in glob.glob(f"{scan_dir}/*/scan.json"):
    scan_name = os.path.basename(os.path.dirname(scan_file))
    
    viz = SunburstVisualizer.from_json_file(scan_file)
    output_path = os.path.join(output_dir, f"{scan_name}_viz.html")
    
    viz.save_html(
        output_path,
        title=f"Disk Usage: {scan_name}",
        age_threshold=0.5,
        colorscale="viridis"
    )
    
    print(f"Created: {output_path}")
```

### Example 2: Custom Analysis Report

```python
from visualization.sunburst import SunburstVisualizer

def create_report(scan_file, output_dir):
    viz = SunburstVisualizer.from_json_file(scan_file)
    
    # Get summary
    summary = viz.get_summary()
    
    # Create multiple views
    views = [
        ("size_view.html", "size", "viridis", 0.5),
        ("count_view.html", "count", "blues", 0.0),
        ("aged_view.html", "size", "sunset", 0.8),
    ]
    
    for filename, metric, scheme, threshold in views:
        viz = SunburstVisualizer.from_json_file(scan_file, metric=metric)
        output = os.path.join(output_dir, filename)
        viz.save_html(
            output,
            age_threshold=threshold,
            colorscale=scheme,
            width=1200,
            height=900
        )
    
    # Print summary
    print("=== Scan Report ===")
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    return summary

# Usage
report = create_report("scan.json", "/output")
```

### Example 3: Comparing Before/After

```python
from visualization.sunburst import SunburstVisualizer

def compare_scans(before_file, after_file):
    viz_before = SunburstVisualizer.from_json_file(before_file)
    viz_after = SunburstVisualizer.from_json_file(after_file)
    
    summary_before = viz_before.get_summary()
    summary_after = viz_after.get_summary()
    
    # Calculate difference
    size_diff = (summary_after['total_size_bytes'] - 
                 summary_before['total_size_bytes'])
    count_diff = (summary_after['total_files'] - 
                  summary_before['total_files'])
    
    print(f"Size change: {size_diff:+,} bytes")
    print(f"File count change: {count_diff:+,} files")
    
    # Create comparison visualizations
    viz_before.save_html("before.html", title="Before")
    viz_after.save_html("after.html", title="After")

# Usage
compare_scans("scan_before.json", "scan_after.json")
```

### Example 4: Creating a Dashboard

```python
import json
from visualization.sunburst import SunburstVisualizer

def create_dashboard(scan_files, output_file):
    html_parts = ['<html><head><title>Disk Usage Dashboard</title></head><body>']
    html_parts.append('<h1>Disk Usage Dashboard</h1>')
    
    for scan_file in scan_files:
        viz = SunburstVisualizer.from_json_file(scan_file)
        summary = viz.get_summary()
        
        # Add summary section
        html_parts.append(f'<h2>{summary["scanned_path"]}</h2>')
        html_parts.append('<ul>')
        html_parts.append(f'<li>Size: {summary["total_size"]}</li>')
        html_parts.append(f'<li>Files: {summary["total_files"]}</li>')
        html_parts.append('</ul>')
        
        # Create embedded visualization
        fig = viz.create_figure(width=800, height=600)
        html_parts.append(fig.to_html(include_plotlyjs='cdn', div_id=f'viz_{id(scan_file)}'))
    
    html_parts.append('</body></html>')
    
    with open(output_file, 'w') as f:
        f.write('\\n'.join(html_parts))
    
    print(f"Dashboard created: {output_file}")

# Usage
scans = ["scan1.json", "scan2.json", "scan3.json"]
create_dashboard(scans, "dashboard.html")
```

### Example 5: Integration with Data Analysis

```python
import pandas as pd
from visualization.sunburst import SunburstVisualizer

def analyze_disk_usage(scan_file):
    viz = SunburstVisualizer.from_json_file(scan_file)
    
    # Create DataFrame from flattened data
    df = pd.DataFrame({
        'path': viz.paths,
        'size': viz.sizes,
        'count': viz.counts,
        'mtime': viz.mtimes
    })
    
    # Find largest directories
    largest = df.nlargest(10, 'size')
    print("\\nTop 10 Largest Directories:")
    print(largest[['path', 'size', 'count']])
    
    # Find oldest directories
    if viz.has_mtime:
        oldest = df.nsmallest(10, 'mtime')
        print("\\nTop 10 Oldest Directories:")
        print(oldest[['path', 'mtime']])
    
    # Create visualization
    viz.save_html(
        "analyzed.html",
        age_threshold=0.7,
        colorscale="viridis"
    )
    
    return df

# Usage
df = analyze_disk_usage("scan.json")
```

## Tips and Best Practices

1. **Large Directories**: For very large directory trees (10,000+ nodes), consider:
   - Reducing `--depth` parameter in dv.py
   - Using size threshold to prune small directories
   - Creating visualizations without controls for better performance

2. **Age-Based Fading**: Only works when scan is run with `-m` or `--modtime` flag

3. **Color Schemes**: 
   - Use "viridis" or "turbo" for general-purpose
   - Use sequential schemes (blues, greens) for single metric
   - Use "sunset" or "rdbu" for visual appeal

4. **File Size**: HTML output files are ~4-5 MB due to embedded Plotly library

5. **Browser Compatibility**: Works best in modern browsers (Chrome, Firefox, Edge, Safari)

## Troubleshooting

### Issue: No age fading visible
**Solution**: Ensure the scan was run with `--modtime` flag and `age_threshold > 0`

### Issue: HTML file too large
**Solution**: Reduce depth with `--depth` flag in dv.py, or use CDN for Plotly

### Issue: Interactive controls not working
**Solution**: Ensure `show_controls=True` and open in a modern browser with JavaScript enabled

### Issue: Memory issues with large scans
**Solution**: Reduce scan depth or process in chunks with lower `--depth` value
