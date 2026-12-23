import sys
from datetime import date, timedelta
from pathlib import Path


def subscriber_rows(path: str) -> list[list[str]]:
    text = Path(path).read_text(encoding="utf-8")
    lines = [line.strip() for line in text.split("\n") if line.strip() != ""]
    return [line.split(",") for line in lines if line != lines[0]]


def count_subscribers(path: str) -> int:
    total = 0
    for row in subscriber_rows(path):
        total += 1
    return total


def count_by_group(path: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in subscriber_rows(path):
        group = row[3]
        counts[group] = counts.get(group, 0) + 1
    return counts


def count_since(path: str, since_days: int, run_date: str) -> int:
    last_day = date.fromisoformat(run_date)
    first_day = last_day - timedelta(days=since_days)
    total = 0
    for row in subscriber_rows(path):
        joined = date.fromisoformat(row[4])
        if joined >= first_day and joined <= last_day:
            total += 1
    return total


def next_send_date(run_date: str) -> str:
    send_day = date.fromisoformat(run_date) + timedelta(days=1)
    while send_day.weekday() != 0 or send_day.day > 7:
        send_day = send_day + timedelta(days=1)
    return str(send_day)


def check_subject(issue_text: str) -> list[str]:
    first_line = issue_text.split("\n")[0].strip()
    if first_line.split(":")[0] != "Subject":
        return ["Subject is missing"]
    if first_line == "Subject:":
        return ["Subject is empty"]
    if len(first_line) > len("Subject: ") + 50:
        return ["Subject is too long"]
    return []


def count_text(text: str, piece: str) -> int:
    return len(text.split(piece)) - 1


def check_preview(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n")]
    if len(lines) < 2 or lines[1].split(":")[0] != "Preview":
        return ["Preview is missing"]
    if lines[1] == "Preview:":
        return ["Preview is empty"]
    if len(lines[1]) > len("Preview: ") + 90:
        return ["Preview is too long"]
    return []


def check_greeting(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n") if line.strip() != ""]
    body = [line for line in lines if line.split(":")[0] != "Subject" and line.split(":")[0] != "Preview"]
    if body == [] or count_text(body[0], "{{first_name}}") == 0:
        return ["Greeting is missing"]
    return []


def check_link(issue_text: str) -> list[str]:
    total = count_text(issue_text, "](https://") + count_text(issue_text, "](http://")
    if total != 1:
        return ["Issue must have exactly one link"]
    return []


def check_footer(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n") if line.strip() != ""]
    if len(lines) < 2:
        return ["Footer is missing"]
    reason_line = lines[len(lines) - 2]
    last_line = lines[len(lines) - 1]
    if reason_line.split("You're getting this because")[0] != "":
        return ["Footer is missing"]
    if count_text(last_line, "Unsubscribe: {{unsubscribe_url}}") == 0:
        return ["Footer is missing"]
    return []


def check_issue(issue_text: str) -> list[str]:
    results = [
        check_subject(issue_text),
        check_preview(issue_text),
        check_greeting(issue_text),
        check_link(issue_text),
        check_footer(issue_text),
    ]
    return [result[0] for result in results if result != []]


if len(sys.argv) > 1 and sys.argv[1] == "subscribers":
    print("Total subscribers:", count_subscribers("data/subscribers.csv"))
    groups = count_by_group("data/subscribers.csv")
    for group in groups:
        print(group + ":", groups[group])

if len(sys.argv) > 2 and sys.argv[1] == "check":
    problems = check_issue(Path(sys.argv[2]).read_text(encoding="utf-8"))
    for problem in problems:
        print(problem)
    if problems != []:
        sys.exit(1)
    print("OK")
