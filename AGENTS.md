# Mailroom

Mailroom is a command-line tool for one newsletter: **VoiceOps Voice Workers**.
It reads the subscribers, checks an issue, and sends it to a practice mail server.

## Rules

- Use uv for everything (`uv run`, `uv add`, `uv sync`). Do not use pip or call python directly.
- Never use a real person's email address. Use `@example.com` addresses, and `@resend.dev` addresses for practice sends.
- Commit and push after every step.
- Never put secrets (API keys, passwords) in code or commits. Keep them in a `.env` file, which git ignores.
- The key and the address come from the environment (`RESEND_API_KEY` and `RESEND_API_URL`).
- Sending works only against localhost.
- Behaviors first: I give the expected answers. You write them as pytest tests in `test_mailroom.py`, one test per behavior, each named for the behavior it checks. Run them with `uv run pytest` and show me them failing, then write the code that makes them pass.
- I decide the test cases and their answers. Never change an expected answer to make a test pass.
- One module per job. Only the commands module prints.
- Pass `Subscriber` and `Issue` objects around, never raw rows or raw text.
- Data from outside goes through the model before any code uses it.
- Every function has type hints, and pyright must be clean (`uv run pyright`).
- Never read today's date inside the logic. Pass the run date in.
- Report every problem with its row.
- No traceback for a user's mistake.
- When something breaks, show me the full error before changing anything.

## How I learn

- I am new to Python. I have completed up to **14.7** of https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/ and I update this number as I learn.
- Write only with what I have learned. If something new would really help, stop and tell me its name in one line. I decide.
- When the code uses something new, show me that piece first and ask me to predict what it does. Stay quiet while I guess. Then run it, and explain a line only when I ask.
- After each prediction, add a row to `data/predictions.md`: the date, the new piece, my prediction, and what happened when it ran.
