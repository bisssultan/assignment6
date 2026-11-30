"""Safe runtime (DAST-style) checks against OUR OWN server on localhost only.
Usage: python tests/dast_check.py v1|v2
Starts the chosen version as a subprocess, sends probe requests, prints evidence, stops the server.
"""
import http.client, os, socket, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
version = sys.argv[1]
script = os.path.join(ROOT, "baseline_v1", "app_v1.py") if version == "v1" else os.path.join(ROOT, "app.py")
args = [sys.executable, "-I", script] + ([] if version == "v1" else ["--serve"])
srv = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
time.sleep(1.0)


def get(path, timeout=3):
    try:
        c = http.client.HTTPConnection("127.0.0.1", 8000, timeout=timeout)
        c.request("GET", path)
        r = c.getresponse()
        body = r.read().decode("utf-8", "replace")
        return r.status, dict(r.getheaders()), body
    except Exception as e:
        return None, {}, f"<<{type(e).__name__}: no HTTP response>>"


def show(label, path):
    st, hdr, body = get(path)
    snippet = body.replace("\n", " ")[:90]
    print(f"{label:<38} status={st}  body={snippet}")
    return st, hdr, body


try:
  print(f"=== DAST probes against {version} (localhost only) ===")
  xss = "/?item=%3Cscript%3Ealert(1)%3C/script%3E&on_hand=5&reorder_level=1&withdraw=1"
  st, hdr, body = show("F1  XSS payload in item (success)", xss)
  print("    -> raw <script> reflected unescaped:", "<script>alert(1)</script>" in body)
  st, hdr, body = show("F1b XSS payload (error branch)", "/?item=%3Cimg%20src%3Dx%3E&on_hand=1&reorder_level=1&withdraw=9")
  print("    -> raw <img> reflected unescaped:", "<img src=x>" in body)
  show("F2  on_hand=abc", "/?item=a&on_hand=abc&reorder_level=1&withdraw=1")
  show("F3  missing params", "/?item=a")
  show("F4  blank item value", "/?item=&on_hand=5&reorder_level=1&withdraw=1")
  show("F5a withdraw=-3 (adds stock?)", "/?item=a&on_hand=5&reorder_level=1&withdraw=-3")
  show("F5b withdraw=0", "/?item=a&on_hand=5&reorder_level=1&withdraw=0")
  show("F5c on_hand=99999999", "/?item=a&on_hand=99999999&reorder_level=1&withdraw=1")
  show("F6  on_hand=1_000 (underscore)", "/?item=a&on_hand=1_000&reorder_level=1&withdraw=1")
  show("F7  5000-char item name", "/?item=" + "A" * 5000 + "&on_hand=5&reorder_level=1&withdraw=1")
  st, hdr, body = show("F8  rejection status code", "/?item=a&on_hand=1&reorder_level=0&withdraw=5")
  st, hdr, body = show("F12 headers on normal page", "/")
  print("    -> Content-Type:", hdr.get("Content-Type"), "| CSP:", hdr.get("Content-Security-Policy"),
        "| nosniff:", hdr.get("X-Content-Type-Options"))
  show("F13 duplicate on_hand params", "/?item=a&item=b&on_hand=5&on_hand=1&reorder_level=1&withdraw=1")

  # F10: which interface is the socket bound to? (read /proc/net/tcp; port 8000 = 0x1F40)
  bound = "unknown"
  try:
      for line in open("/proc/net/tcp").read().splitlines()[1:]:
          f = line.split()
          addr, port = f[1].split(":")
          if port == "1F40" and f[3] == "0A":          # 0A = LISTEN
              bound = {"00000000": "0.0.0.0 (ALL interfaces)", "0100007F": "127.0.0.1 (localhost only)"}.get(addr, addr)
  except OSError:
      pass
  print("F10 listening socket bound to:", bound)

  # F11: does one idle connection block other clients?
  idle = socket.create_connection(("127.0.0.1", 8000))
  t0 = time.time()
  st, _, _ = get("/", timeout=2)
  print(f"F11 request while another client idles: status={st} after {time.time()-t0:.1f}s "
        f"({'BLOCKED' if st is None else 'served'})")
  idle.close()

finally:
    srv.terminate()
    srv.wait(timeout=5)
