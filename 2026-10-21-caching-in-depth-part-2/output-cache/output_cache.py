import json, threading, time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

class OutputCache:
    """Caches whole responses by path + query, with expiry and tag eviction."""
    def __init__(self):
        self.entries: dict = {}
        self.by_tag = defaultdict(set)
        self.lock = threading.Lock()

    def cached(self, seconds: float, tags: tuple = ()):
        def decorator(handler_fn):
            def wrapper(req: BaseHTTPRequestHandler):
                key = req.path
                with self.lock:
                    hit = self.entries.get(key)
                if hit and hit[0] > time.monotonic():
                    return hit[1]
                body = handler_fn(req)
                with self.lock:
                    self.entries[key] = (time.monotonic() + seconds, body)
                    for t in tags:
                        self.by_tag[t].add(key)
                return body
            return wrapper
        return decorator

    def evict_by_tag(self, tag: str) -> None:
        with self.lock:
            for key in self.by_tag.pop(tag, set()):
                self.entries.pop(key, None)

cache = OutputCache()
state = {"price": 39.0, "handler_runs": 0}

@cache.cached(seconds=600, tags=("catalog",))
def list_products(req) -> bytes:
    state["handler_runs"] += 1
    page = req.path.partition("page=")[2] or "1"
    return json.dumps({"page": int(page), "price": state["price"]}).encode()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/products"):
            self.reply(200, list_products(self))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path.startswith("/products/1/price/"):
            state["price"] = float(self.path.rsplit("/", 1)[1])
            cache.evict_by_tag("catalog")
            self.reply(204, b"")

    def reply(self, status, body):
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args): pass

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
get = lambda p: urlopen(base + p).read().decode()

print(get("/products?page=1"), " handler runs:", state["handler_runs"])
print(get("/products?page=1"), " handler runs:", state["handler_runs"])
print(get("/products?page=2"), " handler runs:", state["handler_runs"])
urlopen(Request(base + "/products/1/price/29", method="POST"))
print(get("/products?page=1"), " handler runs:", state["handler_runs"])
server.shutdown()
