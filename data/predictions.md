# Predictions

Each time Mailroom uses something new, I predict what it does before it runs.

| Date | New piece | My prediction | What happened |
|---|---|---|---|
| 2026-12-04 | `from mailroom import count_subscribers, count_by_group` | Not sure | With no `mailroom.py` yet, `checks.py` stopped at line 1: `ModuleNotFoundError: No module named 'mailroom'`. With placeholder functions in `mailroom.py`, the import worked and the first check failed: `AssertionError: total should be 24`. |
| 2026-12-04 | `print(sys.argv)` run as `uv run mailroom.py subscribers` | The arguments sent during the run | Printed `['mailroom.py', 'subscribers']`: a list of the file name, then the words typed after it. |
| 2026-12-24 | `date.fromisoformat("2026-03-05") - timedelta(days=10)` | `2026-02-23` | Printed `2026-02-23`. The prediction was right. |
| 2026-12-24 | `sys.exit(1)` between `print("one")` and `print("two")` | No prediction given | Printed `one` and stopped, so `two` never printed. The exit code was 1. |
| 2026-12-24 | `[project.scripts]` with `mailroom = "mailroom.commands:main"`, run as `uv run mailroom subscribers` | Not sure | With no `[build-system]` in `pyproject.toml` yet, it stopped: ``error: Failed to spawn: `mailroom` ``, `Caused by: program not found`. The exit code was 2. |
| 2026-12-24 | `[build-system]` with `hatchling`, then `uv run mailroom subscribers` again | It will work | uv built and installed `mailroom`, then the command printed the same subscriber counts as before the move. The prediction was right. |
| 2026-12-24 | `@dataclass` on `class Subscriber`, then `print(ayesha.group)` and `print(ayesha)` | Not sure | Printed `tea-curious`, then `Subscriber(first_name='Ayesha', group='tea-curious')`. |
| 2026-12-24 | `class Issue` with `__init__`, `self` and a method `shout`, then `print(issue.body)`, `print(issue.shout("!"))` and `print(issue.subject)` | Not sure | Printed `Hi there`, then `Tea news!`, then `Tea news`. |
| 2026-12-24 | `body.replace("{{first_name}}", "Ayesha")` saved as `named`, then `print(named)` and `print(body)` | Not sure | Printed `Hi Ayesha, welcome. Bye Ayesha! {{unsubscribe_url}}`, then `Hi {{first_name}}, welcome. Bye {{first_name}}! {{unsubscribe_url}}`. |
| 2026-12-24 | `EmailStr`, a `date` field and `error.errors()` in a Pydantic model, checked with the emails `ayesha@example.com` and `ayesha` | Not sure | Printed `2027`, then `('email',) value is not a valid email address: An email address must have an @-sign.` |
| 2026-12-24 | `@field_validator("joined_on", mode="before")` with `raise ValueError`, checked with `2026-11-02`, `1762041600` and `2026-13-02` | Not sure | Printed `2026-11-02`, then `Value error, must look like 2026-11-02`, then `Input should be a valid date or datetime, month value is outside expected range of 1-12`. |
| 2026-12-24 | `date.today()`, then `print(today)` and `print(date.fromisoformat("2027-01-15") > today)` | `2026-12-24`, then `True` | Printed `2026-12-24`, then `True`. The prediction was right. |
| 2026-12-24 | `except FileNotFoundError` around reading `data/no-such-file.csv`, with `print("one")` after the read, `print("two")` in the `except` and `print("three")` after it | `two`, `three` | Printed `two`, then `three`. The prediction was right. |
| 2026-12-24 | `json.dumps`, `Path.mkdir` and `Path.write_text`, saving `{"to": "ayesha.khan@example.com", "page": 2, "subject": None}` to `practice/entry.json`, then printing the file | Not sure | Printed `{"to": "ayesha.khan@example.com", "page": 2, "subject": null}`. |
| 2026-12-24 | `os.environ.get("RESEND_API_URL", "http://localhost:4000")`, printed before and after `os.environ["RESEND_API_URL"] = "http://localhost:5000"` | Not sure | Printed `http://localhost:4000`, then `http://localhost:5000`. |
| 2026-12-24 | `httpx.post` to `http://localhost:4000/emails` with `json=` and `headers=`, then `print(response.status_code)` and `print(response.json())` | Not sure | The practice server was not running, so it stopped before the first print: `httpx.ConnectError: [WinError 10061] No connection could be made because the target machine actively refused it`. |
