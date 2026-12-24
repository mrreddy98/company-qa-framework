"""Stand-in for your backend, so that this example runs. Do not copy it to your project.

    python service.py up | restart | pause-store | resume-store | down

`up` starts an API on port 8099 and the order store it depends on, on port 8098.
"""

import contextlib
import json
import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORTS = {"api": 8099, "store": 8098}
RUN_DIR = Path(__file__).parent / ".run"


def order_total(lines: object) -> int:
    """The same rules as in every other example; see recipes/python/example/orders/pricing.py."""
    if not isinstance(lines, list) or not lines:
        raise ValueError("order has no lines")
    subtotal = 0
    for line in lines:
        price, quantity = line.get("unit_price_cents"), line.get("quantity")
        if type(price) is not int or type(quantity) is not int:
            raise ValueError("money and quantity must be whole numbers")
        if not 1 <= quantity <= 999:
            raise ValueError("quantity must be 1 to 999")
        if not 0 <= price <= 10_000_000:
            raise ValueError("unit price must be 0 to 10000000 cents")
        subtotal += price * quantity
    return subtotal if subtotal < 10_000 else subtotal - (subtotal * 10 + 50) // 100


class Handler(BaseHTTPRequestHandler):
    def reply(self, status: int, body: object) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        with contextlib.suppress(BrokenPipeError):  # the caller stopped waiting
            self.wfile.write(payload)

    def log_message(self, *_: object) -> None:
        pass


class Store(Handler):
    def do_GET(self) -> None:
        if self.path == "/orders/1":
            self.reply(200, {"id": 1, "total_cents": 9_004})
        else:
            self.reply(404, {"detail": "order not found"})


class Api(Handler):
    def do_GET(self) -> None:
        if self.path == "/health/ready":
            return self.reply(200, {"status": "ready"})
        try:
            url = f"http://127.0.0.1:{PORTS['store']}{self.path}"
            with urllib.request.urlopen(url, timeout=1) as response:
                self.reply(200, json.load(response))
        except urllib.error.HTTPError as error:
            self.reply(error.code, {"detail": "order not found"})
        except OSError:  # includes a timeout
            self.reply(503, {"detail": "order store unavailable"})

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            self.reply(200, {"total_cents": order_total(body.get("lines"))})
        except ValueError as error:
            self.reply(400, {"detail": str(error)})


def start(role: str) -> None:
    RUN_DIR.mkdir(exist_ok=True)
    process = subprocess.Popen([sys.executable, __file__, role], start_new_session=True)
    (RUN_DIR / role).write_text(str(process.pid))


def send(role: str, signal_number: int) -> None:
    os.kill(int((RUN_DIR / role).read_text()), signal_number)


def main(command: str) -> None:
    match command:
        case "api" | "store":
            handler = Api if command == "api" else Store
            ThreadingHTTPServer(("127.0.0.1", PORTS[command]), handler).serve_forever()
        case "up":
            start("store")
            start("api")
            time.sleep(1)
        case "restart":
            send("api", signal.SIGTERM)
            time.sleep(0.5)
            start("api")
        case "pause-store":
            send("store", signal.SIGSTOP)
        case "resume-store":
            send("store", signal.SIGCONT)
        case "down":
            send("api", signal.SIGTERM)
            send("store", signal.SIGTERM)
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
