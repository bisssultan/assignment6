"""pytest suite for the final version (app.py). Run: python -m pytest tests -q"""
import os, sys
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import app
from cases import CASES


def observe(inputs):
    r = app.check_stock(*inputs)
    return "REJECTED" if not r["ok"] else f"{r['status']}:{r['remaining']}"


@pytest.mark.parametrize("cid,cat,inputs,expected", CASES)
def test_common_cases(cid, cat, inputs, expected):
    assert observe(inputs) == expected


def test_repeated_operation_is_stateless():
    args = ("Brake pads", "10", "5", "6")
    assert app.check_stock(*args) == app.check_stock(*args)


# --- regression tests added after the agentic review (see report, Task 05/06) ---
def test_html_output_escapes_markup():                       # finding F1: reflected XSS
    result = app.check_stock("<script>alert(1)</script>", "10", "2", "1")
    assert "<script>" not in app.render_html(result)

def test_html_output_escapes_in_success_path():
    out = app.render_html({"ok": True, "item": "<b>x</b>", "remaining": 1, "status": "OK"})
    assert "<b>" not in out and "&lt;b&gt;" in out

@pytest.mark.parametrize("bad", ["1e3", "3.5", " ", "٣", "+5", "0x10", "10 20"])   # F3: odd numeric formats
def test_rejects_odd_numeric_strings(bad):
    assert app.check_stock("Bolt", bad, "1", "1")["ok"] is False

def test_error_message_names_the_field():                    # error feedback requirement
    r = app.check_stock("Bolt", "abc", "1", "1")
    assert any("on_hand" in e for e in r["errors"])

def test_none_inputs_do_not_crash():
    assert app.check_stock(None, None, None, None)["ok"] is False

def test_validate_and_evaluate_are_separate_layers():
    clean, errors = app.validate("Bolt", "5", "1", "2")
    assert errors == [] and app.evaluate(clean)["remaining"] == 3
