import sys
from datetime import date

from mailroom.checks import check_issue
from mailroom.issue import read_issue
from mailroom.signups import check_signups
from mailroom.subscribers import count_by_group, count_subscribers


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "subscribers":
        print("Total subscribers:", count_subscribers("data/subscribers.csv"))
        groups = count_by_group("data/subscribers.csv")
        for group in groups:
            print(group + ":", groups[group])

    if len(sys.argv) > 2 and sys.argv[1] == "check":
        problems = check_issue(read_issue(sys.argv[2]))
        for problem in problems:
            print(problem)
        if problems != []:
            sys.exit(1)
        print("OK")

    if len(sys.argv) > 2 and sys.argv[1] == "import":
        for result in check_signups(sys.argv[2], str(date.today())):
            if result.accepted:
                print(result.first_name + ": accepted, " + result.reason)
            else:
                print(result.first_name + ": rejected, " + result.reason)
