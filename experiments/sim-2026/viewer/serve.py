"""LOCAL-ONLY server for the 2026 viewer: http://127.0.0.1:5191/  (this Mac only; never published).

Serves only the viewer folder, the map libraries already in site/web/node_modules and the lab's basemap
tiles, with HTTP range requests (the basemap .pmtiles file needs them).
Run: site/pipeline/.venv/bin/python experiments/sim-2026/viewer/serve.py
"""
import http.server, os, re
from pathlib import Path

LAB = Path(__file__).resolve().parents[3]
PORT = 5191
ALLOWED = {  # url prefix -> folder
    "/lib/maplibre/": LAB / "site/web/node_modules/maplibre-gl/dist",
    "/lib/pmtiles/": LAB / "site/web/node_modules/pmtiles/dist",
    "/lib/basemaps/": LAB / "site/web/node_modules/@protomaps/basemaps/dist",
    "/tiles/": LAB / "site/web/public/tiles",
    "/": Path(__file__).resolve().parent,
}
TYPES = {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".html": "text/html; charset=utf-8",
         ".json": "application/json", ".bin": "application/octet-stream", ".pmtiles": "application/octet-stream",
         ".map": "application/json"}


class H(http.server.BaseHTTPRequestHandler):
    def resolve(self):
        path = self.path.split("?")[0]
        if path == "/": path = "/index.html"
        for pre, folder in ALLOWED.items():
            if path.startswith(pre):
                f = (folder / path[len(pre):]).resolve()
                if folder.resolve() in f.parents and f.is_file() and f.suffix in TYPES and f.name != "serve.py":
                    return f
        return None

    def do_GET(self, head=False):
        f = self.resolve()
        if not f: self.send_error(404); return
        size = f.stat().st_size
        m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        a, b = (int(m[1]), int(m[2]) if m[2] else size - 1) if m else (0, size - 1)
        b = min(b, size - 1)
        self.send_response(206 if m else 200)
        self.send_header("Content-Type", TYPES[f.suffix]); self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1)); self.send_header("Cache-Control", "no-store")
        if m: self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        self.end_headers()
        if head: return
        with open(f, "rb") as fh:
            fh.seek(a); left = b - a + 1
            while left > 0:
                chunk = fh.read(min(1 << 20, left))
                if not chunk: break
                self.wfile.write(chunk); left -= len(chunk)

    def do_HEAD(self): self.do_GET(head=True)

    def log_message(self, *a): pass


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    print(f"2026 viewer (this Mac only): http://127.0.0.1:{PORT}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
