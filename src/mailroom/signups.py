from dataclasses import dataclass
from datetime import date

from pydantic import ValidationError

from mailroom.subscribers import Subscriber, read_rows


@dataclass
class SignupResult:
    first_name: str
    accepted: bool
    reason: str


def find_reason(error: ValidationError) -> str:
    reason = ""
    for problem in error.errors():
        if reason != "":
            reason = reason + "; "
        reason = reason + str(problem["loc"][0]) + ": " + problem["msg"]
    return reason


def check_signups(path: str, run_date: str) -> list[SignupResult]:
    last_day = date.fromisoformat(run_date)
    results: list[SignupResult] = []
    for row in read_rows(path):
        try:
            subscriber = Subscriber.model_validate(row.values)
            if subscriber.joined_on > last_day:
                results.append(SignupResult(subscriber.first_name, False, "joined date is in the future"))
            else:
                results.append(SignupResult(subscriber.first_name, True, "every field is valid"))
        except ValidationError as error:
            results.append(SignupResult(row.values["first_name"], False, find_reason(error)))
    return results
