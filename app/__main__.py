"""CLI and lightweight HTTP entrypoint for the orders application."""
import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys

from app.orders import order_total, parse_orders

DEFAULT_LINES = ["1,pen,10,1.50", "2,book,2,12.00"]


def summarize_orders(lines):
    """Parse CSV order lines and return parsed orders with line and grand totals."""
    orders = parse_orders(lines)
    items = [{**order, "total": order_total(order)} for order in orders]
    grand_total = round(sum(item["total"] for item in items), 2)
    return {"orders": items, "grand_total": grand_total}


class OrderRequestHandler(BaseHTTPRequestHandler):
    """Serve health checks and order calculations over HTTP."""

    def _send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return
        if self.path == "/":
            self._send_json(HTTPStatus.OK, summarize_orders(DEFAULT_LINES))
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self):
        if self.path != "/orders":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw) if raw.strip() else {}
            lines = payload.get("lines")
            if not isinstance(lines, list) or not all(
                isinstance(line, str) for line in lines
            ):
                raise ValueError("JSON body must contain a 'lines' list of strings")
            self._send_json(HTTPStatus.OK, summarize_orders(lines))
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def log_message(self, format, *args):
        # Keep stdout clean for structured output during container runs.
        return


def run_server(host, port):
    """Start the HTTP server until interrupted."""
    server = ThreadingHTTPServer((host, port), OrderRequestHandler)
    print(f"Serving orders API on http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main(argv=None):
    """Run the orders CLI or HTTP server."""
    parser = argparse.ArgumentParser(description="Parse orders and compute totals.")
    parser.add_argument(
        "--line",
        action="append",
        dest="lines",
        help="Order line formatted as 'id,item,qty,price' (repeatable).",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Run as an HTTP server.",
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind when using --serve.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind when using --serve.",
    )
    args = parser.parse_args(argv)

    if args.serve:
        run_server(args.host, args.port)
        return 0

    lines = args.lines if args.lines else DEFAULT_LINES
    try:
        summary = summarize_orders(lines)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
