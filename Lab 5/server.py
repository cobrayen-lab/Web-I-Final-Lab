import errno
import webbrowser
from urllib.request import urlopen
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

ROOT = Path(__file__).resolve().parent
FLAG = "NISRA{UD2ZwrOsR42ywYCQ}"


class Lab(BaseHTTPRequestHandler):
    def page(self, template, status=200, **values):
        content = (ROOT / template).read_text(encoding="utf-8-sig")
        for key, value in values.items():
            content = content.replace("{{" + key + "}}", value)
        mime = "text/css" if template.endswith(".css") else "text/html"
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.page("index.html", message="")
        elif self.path == "/style.css":
            self.page("style.css")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/demo":
            # Public demonstration button, independent of the password exercise.
            self.page("result.html", flag=FLAG)
        elif self.path == "/verify":
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self.send_error(400)
            if not 0 <= size <= 4096:
                return self.send_error(413)
            fields = parse_qs(self.rfile.read(size).decode("utf-8", "replace"))
            if fields.get("password") == ["cobra_admin_2026"]:
                self.page("result.html", flag=FLAG)
            else:
                self.page("index.html", 403, message="Access Denied!")
        else:
            self.send_error(404)


def launch():
    address = ("127.0.0.1", 8505)
    url = "http://127.0.0.1:8505/"
    try:
        server = ThreadingHTTPServer(address, Lab)
    except OSError as error:
        if error.errno not in (errno.EADDRINUSE, 10048):
            raise
        with urlopen(url, timeout=3) as response:
            if b"The Forbidden Room | NISRA Web I CTF" not in response.read(8192):
                raise RuntimeError("Port 8505 is in use by another application.") from error
        webbrowser.open(url)
        return
    with server:
        print(f"Lab 5: {url}", flush=True)
        webbrowser.open(url)
        server.serve_forever()


if __name__ == "__main__":
    launch()
