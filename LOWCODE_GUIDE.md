# Low-code build guide: Stock Withdrawal Checker in Power Apps (canvas app)

IMPORTANT: these formulas were NOT executed by the AI assistant (it cannot open Power Apps).
You must build and run them yourself and record what you actually observe. If a formula fails a test,
that is a real finding: write it down, fix it, and note the debugging time.

Free route: sign in at make.powerapps.com with your university Microsoft 365 account
(you are already signed in to Teams with one) or use the free Developer Plan. Do not buy anything.
If Power Apps is blocked for your account, record that as a platform restriction and use
Google AppSheet or Glide instead (same fields, same rules); tell the assistant if you need the rules rewritten.

## 1. Create the app (record start time for "setup")
1. make.powerapps.com -> Create -> Blank app -> Blank canvas app, name "StockChecker", Tablet format.
2. Insert four Text input controls and rename them: txtItem, txtOnHand, txtReorder, txtWithdraw.
   Add a Label above each (Item name / On hand / Reorder level / Withdraw).
3. Insert a Button named btnCheck, Text = "Check".
4. Insert a Label named lblResult, Text = varResult. (Optional: Color = If(StartsWith(varResult,"ERROR"), Red, DarkGreen).)
5. Set each text input's Default property to "" (empty) so tests start clean.

## 2. btnCheck.OnSelect (paste this exact formula)
```
Set(varResult, "");
With(
    { it: Trim(txtItem.Text), oh: Trim(txtOnHand.Text), rl: Trim(txtReorder.Text), wd: Trim(txtWithdraw.Text) },
    If(
        !IsMatch(it, "^[A-Za-z0-9 _.\-]{1,40}$"),
            Set(varResult, "ERROR: item must be 1-40 characters: letters, digits, space, - _ ."),
        !IsMatch(oh, "^[0-9]{1,5}$") || Value(oh) > 10000,
            Set(varResult, "ERROR: on_hand must be a whole number 0-10000"),
        !IsMatch(rl, "^[0-9]{1,5}$") || Value(rl) > 10000,
            Set(varResult, "ERROR: reorder_level must be a whole number 0-10000"),
        !IsMatch(wd, "^[0-9]{1,5}$") || Value(wd) < 1 || Value(wd) > 10000,
            Set(varResult, "ERROR: withdraw must be a whole number 1-10000"),
        Value(wd) > Value(oh),
            Set(varResult, "ERROR: insufficient stock: cannot withdraw more than on hand"),
        Set(varResult,
            it & ": " & Text(Value(oh) - Value(wd)) & " left - " &
            If(Value(oh) - Value(wd) = 0, "OUT_OF_STOCK",
               Value(oh) - Value(wd) <= Value(rl), "REORDER", "OK"))
    )
)
```
Notes: the order of checks matches app.py (item, on_hand, reorder_level, withdraw, then the stock rule).
If `||` ever evaluates Value() on non-numeric text and shows an error banner, record it as a defect and
wrap the check, e.g. `If(IsMatch(oh,"^[0-9]{1,5}$"), Value(oh) > 10000, true)`.

## 3. Run the 11 common cases (File -> Save, then press Play / F5)
For each case in the report's test table: type the four inputs, press Check, copy lblResult exactly
into the "Low-code observed" column, mark Pass/Fail against the Expected column.
- Take ONE screenshot of the app showing a REORDER result and ONE showing an ERROR result.
- Case TC11 (repeated operation): press Check twice with the same input; the text must not change.
- Never count mocked/simulated behaviour as a pass. This app has none, so say so in the report.

## 4. Measure (use a stopwatch / phone timer, minutes)
- Setup: from opening make.powerapps.com until the blank canvas shows.
- Implementation: building controls + pasting the formula.
- Debugging: time spent fixing anything that failed a case.
- Testing: time spent running the 11 cases.
Do the same honest estimate for the code-based version (reading/running app.py and the tests yourself).

## 5. Export for submission
File -> Save as -> "This computer" gives a .msapp file. Include it with your source files.
Record platform restrictions you hit (e.g. premium connectors, no Git diff, no unit-test runner in the free tier).
