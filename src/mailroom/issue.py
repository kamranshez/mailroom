from pathlib import Path


def read_header(line: str, name: str) -> str | None:
    if line.strip().split(":")[0] != name:
        return None
    # The "\n" marks the start of the line, so only the first "Subject:" is removed.
    return ("\n" + line.strip()).replace("\n" + name + ":", "").strip()


def read_body(lines: list[str]) -> str:
    body = ""
    in_body = False
    for line in lines:
        is_header = read_header(line, "Subject") is not None or read_header(line, "Preview") is not None
        if line.strip() != "" and not is_header:
            in_body = True
        if in_body:
            body = body + line + "\n"
    return body.strip()


def find_links(text: str) -> list[str]:
    targets = [piece.split(")")[0] for piece in ("\n" + text).split("](")]
    return [target for target in targets if target.split("://")[0] == "https" or target.split("://")[0] == "http"]


class Issue:
    def __init__(self, text: str) -> None:
        lines = text.split("\n")
        self.subject: str | None = read_header(lines[0], "Subject")
        self.preview: str | None = None
        if len(lines) > 1:
            self.preview = read_header(lines[1], "Preview")
        self.body: str = read_body(lines)
        self.links: list[str] = find_links(text)

    def personalize(self, first_name: str) -> str:
        return self.body.replace("{{first_name}}", first_name)


def read_issue(path: str) -> Issue:
    try:
        return Issue(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError("There is no file at " + path)
