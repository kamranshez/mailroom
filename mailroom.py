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


def check_issue(issue_text: str) -> list[str]:
    return ["not written yet"]


if len(sys.argv) > 1 and sys.argv[1] == "subscribers":
    print("Total subscribers:", count_subscribers("data/subscribers.csv"))
    groups = count_by_group("data/subscribers.csv")
    for group in groups:
        print(group + ":", groups[group])
