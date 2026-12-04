# Predictions

Each time Mailroom uses something new, I predict what it does before it runs.

| Date | New piece | My prediction | What happened |
|---|---|---|---|
| 2026-12-04 | `from mailroom import count_subscribers, count_by_group` | Not sure | With no `mailroom.py` yet, `checks.py` stopped at line 1: `ModuleNotFoundError: No module named 'mailroom'`. With placeholder functions in `mailroom.py`, the import worked and the first check failed: `AssertionError: total should be 24`. |
