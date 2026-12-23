import json
import os
from dataclasses import dataclass

import httpx
from pydantic import BaseModel, EmailStr, ValidationError, field_validator

from mailroom.issue import Issue
from mailroom.plan import fill_text

SENDER = "onboarding@resend.dev"
FIRST_NAME = "Friend"


class Email(BaseModel):
    to: EmailStr
    subject: str
    text: str

    @field_validator("to", mode="before")
    @classmethod
    def check_domain(cls, value: str) -> str:
        parts = value.split("@")
        domain = parts[len(parts) - 1]
        if domain != "example.com" and domain != "resend.dev":
            raise ValueError("must be an @example.com or @resend.dev address")
        return value


class SentEmail(BaseModel):
    id: str


class EmailStatus(BaseModel):
    last_event: str


@dataclass
class Reply:
    status_code: int
    value: str
    problem: str


def check_url(url: str) -> None:
    mistake = "Mailroom only sends to localhost, like http://localhost:4000, not " + url
    parts = url.split(":")
    if parts[0] != "http" or len(parts) < 2 or len(parts) > 3 or parts[1] != "//localhost":
        raise ValueError(mistake)
    if len(parts) == 3:
        # Only a number may follow, because http://localhost:4000@example.com goes to example.com.
        try:
            int(parts[2])
        except ValueError:
            raise ValueError(mistake)


def find_url() -> str:
    url = os.environ.get("RESEND_API_URL", "http://localhost:4000")
    check_url(url)
    return url


def build_headers() -> dict[str, str]:
    return {"Authorization": "Bearer " + os.environ.get("RESEND_API_KEY", "re_practice")}


def build_email(issue: Issue, to: str) -> Email:
    if issue.subject is None:
        raise ValueError("Subject is missing")
    try:
        return Email(to=to, subject=issue.subject, text=fill_text(issue, FIRST_NAME))
    except ValidationError as error:
        raise ValueError(to + ": " + error.errors()[0]["msg"].replace("Value error, ", ""))


def read_reply(status_code: int, text: str, name: str) -> Reply:
    if status_code < 200 or status_code > 299:
        return Reply(status_code, "", "The server answered " + str(status_code) + ": " + text)
    try:
        if name == "id":
            return Reply(status_code, SentEmail.model_validate(json.loads(text)).id, "")
        return Reply(status_code, EmailStatus.model_validate(json.loads(text)).last_event, "")
    except ValueError:
        return Reply(status_code, "", "The server's answer has no " + name + ": " + text)


def send_email(email: Email) -> Reply:
    url = find_url()
    message = {"from": SENDER, "to": email.to, "subject": email.subject, "text": email.text}
    try:
        response = httpx.post(url + "/emails", json=message, headers=build_headers())
    except httpx.HTTPError as error:
        return Reply(0, "", "No answer from " + url + ". Is the practice server running? " + str(error))
    return read_reply(response.status_code, response.text, "id")


def get_status(email_id: str) -> Reply:
    url = find_url()
    try:
        response = httpx.get(url + "/emails/" + email_id, headers=build_headers())
    except httpx.HTTPError as error:
        return Reply(0, "", "No answer from " + url + ". Is the practice server running? " + str(error))
    return read_reply(response.status_code, response.text, "last_event")
