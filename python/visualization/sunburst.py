import json
import gzip
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import plotly.graph_objects as go
import plotly.io as pio


class SunburstVisualizer:
    
    COLOR_SCHEMES = {
        "viridis": "Viridis",
        "blues": "Blues",
        "greens": "Greens",
        "oranges": "Oranges",
        "purples": "Purples",
        "rdbu": "RdBu",
        "sunset": "Sunset",
        "turbo": "Turbo"
    }
    
    def __init__(self, data: Dict, metric: str = "size"):
        self.data = data
        self.metric = metric
        self.has_mtime = data.get("mtime_on", False)
        self.oldest_dir = data.get("oldest_dir", 0)
        self.newest_dir = data.get("newest_dir", 0)
        
        self.ids = []
        self.labels = []
        self.parents = []
        self.values = []
        self.sizes = []
        self.counts = []
        self.mtimes = []
        self.paths = []
        
        self._flatten_tree()
    
    @classmethod
    def from_json_file(cls, filepath: str, metric: str = "size"):
        if filepath.endswith('.gz'):
            with gzip.open(filepath, 'rt', encoding='utf-8') as f:
                data = json.load(f)
        else:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        return cls(data, metric)
    
    def _flatten_tree(self):
        self.ids.append("")
        self.labels.append(self.data.get("scanned_dir", "root"))
        self.parents.append("")
        
        root_node = self.data.get("root", {})
        value = root_node.get(self.metric, 0)
        self.values.append(value)
        self.sizes.append(root_node.get("size", 0))
        self.counts.append(root_node.get("count", 0))
        self.mtimes.append(root_node.get("mtime", 0))
        self.paths.append(self.data.get("scanned_dir", "root"))
        
        self._traverse_node(root_node, "", self.data.get("scanned_dir", "root"))
    
    def _traverse_node(self, node: Dict, parent_id: str, parent_path: str):
        children = node.get("children", {})
        
        for child_name, child_node in children.items():
            child_id = f"{parent_id}/{child_name}" if parent_id else child_name
            child_path = f"{parent_path}{self.data.get('path_sep', '/')}{child_name}"
            
            self.ids.append(child_id)
            self.labels.append(child_name)
            self.parents.append(parent_id)
            
            value = child_node.get(self.metric, 0)
            self.values.append(value)
            self.sizes.append(child_node.get("size", 0))
            self.counts.append(child_node.get("count", 0))
            self.mtimes.append(child_node.get("mtime", 0))
            self.paths.append(child_path)
            
            self._traverse_node(child_node, child_id, child_path)
    
    def _format_bytes(self, bytes_val: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
            if bytes_val < 1024.0:
                return f"{bytes_val:.2f} {unit}"
            bytes_val /= 1024.0
        return f"{bytes_val:.2f} EB"
    
    def _format_date(self, timestamp: int) -> str:
        if timestamp == 0:
            return "N/A"
        return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
    
    def _calculate_age_opacity(self, mtime: int, age_threshold: float = 1.0) -> float:
        if not self.has_mtime or mtime == 0:
            return 1.0
        
        if self.newest_dir == self.oldest_dir:
            return 1.0
        
        age_ratio = (self.newest_dir - mtime) / (self.newest_dir - self.oldest_dir)
        opacity = 1.0 - (age_ratio * age_threshold * 0.8)
        return max(0.2, opacity)
    
    def _calculate_colors(self, age_threshold: float = 1.0, colorscale: str = "viridis") -> List[str]:
        colors = []
        
        if not self.has_mtime or age_threshold == 0:
            return None
        
        for mtime in self.mtimes:
            opacity = self._calculate_age_opacity(mtime, age_threshold)
            colors.append(f"rgba(128, 128, 128, {opacity})")
        
        return colors
    
    def create_figure(
        self,
        title: Optional[str] = None,
        age_threshold: float = 0.0,
        colorscale: str = "viridis",
        show_controls: bool = True,
        width: int = 1000,
        height: int = 800
    ) -> go.Figure:
        if title is None:
            title = f"Disk Usage: {self.data.get('scanned_dir', 'root')}"
        
        hover_template = (
            "<b>%{label}</b><br>"
            "Path: %{customdata[0]}<br>"
            "Size: %{customdata[1]}<br>"
            "Files: %{customdata[2]}"
        )
        
        if self.has_mtime:
            hover_template += "<br>Modified: %{customdata[3]}"
        
        hover_template += "<extra></extra>"
        
        customdata = []
        for i in range(len(self.ids)):
            row = [
                self.paths[i],
                self._format_bytes(self.sizes[i]),
                self.counts[i],
            ]
            if self.has_mtime:
                row.append(self._format_date(self.mtimes[i]))
            customdata.append(row)
        
        colors = self._calculate_colors(age_threshold, colorscale) if age_threshold > 0 else None
        
        trace = go.Sunburst(
            ids=self.ids,
            labels=self.labels,
            parents=self.parents,
            values=self.values,
            customdata=customdata,
            hovertemplate=hover_template,
            branchvalues="total",
            marker=dict(
                colorscale=colorscale if colors is None else None,
                colors=colors,
                line=dict(width=1)
            )
        )
        
        fig = go.Figure(data=[trace])
        
        if show_controls:
            fig = self._add_controls(fig, age_threshold, colorscale)
        
        fig.update_layout(
            title=title,
            width=width,
            height=height,
            margin=dict(t=50, l=0, r=0, b=0)
        )
        
        return fig
    
    def _add_controls(self, fig: go.Figure, initial_age_threshold: float, initial_colorscale: str) -> go.Figure:
        size_data = self._get_trace_data("size")
        count_data = self._get_trace_data("count")
        
        updatemenus = [
            {
                "buttons": [
                    {
                        "args": [{"values": [size_data["values"]]}],
                        "label": "Size",
                        "method": "restyle"
                    },
                    {
                        "args": [{"values": [count_data["values"]]}],
                        "label": "Count",
                        "method": "restyle"
                    }
                ],
                "direction": "down",
                "pad": {"r": 10, "t": 10},
                "showactive": True,
                "x": 0.0,
                "xanchor": "left",
                "y": 1.15,
                "yanchor": "top",
                "bgcolor": "rgba(255, 255, 255, 0.8)",
                "bordercolor": "#333",
                "borderwidth": 1
            },
            {
                "buttons": self._get_colorscheme_buttons(),
                "direction": "down",
                "pad": {"r": 10, "t": 10},
                "showactive": True,
                "x": 0.15,
                "xanchor": "left",
                "y": 1.15,
                "yanchor": "top",
                "bgcolor": "rgba(255, 255, 255, 0.8)",
                "bordercolor": "#333",
                "borderwidth": 1
            }
        ]
        
        sliders = []
        if self.has_mtime:
            sliders = self._create_age_slider(initial_age_threshold, initial_colorscale)
        
        fig.update_layout(
            updatemenus=updatemenus,
            sliders=sliders
        )
        
        return fig
    
    def _get_trace_data(self, metric: str) -> Dict:
        values = []
        for i in range(len(self.ids)):
            if metric == "size":
                values.append(self.sizes[i])
            else:
                values.append(self.counts[i])
        
        return {"values": values}
    
    def _get_colorscheme_buttons(self) -> List[Dict]:
        buttons = []
        for scheme_id, scheme_name in self.COLOR_SCHEMES.items():
            buttons.append({
                "args": [{"marker.colorscale": scheme_id}],
                "label": scheme_name,
                "method": "restyle"
            })
        return buttons
    
    def _create_age_slider(self, initial_threshold: float, colorscale: str) -> List[Dict]:
        steps = []
        num_steps = 11
        
        for i in range(num_steps):
            threshold = i / (num_steps - 1)
            colors = self._calculate_colors(threshold, colorscale)
            
            step = {
                "args": [
                    {"marker.colors": [colors]},
                    {"slider.value": threshold}
                ],
                "method": "restyle",
                "label": f"{int(threshold * 100)}%"
            }
            steps.append(step)
        
        slider = {
            "active": int(initial_threshold * (num_steps - 1)),
            "yanchor": "top",
            "y": -0.05,
            "xanchor": "left",
            "currentvalue": {
                "prefix": "Age Fading: ",
                "visible": True,
                "xanchor": "right"
            },
            "pad": {"b": 10, "t": 10},
            "len": 0.9,
            "x": 0.05,
            "steps": steps
        }
        
        return [slider]
    
    def save_html(
        self,
        filepath: str,
        title: Optional[str] = None,
        age_threshold: float = 0.0,
        colorscale: str = "viridis",
        show_controls: bool = True,
        width: int = 1000,
        height: int = 800,
        auto_open: bool = False
    ):
        fig = self.create_figure(
            title=title,
            age_threshold=age_threshold,
            colorscale=colorscale,
            show_controls=show_controls,
            width=width,
            height=height
        )
        
        pio.write_html(fig, filepath, auto_open=auto_open)
        return filepath
    
    def show(
        self,
        title: Optional[str] = None,
        age_threshold: float = 0.0,
        colorscale: str = "viridis",
        show_controls: bool = True,
        width: int = 1000,
        height: int = 800
    ):
        fig = self.create_figure(
            title=title,
            age_threshold=age_threshold,
            colorscale=colorscale,
            show_controls=show_controls,
            width=width,
            height=height
        )
        
        fig.show()
    
    def get_summary(self) -> Dict:
        root_size = self.sizes[0] if self.sizes else 0
        root_count = self.counts[0] if self.counts else 0
        
        summary = {
            "total_size": self._format_bytes(root_size),
            "total_size_bytes": root_size,
            "total_files": root_count,
            "total_directories": len(self.ids) - 1,
            "scanned_path": self.data.get("scanned_dir", ""),
            "scan_time": self._format_date(self.data.get("scan_time", 0)),
            "tree_depth": self.data.get("tree_depth", 0),
            "max_depth": self.data.get("max_depth", 0)
        }
        
        if self.has_mtime:
            summary["oldest_modification"] = self._format_date(self.oldest_dir)
            summary["newest_modification"] = self._format_date(self.newest_dir)
        
        fs_total = self.data.get("fs_total_bytes", 0)
        if fs_total > 0:
            summary["filesystem_size"] = self._format_bytes(fs_total)
            summary["usage_percentage"] = f"{(root_size / fs_total * 100):.2f}%"
        
        return summary
