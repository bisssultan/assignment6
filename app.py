"""Stock Withdrawal Checker - FINAL (v2, after review fixes).

Feature contract
  Inputs : item (1-40 chars: letters, digits, space, - _ .), on_hand (int 0..10000),
           reorder_level (int 0..10000), withdraw (int 1..10000)
  Rules  : withdraw > on_hand            -> REJECTED (insufficient stock)
           on_hand - withdraw == 0        -> OUT_OF_STOCK
           remaining <= reorder_level     -> REORDER
           otherwise                      -> OK
  Output : result dict {ok, item, remaining, status} or {ok: False, errors: [...]}

Layers are kept separate: validate() -> evaluate() -> render_text()/render_html().
Fictional data only. Standard library only (no third-party dependencies).

Run CLI :  python app.py "Brake pads" 10 5 3
Run web :  python app.py --serve      (http://127.0.0.1:8000)
"""
import html
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

MAX_INT = 10_000
NAME_RE = re.compile(r"^[A-Za-z0-9 _.\-]{1,40}$")
MAX_QUERY_LEN = 512


# ---------- 1. input validation ----------
def _parse_int(label, raw, lo, hi, errors):
    raw = "" if raw is None else str(raw).strip()
    if not re.fullmatch(r"[0-9]{1,5}", raw):   # digits only: rejects "-1", "3.5", "abc", "1e3", ""
        errors.append(f"{label} must be a whole number {lo}-{hi}")
        return None
    value = int(raw)
    if not lo <= value <= hi:
        errors.append(f"{label} must be a whole number {lo}-{hi}")
        return None
    return value


def validate(item, on_hand, reorder_level, withdraw):
    """Return (clean_dict, errors). clean_dict is None when errors is non-empty."""
    errors = []
    item = "" if item is None else str(item).strip()
    if not NAME_RE.fullmatch(item):
        errors.append("item must be 1-40 characters: letters, digits, space, - _ .")
    oh = _parse_int("on_hand", on_hand, 0, MAX_INT, errors)
    rl = _parse_int("reorder_level", reorder_level, 0, MAX_INT, errors)
    wd = _parse_int("withdraw", withdraw, 1, MAX_INT, errors)
    if errors:
        return None, errors
    return {"item": item, "on_hand": oh, "reorder_level": rl, "withdraw": wd}, []


# ---------- 2. core logic (pure, no I/O) ----------
def evaluate(clean):
    if clean["withdraw"] > clean["on_hand"]:
        return {"ok": False, "errors": ["insufficient stock: cannot withdraw more than on hand"]}
    remaining = clean["on_hand"] - clean["withdraw"]
    if remaining == 0:
        status = "OUT_OF_STOCK"
    elif remaining <= clean["reorder_level"]:
        status = "REORDER"
    else:
        status = "OK"
    return {"ok": True, "item": clean["item"], "remaining": remaining, "status": status}


def check_stock(item, on_hand, reorder_level, withdraw):
    clean, errors = validate(item, on_hand, reorder_level, withdraw)
    if errors:
        return {"ok": False, "errors": errors}
    return evaluate(clean)


# ---------- 3. user-facing output ----------
def render_text(result):
    if result["ok"]:
        return f"{result['item']}: {result['remaining']} left - {result['status']}"
    return "ERROR: " + "; ".join(result["errors"])


def render_html(result):
    page = "<h1>Stock checker</h1>"
    if result is not None:
        page += "<p>" + html.escape(render_text(result)) + "</p>"   # escape ALL user-derived text
    return page


# ---------- web front end ----------
class Handler(BaseHTTPRequestHandler):
    timeout = 5   # seconds: drop idle/slow clients instead of holding a worker forever

    def do_GET(self):
        parsed = urlparse(self.path)
        result = None
        status = 200
        if len(parsed.query) > MAX_QUERY_LEN:
            result, status = {"ok": False, "errors": ["request too long"]}, 414
        elif parsed.query:
            q = parse_qs(parsed.query)
            get = lambda k: q.get(k, [""])[0]
            result = check_stock(get("item"), get("on_hand"), get("reorder_level"), get("withdraw"))
            status = 200 if result["ok"] else 400
        body = render_html(result).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):   # keep user input out of server logs
        pass


def main(argv):
    if argv[1:2] == ["--serve"]:
        ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()   # localhost only, one thread per request
        return 0
    if len(argv) != 5:
        print(__doc__)
        return 2
    result = check_stock(*argv[1:5])
    print(render_text(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
