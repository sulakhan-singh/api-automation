"""In-memory local REST API for repeatable product tests."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread, Lock
from urllib.parse import urlparse
import json

class Store:
    def __init__(self):
        self.items = {}
        self.next_id = 1
        self.lock = Lock()

def make_server(port=0):
    store = Store()
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, data):
            body = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def body(self):
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if size < 1 or size > 65536:
                    return None
                value = json.loads(self.rfile.read(size))
                return value if isinstance(value, dict) else None
            except (ValueError, UnicodeError):
                return None

        def item_id(self):
            parts = urlparse(self.path).path.strip("/").split("/")
            if len(parts) == 2 and parts[0] == "products" and parts[1].isdigit():
                return int(parts[1])
            return None

        def do_GET(self):
            with store.lock:
                if self.path == "/products":
                    return self.respond(200, list(store.items.values()))
                item = store.items.get(self.item_id())
                return self.respond(200, item) if item else self.respond(404, {"error": "not found"})

        def update(self, partial=False):
            data = self.body()
            if data is None:
                return self.respond(400, {"error": "JSON object required"})
            if not partial or "name" in data:
                if not isinstance(data.get("name"), str) or not 1 <= len(data["name"]) <= 80:
                    return self.respond(400, {"error": "valid name required"})
            if not partial or "quantity" in data:
                if type(data.get("quantity")) is not int or not 0 <= data["quantity"] <= 100:
                    return self.respond(400, {"error": "quantity must be 0..100"})
            with store.lock:
                if self.command == "POST" and self.path == "/products":
                    ident = store.next_id
                    store.next_id += 1
                    item = {"id": ident}
                    store.items[ident] = item
                elif self.command in ("PUT", "PATCH") and self.item_id() in store.items:
                    item = store.items[self.item_id()]
                else:
                    return self.respond(404, {"error": "not found"})
                for key in ("name", "quantity"):
                    if key in data:
                        item[key] = data[key]
                return self.respond(201 if self.command == "POST" else 200, item)

        def do_POST(self): self.update()
        def do_PUT(self): self.update()
        def do_PATCH(self): self.update(partial=True)
        def do_DELETE(self):
            with store.lock:
                item = store.items.pop(self.item_id(), None)
                return self.respond(200, {"deleted": item["id"]}) if item else self.respond(404, {"error": "not found"})

        def log_message(self, format, *args): pass
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)

def start_api():
    server = make_server()
    Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"

if __name__ == "__main__":
    server = make_server(8766)
    print("Local API: http://127.0.0.1:8766/products", flush=True)
    server.serve_forever()

