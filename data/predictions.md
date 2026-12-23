# Predictions

Each time Mailroom uses something new, I predict what it does before it runs.

| Date | New piece | My prediction | What happened |
|---|---|---|---|
| 2026-12-04 | `from mailroom import count_subscribers, count_by_group` | Not sure | With no `mailroom.py` yet, `checks.py` stopped at line 1: `ModuleNotFoundError: No module named 'mailroom'`. With placeholder functions in `mailroom.py`, the import worked and the first check failed: `AssertionError: total should be 24`. |
| 2026-12-04 | `print(sys.argv)` run as `uv run mailroom.py subscribers` | The arguments sent during the run | Printed `['mailroom.py', 'subscribers']`: a list of the file name, then the words typed after it. |
| 2026-12-24 | `date.fromisoformat("2026-03-05") - timedelta(days=10)` | `2026-02-23` | Printed `2026-02-23`. The prediction was right. |
| 2026-12-24 | `sys.exit(1)` between `print("one")` and `print("two")` | No prediction given | Printed `one` and stopped, so `two` never printed. The exit code was 1. |
