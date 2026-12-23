from dataclasses import dataclass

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


def check_signups(path: str) -> list[SignupResult]:
    results: list[SignupResult] = []
    for row in read_rows(path):
        try:
            subscriber = Subscriber.model_validate(row)
            results.append(SignupResult(subscriber.first_name, True, "every field is valid"))
        except ValidationError as error:
            results.append(SignupResult(row["first_name"], False, find_reason(error)))
    return results
