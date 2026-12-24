#!/usr/bin/env python3
"""Local HTTP preview server for 守住你的好奇心 IP母版 v1.0 (with HTTP Range support for MP4 playback)."""
import os
import re
import sys
import mimetypes
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765


class RangeHTTPRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path) or not os.path.isfile(path):
            return super().send_head()

        range_header = self.headers.get("Range")
        if not range_header:
            return super().send_head()

        m = re.match(r"bytes=(\d*)-(\d*)", range_header.strip())
        if not m:
            return super().send_head()

        file_size = os.path.getsize(path)
        start_str, end_str = m.group(1), m.group(2)
        if start_str == "" and end_str == "":
            return super().send_head()
        if start_str == "":
            length = int(end_str)
            start = max(0, file_size - length)
            end = file_size - 1
        else:
            start = int(start_str)
            end = int(end_str) if end_str else file_size - 1
            end = min(end, file_size - 1)

        if start > end or start >= file_size:
            self.send_error(416, "Requested Range Not Satisfiable")
            return None

        ctype = self.guess_type(path)
        f = open(path, "rb")
        f.seek(start)
        self._range_len = end - start + 1
        self.send_response(206)
        self.send_header("Content-type", ctype)
        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Content-Length", str(self._range_len))
        self.send_header("Last-Modified", self.date_time_string(os.path.getmtime(path)))
        self.end_headers()
        return f

    def copyfile(self, source, outputfile):
        remaining = getattr(self, "_range_len", None)
        if remaining is None:
            return super().copyfile(source, outputfile)
        self._range_len = None
        bufsize = 64 * 1024
        while remaining > 0:
            chunk = source.read(min(bufsize, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    mimetypes.add_type("video/mp4", ".mp4")
    mimetypes.add_type("model/gltf-binary", ".glb")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), RangeHTTPRequestHandler)
    print(f"Serving {ROOT} at http://127.0.0.1:{PORT}/", flush=True)
    server.serve_forever()
