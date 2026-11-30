"""Stock Withdrawal Checker - BASELINE v1 (first AI-generated draft, preserved unchanged).

Feature: given an item, units on hand, reorder level and units to withdraw,
report whether the withdrawal is allowed and the resulting stock status.
Fictional data only.
"""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs


def check_stock(item, on_hand, reorder_level, withdraw):
    on_hand = int(on_hand)
    reorder_level = int(reorder_level)
    withdraw = int(withdraw)
    if withdraw > on_hand:
        return {"ok": False, "message": "Insufficient stock"}
    remaining = on_hand - withdraw
    if remaining == 0:
        status = "OUT_OF_STOCK"
    elif remaining <= reorder_level:
        status = "REORDER"
    else:
        status = "OK"
    return {"ok": True, "item": item, "remaining": remaining, "status": status}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        html = "<h1>Stock checker</h1>"
        if "item" in q:
            r = check_stock(q["item"][0], q["on_hand"][0], q["reorder_level"][0], q["withdraw"][0])
            if r["ok"]:
                html += f"<p>{r['item']}: {r['remaining']} left - {r['status']}</p>"
            else:
                html += f"<p>Error: {r['message']} for {q['item'][0]}</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode())


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
