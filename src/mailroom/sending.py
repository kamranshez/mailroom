from dataclasses import dataclass

from pydantic import BaseModel

from mailroom.issue import Issue


class Email(BaseModel):
    to: str
    subject: str
    text: str


@dataclass
class Reply:
    status_code: int
    value: str
    problem: str


def check_url(url: str) -> None:
    return None


def build_email(issue: Issue, to: str) -> Email:
    return Email(to=to, subject="", text="")


def read_reply(status_code: int, text: str, name: str) -> Reply:
    return Reply(status_code, "", "")
