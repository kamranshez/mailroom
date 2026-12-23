from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

Group = Literal["tea-curious", "gift-buyers", "daily-drinkers"]
COLUMNS = ["first_name", "last_name", "email", "group", "joined_on", "consent"]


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


@dataclass
class Row:
    number: int
    values: dict[str, str]


@dataclass
class Problem:
    row: int
    field: str
    message: str


@dataclass
class SubscriberReport:
    good: list[Subscriber]
    problems: list[Problem]


def read_rows(path: str) -> list[Row]:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ValueError("There is no file at " + path)
    lines = [line.strip() for line in text.split("\n")]
    if lines[0].split(",") != COLUMNS:
        raise ValueError(path + " has the wrong columns. The first line must be: " + ",".join(COLUMNS))
    rows: list[Row] = []
    number = 0
    for line in lines:
        number += 1
        if number > 1 and line != "":
            cells = line.split(",")
            values: dict[str, str] = {}
            for name in COLUMNS:
                # A short row leaves its last fields out, and the model reports them.
                if len(values) < len(cells):
                    values[name] = cells[len(values)]
            rows.append(Row(number, values))
    return rows


def read_subscribers(path: str, run_date: str) -> SubscriberReport:
    good: list[Subscriber] = []
    problems: list[Problem] = []
    for row in read_rows(path):
        found: list[Problem] = []
        try:
            subscriber = Subscriber.model_validate(row.values)
        except ValidationError as error:
            subscriber = None
            for detail in error.errors():
                message = detail["msg"].replace("Value error, ", "")
                found.append(Problem(row.number, str(detail["loc"][0]), message))
        # A row with another problem can have a future date too. Dates written like 2026-11-02 compare as text.
        date_problems = [problem for problem in found if problem.field == "joined_on"]
        if date_problems == [] and row.values["joined_on"] > run_date:
            found.append(Problem(row.number, "joined_on", "joined date is in the future"))
        if subscriber is not None and found == []:
            good.append(subscriber)
        for problem in found:
            problems.append(problem)
    return SubscriberReport(good, problems)


def count_subscribers(subscribers: list[Subscriber]) -> int:
    return len(subscribers)


def count_by_group(subscribers: list[Subscriber]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for subscriber in subscribers:
        counts[subscriber.group] = counts.get(subscriber.group, 0) + 1
    return counts


def count_since(subscribers: list[Subscriber], since_days: int, run_date: str) -> int:
    last_day = date.fromisoformat(run_date)
    first_day = last_day - timedelta(days=since_days)
    total = 0
    for subscriber in subscribers:
        if subscriber.joined_on >= first_day and subscriber.joined_on <= last_day:
            total += 1
    return total


def next_send_date(run_date: str) -> str:
    send_day = date.fromisoformat(run_date) + timedelta(days=1)
    while send_day.weekday() != 0 or send_day.day > 7:
        send_day = send_day + timedelta(days=1)
    return str(send_day)
