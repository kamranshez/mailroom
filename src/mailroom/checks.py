def check_subject(issue_text: str) -> list[str]:
    first_line = issue_text.split("\n")[0].strip()
    if first_line.split(":")[0] != "Subject":
        return ["Subject is missing"]
    if first_line == "Subject:":
        return ["Subject is empty"]
    if len(first_line) > len("Subject: ") + 50:
        return ["Subject is too long"]
    return []


def count_text(text: str, piece: str) -> int:
    return len(text.split(piece)) - 1


def check_preview(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n")]
    if len(lines) < 2 or lines[1].split(":")[0] != "Preview":
        return ["Preview is missing"]
    if lines[1] == "Preview:":
        return ["Preview is empty"]
    if len(lines[1]) > len("Preview: ") + 90:
        return ["Preview is too long"]
    return []


def check_greeting(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n") if line.strip() != ""]
    body = [line for line in lines if line.split(":")[0] != "Subject" and line.split(":")[0] != "Preview"]
    if body == [] or count_text(body[0], "{{first_name}}") == 0:
        return ["Greeting is missing"]
    return []


def check_link(issue_text: str) -> list[str]:
    total = count_text(issue_text, "](https://") + count_text(issue_text, "](http://")
    if total != 1:
        return ["Issue must have exactly one link"]
    return []


def check_footer(issue_text: str) -> list[str]:
    lines = [line.strip() for line in issue_text.split("\n") if line.strip() != ""]
    if len(lines) < 2:
        return ["Footer is missing"]
    reason_line = lines[len(lines) - 2]
    last_line = lines[len(lines) - 1]
    if reason_line.split("You're getting this because")[0] != "":
        return ["Footer is missing"]
    if count_text(last_line, "Unsubscribe: {{unsubscribe_url}}") == 0:
        return ["Footer is missing"]
    return []


def check_issue(issue_text: str) -> list[str]:
    results = [
        check_subject(issue_text),
        check_preview(issue_text),
        check_greeting(issue_text),
        check_link(issue_text),
        check_footer(issue_text),
    ]
    return [result[0] for result in results if result != []]
