import hashlib, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

PRODUCTS = [{"id": 1, "name": "Desk lamp", "price": 39.0}]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/products":
            body = json.dumps(PRODUCTS).encode()
            etag = '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
            headers = {"Cache-Control": "no-cache", "ETag": etag}
            if self.headers.get("If-None-Match") == etag:
                self.send_response(304)
                for k, v in headers.items(): self.send_header(k, v)
                self.end_headers()
                return
            self.send_response(200)
            for k, v in headers.items(): self.send_header(k, v)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/static/app.3f9a1c.js"):
            body = b"console.log('hi')"
            self.send_response(200)
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, *args): pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"

def get(path, etag=None):
    req = Request(base + path, headers={"If-None-Match": etag} if etag else {})
    try:
        with urlopen(req) as r:
            return r.status, r.headers, r.read()
    except HTTPError as e:
        return e.code, e.headers, b""

status, h, body = get("/api/products")
print(status, h["Cache-Control"], h["ETag"], f"{len(body)} bytes")
status, h, body = get("/api/products", etag=h["ETag"])
print(status, h["Cache-Control"], h["ETag"], f"{len(body)} bytes")

PRODUCTS[0]["price"] = 35.0
status, h2, body = get("/api/products", etag=h["ETag"])
print(status, h2["ETag"], f"{len(body)} bytes")

status, h, _ = get("/static/app.3f9a1c.js")
print(status, h["Cache-Control"])
server.shutdown()
