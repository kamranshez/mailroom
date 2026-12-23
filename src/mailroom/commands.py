import sys
from datetime import date

from mailroom.checks import check_issue
from mailroom.issue import read_issue
from mailroom.plan import write_plan
from mailroom.sending import build_email, get_status, send_email
from mailroom.subscribers import Problem, count_by_group, count_subscribers, read_subscribers


def print_problems(problems: list[Problem]) -> None:
    for problem in problems:
        print("row " + str(problem.row) + ", " + problem.field + ": " + problem.message)


def show_subscribers(path: str, run_date: str) -> int:
    report = read_subscribers(path, run_date)
    if report.problems != []:
        print_problems(report.problems)
        return 1
    print("Total subscribers:", count_subscribers(report.good))
    groups = count_by_group(report.good)
    for group in groups:
        print(group + ":", groups[group])
    return 0


def show_issue_check(path: str) -> int:
    problems = check_issue(read_issue(path))
    if problems != []:
        for problem in problems:
            print(problem)
        return 1
    print("OK")
    return 0


def show_import(path: str, run_date: str) -> int:
    report = read_subscribers(path, run_date)
    for subscriber in report.good:
        print(subscriber.first_name + ": accepted, every field is valid")
    print_problems(report.problems)
    print(len(report.good), "good,", len(report.problems), "problems")
    if report.problems != []:
        return 1
    return 0


def show_send(path: str, run_date: str) -> int:
    issue = read_issue(path)
    problems = check_issue(issue)
    if problems != []:
        for problem in problems:
            print(problem)
        return 1
    report = read_subscribers("data/subscribers.csv", run_date)
    if report.problems != []:
        print_problems(report.problems)
        return 1
    plan_path = write_plan(issue, report.good, run_date)
    print("Dry run, nothing was sent.", len(report.good), "entries are in", plan_path)
    return 0


def show_send_one(path: str, to: str) -> int:
    issue = read_issue(path)
    problems = check_issue(issue)
    if problems != []:
        for problem in problems:
            print(problem)
        return 1
    sent = send_email(build_email(issue, to))
    if sent.problem != "":
        print(sent.problem)
        return 1
    print("Status code:", sent.status_code)
    print("Id:", sent.value)
    status = get_status(sent.value)
    if status.problem != "":
        print(status.problem)
        return 1
    print("Status:", status.value)
    return 0


def find_run_date(words: list[str]) -> str:
    run_date = str(date.today())
    previous = ""
    for word in words:
        if previous == "--run-date":
            try:
                run_date = str(date.fromisoformat(word))
            except ValueError:
                raise ValueError("The run date must look like 2026-11-02, not " + word)
        previous = word
    if previous == "--run-date":
        raise ValueError("Type a date after --run-date, like: --run-date 2026-11-02")
    return run_date


def find_import_path(words: list[str]) -> str:
    if len(words) < 3 or words[2] == "--run-date":
        raise ValueError("Type a file name after import, like: mailroom import data/new-signups.csv")
    return words[2]


def find_send_path(words: list[str]) -> str:
    if len(words) < 3 or words[2] == "--dry-run" or words[2] == "--run-date":
        raise ValueError("Type a file name after send, like: mailroom send issues/issue-01.md --dry-run")
    if [word for word in words if word == "--dry-run"] == []:
        raise ValueError("Mailroom can't send yet. Add --dry-run to write the plan")
    return words[2]


def find_send_one_path(words: list[str]) -> str:
    if len(words) < 3 or words[2] == "--to":
        raise ValueError(
            "Type a file name after send-one, like: mailroom send-one issues/issue-01.md --to delivered@resend.dev"
        )
    return words[2]


def find_recipient(words: list[str]) -> str:
    previous = ""
    for word in words:
        if previous == "--to":
            return word
        previous = word
    raise ValueError("Type an address after --to, like: --to delivered@resend.dev")


def run(words: list[str]) -> int:
    try:
        run_date = find_run_date(words)
        if len(words) > 1 and words[1] == "subscribers":
            return show_subscribers("data/subscribers.csv", run_date)
        if len(words) > 2 and words[1] == "check":
            return show_issue_check(words[2])
        if len(words) > 1 and words[1] == "import":
            return show_import(find_import_path(words), run_date)
        if len(words) > 1 and words[1] == "send":
            return show_send(find_send_path(words), run_date)
        if len(words) > 1 and words[1] == "send-one":
            return show_send_one(find_send_one_path(words), find_recipient(words))
        if len(words) > 1 and words[1] == "check":
            raise ValueError("Type a file name after check, like: mailroom check issues/issue-01.md")
        raise ValueError("Type one of these after mailroom: subscribers, check, import, send or send-one")
    except ValueError as error:
        print(error)
        return 2


def main() -> None:
    sys.exit(run(sys.argv))
