import json
from pathlib import Path

from mailroom.issue import Issue
from mailroom.subscribers import Subscriber

COMPANY_ADDRESS = "12 Leaf Lane, Portland, OR 97201"
UNSUBSCRIBE_URL = "https://kettlebird.example/unsubscribe"


def fill_text(issue: Issue, subscriber: Subscriber) -> str:
    text = issue.personalize(subscriber.first_name)
    text = text.replace("{{company_address}}", COMPANY_ADDRESS)
    return text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)


def build_entry(issue: Issue, subscriber: Subscriber) -> dict[str, str | None]:
    return {"to": subscriber.email, "subject": issue.subject, "text": fill_text(issue, subscriber)}


def write_plan(issue: Issue, subscribers: list[Subscriber], run_date: str) -> str:
    entries = [build_entry(issue, subscriber) for subscriber in subscribers]
    plan = {"run_date": run_date, "entries": entries}
    path = "outbox/plan.json"
    Path("outbox").mkdir(exist_ok=True)
    Path(path).write_text(json.dumps(plan), encoding="utf-8")
    return path
