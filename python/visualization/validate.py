#!/usr/bin/env python3
"""
Validation Script for Sunburst Visualization Module

This script validates that all components are working correctly.
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def validate_imports():
    print("1. Validating imports...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        import plotly.graph_objects as go
        print("   ✓ All imports successful")
        return True
    except ImportError as e:
        print(f"   ✗ Import failed: {e}")
        return False


def validate_sample_data():
    print("\n2. Validating sample data...")
    try:
        from visualization.sample_data import get_sample_tree_data
        data = get_sample_tree_data()
        
        assert "root" in data, "Missing 'root' key"
        assert "tree_depth" in data, "Missing 'tree_depth' key"
        assert data["root"]["size"] > 0, "Root size should be > 0"
        assert data["root"]["count"] > 0, "Root count should be > 0"
        
        print("   ✓ Sample data structure is valid")
        return True
    except Exception as e:
        print(f"   ✗ Sample data validation failed: {e}")
        return False


def validate_visualizer_creation():
    print("\n3. Validating visualizer creation...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        
        viz_size = SunburstVisualizer(data, metric="size")
        viz_count = SunburstVisualizer(data, metric="count")
        
        assert len(viz_size.ids) > 0, "No nodes in size visualizer"
        assert len(viz_count.ids) > 0, "No nodes in count visualizer"
        assert viz_size.values[0] > 0, "Root value should be > 0"
        
        print("   ✓ Visualizer creation successful")
        return True
    except Exception as e:
        print(f"   ✗ Visualizer creation failed: {e}")
        return False


def validate_figure_creation():
    print("\n4. Validating figure creation...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        viz = SunburstVisualizer(data, metric="size")
        
        fig = viz.create_figure(
            title="Test Figure",
            age_threshold=0.5,
            colorscale="viridis",
            show_controls=True
        )
        
        assert fig is not None, "Figure is None"
        assert len(fig.data) > 0, "Figure has no data"
        assert fig.data[0].type == "sunburst", "Not a sunburst chart"
        
        print("   ✓ Figure creation successful")
        return True
    except Exception as e:
        print(f"   ✗ Figure creation failed: {e}")
        return False


def validate_html_export():
    print("\n5. Validating HTML export...")
    try:
        import tempfile
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        viz = SunburstVisualizer(data, metric="size")
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            temp_file = f.name
        
        try:
            viz.save_html(
                temp_file,
                title="Test Export",
                age_threshold=0.3,
                colorscale="blues"
            )
            
            assert os.path.exists(temp_file), "HTML file not created"
            
            with open(temp_file, 'r') as f:
                content = f.read()
                assert len(content) > 1000, "HTML file too small"
                assert "plotly" in content.lower(), "Missing Plotly code"
            
            print("   ✓ HTML export successful")
            return True
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    except Exception as e:
        print(f"   ✗ HTML export failed: {e}")
        return False


def validate_summary():
    print("\n6. Validating summary generation...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        viz = SunburstVisualizer(data, metric="size")
        
        summary = viz.get_summary()
        
        required_keys = [
            "total_size",
            "total_size_bytes",
            "total_files",
            "total_directories",
            "scanned_path"
        ]
        
        for key in required_keys:
            assert key in summary, f"Missing key: {key}"
        
        print("   ✓ Summary generation successful")
        return True
    except Exception as e:
        print(f"   ✗ Summary generation failed: {e}")
        return False


def validate_color_schemes():
    print("\n7. Validating color schemes...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        viz = SunburstVisualizer(data, metric="size")
        
        schemes = list(viz.COLOR_SCHEMES.keys())
        assert len(schemes) >= 8, f"Expected at least 8 color schemes, got {len(schemes)}"
        
        for scheme in schemes[:3]:
            fig = viz.create_figure(colorscale=scheme, show_controls=False)
            assert fig is not None, f"Failed to create figure with {scheme} scheme"
        
        print(f"   ✓ Color schemes validated ({len(schemes)} available)")
        return True
    except Exception as e:
        print(f"   ✗ Color scheme validation failed: {e}")
        return False


def validate_interactive_controls():
    print("\n8. Validating interactive controls...")
    try:
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        viz = SunburstVisualizer(data, metric="size")
        
        fig_with = viz.create_figure(show_controls=True)
        fig_without = viz.create_figure(show_controls=False)
        
        assert hasattr(fig_with.layout, 'updatemenus'), "Missing update menus"
        assert len(fig_with.layout.updatemenus) >= 2, "Expected at least 2 update menus"
        
        print("   ✓ Interactive controls validated")
        return True
    except Exception as e:
        print(f"   ✗ Interactive controls validation failed: {e}")
        return False


def validate_json_loading():
    print("\n9. Validating JSON file loading...")
    try:
        import json
        import tempfile
        from visualization.sunburst import SunburstVisualizer
        from visualization.sample_data import get_sample_tree_data
        
        data = get_sample_tree_data()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
            json.dump(data, f)
        
        try:
            viz = SunburstVisualizer.from_json_file(temp_file, metric="size")
            assert len(viz.ids) > 0, "No nodes loaded"
            
            print("   ✓ JSON file loading successful")
            return True
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    except Exception as e:
        print(f"   ✗ JSON file loading failed: {e}")
        return False


def main():
    print("=" * 70)
    print("  SUNBURST VISUALIZATION MODULE VALIDATION")
    print("=" * 70)
    
    validators = [
        validate_imports,
        validate_sample_data,
        validate_visualizer_creation,
        validate_figure_creation,
        validate_html_export,
        validate_summary,
        validate_color_schemes,
        validate_interactive_controls,
        validate_json_loading,
    ]
    
    results = []
    for validator in validators:
        try:
            result = validator()
            results.append(result)
        except Exception as e:
            print(f"   ✗ Unexpected error: {e}")
            results.append(False)
    
    print("\n" + "=" * 70)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"  ✓ ALL VALIDATIONS PASSED ({passed}/{total})")
        print("=" * 70)
        print("\n  The visualization module is ready to use!")
        return 0
    else:
        print(f"  ✗ SOME VALIDATIONS FAILED ({passed}/{total} passed)")
        print("=" * 70)
        print("\n  Please check the errors above and ensure all dependencies are installed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
