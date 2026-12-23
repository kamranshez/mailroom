from mailroom.issue import Issue


def check_subject(issue: Issue) -> list[str]:
    if issue.subject is None:
        return ["Subject is missing"]
    if issue.subject == "":
        return ["Subject is empty"]
    if len(issue.subject) > 50:
        return ["Subject is too long"]
    return []


def count_text(text: str, piece: str) -> int:
    return len(text.split(piece)) - 1


def check_preview(issue: Issue) -> list[str]:
    if issue.preview is None:
        return ["Preview is missing"]
    if issue.preview == "":
        return ["Preview is empty"]
    if len(issue.preview) > 90:
        return ["Preview is too long"]
    return []


def check_greeting(issue: Issue) -> list[str]:
    first_line = issue.body.split("\n")[0]
    if count_text(first_line, "{{first_name}}") == 0:
        return ["Greeting is missing"]
    return []


def check_link(issue: Issue) -> list[str]:
    if len(issue.links) != 1:
        return ["Issue must have exactly one link"]
    return []


def check_footer(issue: Issue) -> list[str]:
    lines = [line.strip() for line in issue.body.split("\n") if line.strip() != ""]
    if len(lines) < 2:
        return ["Footer is missing"]
    reason_line = lines[len(lines) - 2]
    last_line = lines[len(lines) - 1]
    if reason_line.split("You're getting this because")[0] != "":
        return ["Footer is missing"]
    if count_text(last_line, "Unsubscribe: {{unsubscribe_url}}") == 0:
        return ["Footer is missing"]
    return []


def check_issue(issue: Issue) -> list[str]:
    results = [
        check_subject(issue),
        check_preview(issue),
        check_greeting(issue),
        check_link(issue),
        check_footer(issue),
    ]
    return [result[0] for result in results if result != []]
