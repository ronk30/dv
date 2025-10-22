"""HTTP server for hosting scan results."""

from http.server import SimpleHTTPRequestHandler, HTTPServer


class DVServer(SimpleHTTPRequestHandler):
    """Custom HTTP server handler with gzip support for scan.json."""
    
    def end_headers(self):
        """Add custom headers before ending response headers."""
        self.gzip_headers()
        SimpleHTTPRequestHandler.end_headers(self)

    def gzip_headers(self):
        """Add gzip encoding header for scan.json."""
        if self.path == "/scan.json":
            self.send_header("Content-Encoding", "gzip")

    def log_message(self, format_string, *log_args):
        """Suppress log messages."""
        return


def start_server(directory: str, port: int = 8000, host: str = "localhost"):
    """Start HTTP server to serve scan results.
    
    Args:
        directory: Directory to serve
        port: Port to listen on
        host: Host address to bind to
    """
    import os
    os.chdir(directory)
    server = HTTPServer((host, port), DVServer)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
