# Stock Withdrawal Checker (Assignment 6 - Software Engineering)

Fictional-data demo: given an item, units on hand, reorder level and units to withdraw,
reports REJECTED, OK, REORDER or OUT_OF_STOCK. Standard library only (Python 3.9+, tested on 3.13).

## Run
    python app.py "Brake pads" 10 5 6        # CLI  -> Brake pads: 4 left - REORDER
    python app.py --serve                    # web form on http://127.0.0.1:8000/?item=Brake+pads&on_hand=10&reorder_level=5&withdraw=6

## Test
    pip install pytest                       # only needed for the pytest suite
    python -m pytest tests -q                # 23 tests
    python tests/run_cases.py v1             # baseline draft: 6/11 pass
    python tests/run_cases.py v2             # final version:  11/11 pass
    python tests/dast_check.py v2            # safe localhost-only runtime probes

## Layout
    app.py                  final version (validate -> evaluate -> render)
    baseline_v1/app_v1.py   first AI draft, preserved unchanged for comparison
    tests/                  common cases, pytest suite, DAST probe script
    lowcode/                low-code build guide (Power Apps) and formulas

No secrets, no real personal data, no third-party dependencies.
