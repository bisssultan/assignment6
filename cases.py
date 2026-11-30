"""Common test suite: the SAME 10 cases are used for the code-based and low-code versions.
Each case: id, category, inputs (item, on_hand, reorder_level, withdraw), expected outcome.
Expected outcome format: 'OK:<remaining>' | 'REORDER:<remaining>' | 'OUT_OF_STOCK:0' | 'REJECTED'
"""
CASES = [
    ("TC01", "Normal",            ("Brake pads", "20", "5", "3"),   "OK:17"),
    ("TC02", "Normal",            ("Brake pads", "10", "5", "6"),   "REORDER:4"),
    ("TC03", "Boundary",          ("Brake pads", "10", "5", "5"),   "REORDER:5"),       # remaining == reorder level
    ("TC04", "Boundary",          ("Brake pads", "5", "2", "5"),    "OUT_OF_STOCK:0"),  # remaining == 0
    ("TC05", "Invalid (rule)",    ("Brake pads", "5", "2", "6"),    "REJECTED"),        # withdraw > on hand
    ("TC06", "Invalid (type)",    ("Oil filter", "abc", "2", "1"),  "REJECTED"),        # non-numeric
    ("TC07", "Invalid (range)",   ("Oil filter", "10", "2", "-3"),  "REJECTED"),        # negative withdrawal
    ("TC08", "Invalid (missing)", ("", "10", "2", "1"),             "REJECTED"),        # empty item name
    ("TC09", "Boundary",          ("Oil filter", "10", "2", "0"),   "REJECTED"),        # zero withdrawal
    ("TC10", "Boundary (max)",    ("Bolt M8", "10001", "2", "1"),   "REJECTED"),        # above 10000 limit
]
# TC11 (repeated operation) is a separate stateless check in run_cases.py: same input twice -> same output.
