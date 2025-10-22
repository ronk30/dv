# Quick Start Guide

Get started with the Python-based sunburst visualization in under 5 minutes!

## Installation

```bash
# Install dependencies
pip install plotly>=5.0.0

# Or use the requirements file
pip install -r requirements.txt
```

## Try It Now!

### 1. Run the Demo (No Scan Required)

```bash
python python/visualization/demo.py
```

This creates 6 example visualizations in `/tmp/` using sample data.

### 2. View Results

Open any of these files in your browser:
- `/tmp/sunburst_size.html` - Size-based view
- `/tmp/sunburst_count.html` - Count-based view
- `/tmp/sunburst_sunset.html` - Sunset theme

### 3. Validate Installation

```bash
python python/visualization/validate.py
```

Should show: `✓ ALL VALIDATIONS PASSED (9/9)`

## Using with Real Data

### Step 1: Scan a Directory

```bash
python python/dv.py ~/Documents -m -s /tmp/scan_output
```

This scans `~/Documents` with modification time tracking and saves to `/tmp/scan_output`.

### Step 2: Visualize

```bash
python python/visualization/integration_example.py \
  /tmp/scan_output/dv_*/scan.json \
  -o my_disk_usage.html \
  --summary
```

### Step 3: Open in Browser

```bash
# On macOS
open my_disk_usage.html

# On Linux
xdg-open my_disk_usage.html

# On Windows
start my_disk_usage.html
```

## Python API

### Basic Usage

```python
from visualization.sunburst import SunburstVisualizer

# Load from file
viz = SunburstVisualizer.from_json_file("scan.json")

# Save as HTML
viz.save_html("output.html")
```

### With Options

```python
viz.save_html(
    "output.html",
    age_threshold=0.7,      # 0.0-1.0, higher = more fading
    colorscheme="sunset",   # viridis, blues, sunset, turbo, etc.
    width=1400,
    height=1000
)
```

### Get Summary

```python
summary = viz.get_summary()
print(f"Total Size: {summary['total_size']}")
print(f"Total Files: {summary['total_files']}")
```

## Common Options

### Color Schemes
- `viridis` - Perceptually uniform (default)
- `blues` - Cool tones
- `sunset` - Warm gradient
- `turbo` - High contrast rainbow

### Age Fading
- `0.0` - No fading
- `0.5` - Moderate fading (default)
- `1.0` - Maximum fading

### Metrics
- `size` - Disk space (bytes)
- `count` - Number of files

## Examples

### Size View with Strong Age Fading
```python
viz = SunburstVisualizer.from_json_file("scan.json", metric="size")
viz.save_html("aged.html", age_threshold=0.8, colorscheme="sunset")
```

### Count View without Fading
```python
viz = SunburstVisualizer.from_json_file("scan.json", metric="count")
viz.save_html("counts.html", age_threshold=0.0, colorscheme="blues")
```

### Simple View (No Controls)
```python
viz = SunburstVisualizer.from_json_file("scan.json")
viz.save_html("simple.html", show_controls=False)
```

## Interactive Features

Once you open the HTML file:

1. **Click** on any directory to zoom in
2. **Hover** to see details (path, size, count, date)
3. **Use buttons** to toggle between size and count
4. **Use dropdown** to change color schemes
5. **Use slider** to adjust age-based fading

## Need Help?

- Run tests: `python python/visualization/test_sunburst.py`
- Check validation: `python python/visualization/validate.py`
- View examples: `python python/visualization/complete_workflow_example.py`

## Full Documentation

- [README.md](README.md) - Complete API reference
- [USAGE.md](USAGE.md) - Detailed usage examples
