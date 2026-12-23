from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


@dataclass
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: str
    consent: str


def read_subscribers(path: str) -> list[Subscriber]:
    text = Path(path).read_text(encoding="utf-8")
    lines = [line.strip() for line in text.split("\n") if line.strip() != ""]
    rows = [line.split(",") for line in lines if line != lines[0]]
    return [Subscriber(row[0], row[1], row[2], row[3], row[4], row[5]) for row in rows]


def count_subscribers(path: str) -> int:
    return len(read_subscribers(path))


def count_by_group(path: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for subscriber in read_subscribers(path):
        counts[subscriber.group] = counts.get(subscriber.group, 0) + 1
    return counts


def count_since(path: str, since_days: int, run_date: str) -> int:
    last_day = date.fromisoformat(run_date)
    first_day = last_day - timedelta(days=since_days)
    total = 0
    for subscriber in read_subscribers(path):
        joined = date.fromisoformat(subscriber.joined_on)
        if joined >= first_day and joined <= last_day:
            total += 1
    return total


def next_send_date(run_date: str) -> str:
    send_day = date.fromisoformat(run_date) + timedelta(days=1)
    while send_day.weekday() != 0 or send_day.day > 7:
        send_day = send_day + timedelta(days=1)
    return str(send_day)
