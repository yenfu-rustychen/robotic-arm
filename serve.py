# Serves this folder at http://localhost:8080 (or the port given), answering HTTP range requests.
# Browsers can only seek inside a video when the server answers ranges; python -m http.server does not,
# so the scroll-driven film at the top of the front page could never move. Run: python serve.py 8080
import os, re, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

class RangeHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")   # always ask again, so edited pages show up
        super().end_headers()
    def send_head(self):
        self.range = None
        m = re.match(r"bytes=([0-9]*)-([0-9]*)$", self.headers.get("Range", ""))
        path = self.translate_path(self.path)
        if not m or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path); a, b = m.groups()
        if a == "":
            start, end = max(0, size - int(b or 0)), size - 1
        else:
            start, end = int(a), (min(int(b), size - 1) if b else size - 1)
        if start >= size or start > end:
            self.send_response(416)
            self.send_header("Content-Range", "bytes */%d" % size)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        f = open(path, "rb"); f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Last-Modified", self.date_time_string(os.stat(path).st_mtime))
        self.end_headers()
        self.range = (start, end)
        return f
    def copyfile(self, src, dst):
        if not self.range:
            return super().copyfile(src, dst)
        left = self.range[1] - self.range[0] + 1
        while left > 0:
            chunk = src.read(min(1 << 16, left))
            if not chunk: break
            dst.write(chunk); left -= len(chunk)
    def log_message(self, fmt, *args):
        pass   # quiet: a video player asks for hundreds of ranges

class Server(ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address):
        import sys as _s
        err = _s.exc_info()[1]
        if isinstance(err, (ConnectionError, TimeoutError)):
            return   # the browser dropped a video request it no longer needs; normal
        super().handle_error(request, client_address)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("Robotic Arm site at http://localhost:%d  (close this window to stop it)" % port)
    Server(("", port), RangeHandler).serve_forever()
