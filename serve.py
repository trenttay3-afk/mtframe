#!/usr/bin/env python3
"""Local preview that resolves URLs the way GitHub Pages does.

The site links to clean URLs (/about, /galleries/weddings), which plain
`python -m http.server` can't serve. This maps /about to about.html,
/galleries/ to galleries/index.html, and unknown paths to 404.html.

    python3 serve.py            # http://127.0.0.1:8765
"""
import http.server, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class PagesHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def send_head(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        local = self.translate_path(path)
        if not os.path.exists(local) and os.path.exists(local + ".html"):
            self.path = path + ".html"
        elif not os.path.exists(local):
            self.path = "/404.html"
        return super().send_head()


if __name__ == "__main__":
    print(f"Serving {ROOT} at http://127.0.0.1:{PORT}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), PagesHandler).serve_forever()
