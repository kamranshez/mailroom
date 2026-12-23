from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

Group = Literal["tea-curious", "gift-buyers", "daily-drinkers"]


class Subscriber(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    group: Group
    joined_on: date
    consent: str = Field(min_length=1)

    @field_validator("first_name", mode="before")
    @classmethod
    def check_first_name(cls, value: str) -> str:
        if value == "":
            raise ValueError("first name is missing")
        return value

    @field_validator("email", mode="before")
    @classmethod
    def check_domain(cls, value: str) -> str:
        parts = value.split("@")
        if parts[len(parts) - 1] != "example.com":
            raise ValueError("must be an @example.com address")
        return value

    # Pydantic would read a plain number as seconds and turn it into a date.
    @field_validator("joined_on", mode="before")
    @classmethod
    def check_dashes(cls, value: str) -> str:
        if len(value.split("-")) != 3:
            raise ValueError("must look like 2026-11-02")
        return value


def read_rows(path: str) -> list[dict[str, str]]:
    text = Path(path).read_text(encoding="utf-8")
    lines = [line.strip() for line in text.split("\n") if line.strip() != ""]
    names = lines[0].split(",")
    rows: list[dict[str, str]] = []
    for line in lines:
        if line != lines[0]:
            cells = line.split(",")
            row: dict[str, str] = {}
            for name in names:
                # A short row leaves its last fields out, and the model reports them.
                if len(row) < len(cells):
                    row[name] = cells[len(row)]
            rows.append(row)
    return rows


def read_subscribers(path: str) -> list[Subscriber]:
    return [Subscriber.model_validate(row) for row in read_rows(path)]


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
        if subscriber.joined_on >= first_day and subscriber.joined_on <= last_day:
            total += 1
    return total


def next_send_date(run_date: str) -> str:
    send_day = date.fromisoformat(run_date) + timedelta(days=1)
    while send_day.weekday() != 0 or send_day.day > 7:
        send_day = send_day + timedelta(days=1)
    return str(send_day)
