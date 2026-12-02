#!/usr/bin/env python3
"""Local preview that behaves like GitHub Pages: /privacy serves privacy.html, missing pages serve 404.html.

Run:  python3 tools/preview.py 8796                    the site (public/)
      python3 tools/preview.py 8798 design/preview     the saved options
"""
import http.server, os, sys

ROOT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public')

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def send_head(self):
        path = self.translate_path(self.path)
        if not os.path.exists(path) and os.path.exists(path + '.html'):
            self.path = self.path.split('?')[0].split('#')[0] + '.html'
        elif not os.path.exists(path):
            body = open(os.path.join(ROOT, '404.html'), 'rb').read()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            import io
            return io.BytesIO(body)
        return super().send_head()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8796
    http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
