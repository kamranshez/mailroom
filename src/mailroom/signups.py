from dataclasses import dataclass


@dataclass
class SignupResult:
    first_name: str
    accepted: bool
    reason: str


def check_signups(path: str) -> list[SignupResult]:
    # Placeholder: the tests are written first, so this finds nothing yet.
    return []
