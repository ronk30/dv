#!/usr/bin/env python3

import sys
import os
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from visualization.sunburst import SunburstVisualizer
from visualization.sample_data import get_sample_tree_data


def test_data_flattening():
    print("Test 1: Data Flattening")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    assert len(viz.ids) > 0, "Should have at least one node"
    assert len(viz.ids) == len(viz.labels), "IDs and labels should have same length"
    assert len(viz.ids) == len(viz.parents), "IDs and parents should have same length"
    assert len(viz.ids) == len(viz.values), "IDs and values should have same length"
    
    assert viz.ids[0] == "", "Root should have empty ID"
    assert viz.parents[0] == "", "Root should have empty parent"
    
    print(f"  ✓ Flattened {len(viz.ids)} nodes")
    print(f"  ✓ Root node: {viz.labels[0]}")
    print(f"  ✓ Total size: {viz._format_bytes(viz.sizes[0])}")
    print(f"  ✓ Total files: {viz.counts[0]}")


def test_metric_switching():
    print("\nTest 2: Metric Switching")
    data = get_sample_tree_data()
    
    viz_size = SunburstVisualizer(data, metric="size")
    viz_count = SunburstVisualizer(data, metric="count")
    
    assert viz_size.metric == "size", "Should use size metric"
    assert viz_count.metric == "count", "Should use count metric"
    
    assert viz_size.values[0] == data["root"]["size"], "Size values should match"
    assert viz_count.values[0] == data["root"]["count"], "Count values should match"
    
    print(f"  ✓ Size metric: {viz_size.values[0]} bytes")
    print(f"  ✓ Count metric: {viz_count.values[0]} files")


def test_mtime_handling():
    print("\nTest 3: Modification Time Handling")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    assert viz.has_mtime, "Should detect mtime data"
    assert viz.oldest_dir > 0, "Should have oldest_dir timestamp"
    assert viz.newest_dir > 0, "Should have newest_dir timestamp"
    
    assert all(mtime >= 0 for mtime in viz.mtimes), "All mtimes should be non-negative"
    
    print(f"  ✓ Has mtime data: {viz.has_mtime}")
    print(f"  ✓ Oldest: {viz._format_date(viz.oldest_dir)}")
    print(f"  ✓ Newest: {viz._format_date(viz.newest_dir)}")


def test_age_opacity():
    print("\nTest 4: Age-Based Opacity")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    opacity_newest = viz._calculate_age_opacity(viz.newest_dir, age_threshold=1.0)
    opacity_oldest = viz._calculate_age_opacity(viz.oldest_dir, age_threshold=1.0)
    
    assert opacity_newest >= opacity_oldest, "Newest should have higher or equal opacity"
    assert 0.0 <= opacity_newest <= 1.0, "Opacity should be in [0, 1]"
    assert 0.0 <= opacity_oldest <= 1.0, "Opacity should be in [0, 1]"
    
    print(f"  ✓ Newest opacity: {opacity_newest:.2f}")
    print(f"  ✓ Oldest opacity: {opacity_oldest:.2f}")


def test_figure_creation():
    print("\nTest 5: Figure Creation")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    fig = viz.create_figure(
        title="Test Figure",
        age_threshold=0.5,
        colorscale="viridis",
        show_controls=True,
        width=1000,
        height=800
    )
    
    assert fig is not None, "Should create figure"
    assert len(fig.data) > 0, "Figure should have data"
    assert fig.data[0].type == "sunburst", "Should be sunburst trace"
    
    print(f"  ✓ Created figure with {len(fig.data)} trace(s)")
    print(f"  ✓ Trace type: {fig.data[0].type}")


def test_html_export():
    print("\nTest 6: HTML Export")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
        output_path = f.name
    
    try:
        viz.save_html(
            output_path,
            title="Test Export",
            age_threshold=0.3,
            colorscale="blues",
            show_controls=True
        )
        
        assert os.path.exists(output_path), "Output file should exist"
        
        with open(output_path, 'r') as f:
            content = f.read()
            assert len(content) > 0, "File should have content"
            assert "plotly" in content.lower(), "Should contain Plotly code"
            assert "sunburst" in content.lower(), "Should contain sunburst reference"
        
        file_size = os.path.getsize(output_path)
        print(f"  ✓ Exported HTML file: {output_path}")
        print(f"  ✓ File size: {file_size} bytes")
        
    finally:
        if os.path.exists(output_path):
            os.unlink(output_path)


def test_summary():
    print("\nTest 7: Summary Generation")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    summary = viz.get_summary()
    
    assert "total_size" in summary, "Should have total_size"
    assert "total_files" in summary, "Should have total_files"
    assert "total_directories" in summary, "Should have total_directories"
    assert "scanned_path" in summary, "Should have scanned_path"
    
    print(f"  ✓ Summary keys: {len(summary)}")
    for key, value in list(summary.items())[:5]:
        print(f"    - {key}: {value}")


def test_color_schemes():
    print("\nTest 8: Color Schemes")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    available_schemes = list(viz.COLOR_SCHEMES.keys())
    
    print(f"  ✓ Available color schemes: {len(available_schemes)}")
    for scheme in available_schemes:
        fig = viz.create_figure(colorscale=scheme, show_controls=False)
        assert fig is not None, f"Should create figure with {scheme} scheme"
        print(f"    - {scheme}: {viz.COLOR_SCHEMES[scheme]}")


def test_controls():
    print("\nTest 9: Interactive Controls")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    fig_with_controls = viz.create_figure(show_controls=True)
    fig_without_controls = viz.create_figure(show_controls=False)
    
    assert hasattr(fig_with_controls.layout, 'updatemenus'), "Should have update menus"
    assert hasattr(fig_with_controls.layout, 'sliders'), "Should have sliders"
    
    print(f"  ✓ Figure with controls has updatemenus: {len(fig_with_controls.layout.updatemenus)}")
    print(f"  ✓ Figure with controls has sliders: {len(fig_with_controls.layout.sliders)}")


def test_path_construction():
    print("\nTest 10: Path Construction")
    data = get_sample_tree_data()
    viz = SunburstVisualizer(data, metric="size")
    
    assert len(viz.paths) == len(viz.ids), "Should have path for each node"
    assert all(isinstance(path, str) for path in viz.paths), "All paths should be strings"
    
    print(f"  ✓ Constructed {len(viz.paths)} paths")
    print(f"  ✓ Sample paths:")
    for path in viz.paths[:5]:
        print(f"    - {path}")


def run_all_tests():
    print("=" * 60)
    print("Running Sunburst Visualizer Tests")
    print("=" * 60)
    
    tests = [
        test_data_flattening,
        test_metric_switching,
        test_mtime_handling,
        test_age_opacity,
        test_figure_creation,
        test_html_export,
        test_summary,
        test_color_schemes,
        test_controls,
        test_path_construction
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"  ✗ FAILED: {e}")
    
    print("\n" + "=" * 60)
    print(f"Tests Passed: {passed}/{len(tests)}")
    print(f"Tests Failed: {failed}/{len(tests)}")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
