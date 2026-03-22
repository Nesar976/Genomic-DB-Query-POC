import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class CORSHTTPRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Range, Content-Type')
        self.send_header('Access-Control-Expose-Headers', 'Content-Range, Accept-Ranges, Content-Length')
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_HEAD(self):
        path = self.path.lstrip('/') or 'index.html'
        if not os.path.exists(path):
            self.send_error(404, "File not found")
            return
        
        self.send_response(200)
        self.send_header('Content-Length', str(os.path.getsize(path)))
        self.end_headers()

    def do_GET(self):
        path = self.path.lstrip('/') or 'index.html'
            
        if not os.path.exists(path):
            self.send_error(404, "File not found")
            return

        file_size = os.path.getsize(path)
        range_header = self.headers.get('Range')

        if range_header and (match := re.search(r'bytes=(\d+)-(\d*)', range_header)):
            start = int(match.group(1))
            end = int(match.group(2)) if match.group(2) else file_size - 1
            
            if start >= file_size:
                self.send_error(416, "Range Not Satisfiable")
                return
                
            length = end - start + 1
            self.send_response(206)
            self.send_header('Content-Length', str(length))
            self.send_header('Content-Range', f'bytes {start}-{end}/{file_size}')
            self.end_headers()

            with open(path, 'rb') as f:
                f.seek(start)
                self.wfile.write(f.read(length))
            return

        self.send_response(200)
        self.send_header('Content-Length', str(file_size))
        self.end_headers()
        with open(path, 'rb') as f:
            self.wfile.write(f.read())

if __name__ == '__main__':
    port = 8080
    print(f"Server running at http://localhost:{port}")
    print("Files available:")
    if os.path.exists('features.db'):
        size_mb = os.path.getsize('features.db') / (1024 * 1024)
        print(f"  features.db  ({size_mb:.2f} MB)  ← ready")
    else:
        print("  WARNING: features.db not found. Generate it first!")
    ThreadingHTTPServer(('localhost', port), CORSHTTPRequestHandler).serve_forever()
