"""Run the common cases against a chosen version and print a table.
Usage: python tests/run_cases.py v1|v2
"""
import importlib.util, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from cases import CASES


def load(version):
    path = os.path.join(ROOT, "baseline_v1", "app_v1.py") if version == "v1" else os.path.join(ROOT, "app.py")
    spec = importlib.util.spec_from_file_location("target", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def observe(mod, inputs):
    try:
        r = mod.check_stock(*inputs)
    except Exception as e:                      # a crash is a failed test, not a skipped one
        return f"CRASH({type(e).__name__})"
    if not r["ok"]:
        return "REJECTED"
    return f"{r['status']}:{r['remaining']}"


def main(version):
    mod = load(version)
    start = time.perf_counter()
    passed = 0
    print(f"Version: {version}")
    print(f"{'ID':<5}{'Category':<19}{'Inputs':<38}{'Expected':<16}{'Observed':<18}Result")
    for cid, cat, inputs, expected in CASES:
        obs = observe(mod, inputs)
        ok = obs == expected
        passed += ok
        print(f"{cid:<5}{cat:<19}{str(inputs):<38}{expected:<16}{obs:<18}{'PASS' if ok else 'FAIL'}")
    # TC11 repeated operation: no hidden state
    a = observe(mod, ("Brake pads", "10", "5", "6"))
    b = observe(mod, ("Brake pads", "10", "5", "6"))
    ok = a == b == "REORDER:4"
    passed += ok
    print(f"{'TC11':<5}{'Repeated op':<19}{'same input twice':<38}{'identical':<16}{a+' / '+b:<18}{'PASS' if ok else 'FAIL'}")
    total = len(CASES) + 1
    print(f"\n{passed}/{total} passed in {(time.perf_counter()-start)*1000:.2f} ms")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "v2"))
