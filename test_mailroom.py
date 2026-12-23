import os
from pathlib import Path

from pydantic import ValidationError

from mailroom import commands
from mailroom.checks import check_subject, check_issue, count_text
from mailroom.issue import Issue, read_issue
from mailroom.sending import build_email, check_url, read_reply
from mailroom.signups import check_signups, find_reason
from mailroom.subscribers import Subscriber, count_subscribers, count_by_group, count_since, next_send_date, read_subscribers


def read_good() -> list[Subscriber]:
    return read_subscribers("data/subscribers.csv", "2026-12-24").good


def test_counts_all_subscribers() -> None:
    assert count_subscribers(read_good()) == 24, "total should be 24"


def test_counts_subscribers_in_each_group() -> None:
    groups = count_by_group(read_good())
    assert groups["tea-curious"] == 8, "tea-curious should have 8"
    assert groups["gift-buyers"] == 8, "gift-buyers should have 8"
    assert groups["daily-drinkers"] == 8, "daily-drinkers should have 8"


def test_counts_subscribers_who_joined_in_the_last_30_days() -> None:
    recent = count_since(read_good(), 30, "2026-11-20")
    assert recent == 7, "7 should have joined in the 30 days up to 2026-11-20, counting 2026-10-21"


def test_next_send_after_november_20_is_december_7() -> None:
    assert next_send_date("2026-11-20") == "2026-12-07", "next send after 2026-11-20 should be 2026-12-07"


def test_next_send_after_december_7_is_january_4() -> None:
    assert next_send_date("2026-12-07") == "2027-01-04", "next send after 2026-12-07 should be 2027-01-04"


def test_short_subject_has_no_problems() -> None:
    assert check_subject(Issue("Subject: The Steep Club opens Monday")) == [], "a short subject should be fine"


def test_subject_of_50_characters_has_no_problems() -> None:
    issue_text = "Subject: Your Steep Club box ships on Monday with new teas."
    assert check_subject(Issue(issue_text)) == [], "50 characters should be fine"


def test_subject_of_51_characters_is_too_long() -> None:
    issue_text = "Subject: Your Steep Club box ships on Monday with fresh teas"
    assert check_subject(Issue(issue_text)) == ["Subject is too long"], "51 characters should be too long"


def test_subject_with_an_emoji_that_counts_as_2_is_too_long() -> None:
    subject_text = "Your Steep Club box ships on Monday with new teas❤️"
    assert len(subject_text) == 51, "49 plain characters and an emoji that counts as 2 should be 51"
    assert check_subject(Issue("Subject: " + subject_text)) == ["Subject is too long"], "the emoji should count as 2"


def test_empty_subject_is_empty() -> None:
    assert check_subject(Issue("Subject:")) == ["Subject is empty"], "no text after Subject: should be empty"


def test_subject_of_only_spaces_is_empty() -> None:
    assert check_subject(Issue("Subject:     ")) == ["Subject is empty"], "only spaces should be empty"


def test_no_subject_line_is_missing() -> None:
    issue_text = "Preview: Your monthly tea box\n\nHi {{first_name}},"
    assert check_subject(Issue(issue_text)) == ["Subject is missing"], "no Subject line should be missing"


SUBJECT = "Subject: The Steep Club opens Monday\n"
PREVIEW = "Preview: Your monthly tea box\n\n"
GREETING = "Hi {{first_name}},\n\n"
LINK = "[Join the club](https://example.com/join)\n\n"
FOOTER = "You're getting this because you joined.\nUnsubscribe: {{unsubscribe_url}}\n"


def test_issue_01_has_no_problems() -> None:
    issue = read_issue("issues/issue-01.md")
    assert check_issue(issue) == [], "issue 01 should be fine"


def test_preview_of_91_characters_is_too_long() -> None:
    preview_text = "Your monthly tea box, chosen by our blenders. Founding members get the first box for free.."
    assert len(preview_text) == 91, "this preview should have 91 characters"
    issue_text = SUBJECT + "Preview: " + preview_text + "\n\n" + GREETING + LINK + FOOTER
    assert check_issue(Issue(issue_text)) == ["Preview is too long"], "91 characters should be too long"


def test_no_first_name_in_the_body_is_a_missing_greeting() -> None:
    issue_text = SUBJECT + PREVIEW + "Hi there,\n\n" + LINK + FOOTER
    assert check_issue(Issue(issue_text)) == ["Greeting is missing"], "no {{first_name}} should be one problem"


def test_two_links_are_one_problem() -> None:
    issue_text = SUBJECT + PREVIEW + GREETING + LINK + LINK + FOOTER
    assert check_issue(Issue(issue_text)) == ["Issue must have exactly one link"], "two links should be one problem"


def test_http_link_counts_as_a_link() -> None:
    http_link = "[Read more](http://example.com/more)\n\n"
    issue_text = SUBJECT + PREVIEW + GREETING + LINK + http_link + FOOTER
    assert check_issue(Issue(issue_text)) == ["Issue must have exactly one link"], "an http:// link should count too"


def test_no_footer_and_no_greeting_are_two_problems() -> None:
    issue_text = SUBJECT + PREVIEW + "Hi there,\n\n" + LINK
    assert check_issue(Issue(issue_text)) == ["Greeting is missing", "Footer is missing"], "should be two problems"


def test_preview_with_no_text_is_empty() -> None:
    rest = "\n\n" + GREETING + LINK + FOOTER
    assert check_issue(Issue(SUBJECT + "Preview:" + rest)) == ["Preview is empty"], "no text after Preview: should be empty"
    assert check_issue(Issue(SUBJECT + "Preview:     " + rest)) == ["Preview is empty"], "only spaces should be empty"


def test_first_name_after_the_first_body_line_is_a_missing_greeting() -> None:
    issue_text = SUBJECT + PREVIEW + "Welcome to the club.\n\n" + GREETING + LINK + FOOTER
    assert check_issue(Issue(issue_text)) == ["Greeting is missing"], "{{first_name}} should be in the first body line"


def test_issue_01_has_one_link() -> None:
    issue = read_issue("issues/issue-01.md")
    assert issue.links == ["https://kettlebird.example/steep-club"], "issue 01 should have this one link"


def test_personalize_changes_the_first_name_and_leaves_the_unsubscribe_url() -> None:
    text = read_issue("issues/issue-01.md").personalize("Ayesha")
    assert count_text(text, "Hi Ayesha,") == 1, "Ayesha should be where {{first_name}} was"
    assert count_text(text, "{{first_name}}") == 0, "{{first_name}} should be gone"
    assert count_text(text, "{{unsubscribe_url}}") == 1, "{{unsubscribe_url}} should stay as it is"


def find_accepted(first_name: str) -> list[bool]:
    results = check_signups("data/new-signups.csv", "2026-12-24")
    return [result.accepted for result in results if result.first_name == first_name]


def test_maria_with_every_field_right_is_accepted() -> None:
    assert find_accepted("Maria") == [True], "Maria should be accepted"


def test_sara_with_an_email_not_at_example_com_is_rejected() -> None:
    assert find_accepted("Sara") == [False], "Sara should be rejected"


def test_tom_with_a_joined_date_after_the_run_date_is_rejected() -> None:
    results = check_signups("data/new-signups.csv", "2026-12-24")
    toms = [result for result in results if result.first_name == "Tom"]
    assert [tom.accepted for tom in toms] == [False], "Tom should be rejected"
    assert [tom.reason for tom in toms] == ["joined date is in the future"], "the reason should be the future date"


def test_ines_with_every_field_right_is_accepted() -> None:
    assert find_accepted("Ines") == [True], "Ines should be accepted"


def test_omar_with_no_email_is_rejected() -> None:
    assert find_accepted("Omar") == [False], "Omar should be rejected"


def test_lena_with_no_consent_is_rejected() -> None:
    assert find_accepted("Lena") == [False], "Lena should be rejected"


def test_kofi_with_a_group_that_is_not_ours_is_rejected() -> None:
    assert find_accepted("Kofi") == [False], "Kofi should be rejected"


def test_hana_with_a_date_in_another_format_is_rejected() -> None:
    assert find_accepted("Hana") == [False], "Hana should be rejected"


def find_reason_with(field: str, value: str) -> str:
    row = {
        "first_name": "Maria",
        "last_name": "Lopez",
        "email": "maria.lopez@example.com",
        "group": "tea-curious",
        "joined_on": "2026-11-02",
        "consent": "waitlist form",
    }
    row[field] = value
    try:
        Subscriber.model_validate(row)
        return ""
    except ValidationError as error:
        return find_reason(error)


def accepts_with(field: str, value: str) -> bool:
    return find_reason_with(field, value) == ""


def test_joined_date_that_is_only_a_number_is_rejected() -> None:
    assert not accepts_with("joined_on", "1762041600"), "a number should not count as a date"


def test_empty_first_name_is_rejected() -> None:
    assert not accepts_with("first_name", ""), "an empty first name should be rejected"


def test_empty_first_name_says_it_is_missing() -> None:
    reason = find_reason_with("first_name", "")
    assert reason == "first_name: Value error, first name is missing", "the reason should say it is missing"


def test_new_signups_have_2_good_subscribers_and_6_problems() -> None:
    report = read_subscribers("data/new-signups.csv", "2026-12-24")
    assert len(report.good) == 2, "2 subscribers should be good"
    assert len(report.problems) == 6, "there should be 6 problems"


def test_each_problem_has_its_row_and_field() -> None:
    report = read_subscribers("data/new-signups.csv", "2026-12-24")
    found = [str(problem.row) + " " + problem.field for problem in report.problems]
    expected = ["3 email", "4 consent", "5 group", "6 joined_on", "7 email", "8 joined_on"]
    assert found == expected, "each problem should have its line in the file and its field"


def test_import_with_problems_exits_with_1() -> None:
    assert commands.run(["mailroom", "import", "data/new-signups.csv"]) == 1, "problems should exit with 1"


def test_import_with_no_file_exits_with_2() -> None:
    assert commands.run(["mailroom", "import", "data/no-such-file.csv"]) == 2, "no file should exit with 2"


def test_import_with_wrong_columns_exits_with_2() -> None:
    assert commands.run(["mailroom", "import", "data/wrong-columns.csv"]) == 2, "wrong columns should exit with 2"


def test_check_with_no_issue_file_exits_with_2() -> None:
    assert commands.run(["mailroom", "check", "issues/no-such-issue.md"]) == 2, "no issue file should exit with 2"


def test_import_accepts_tom_when_the_run_date_is_after_he_joined() -> None:
    words = ["mailroom", "import", "data/tom-signup.csv", "--run-date", "2027-02-01"]
    assert commands.run(words) == 0, "Tom joined on 2027-01-15, so he should be accepted on 2027-02-01"


def test_import_with_a_run_date_that_is_not_a_date_exits_with_2() -> None:
    words = ["mailroom", "import", "data/tom-signup.csv", "--run-date", "banana"]
    assert commands.run(words) == 2, "banana is not a date, so the program should stop with 2"


def test_import_with_no_file_name_exits_with_2() -> None:
    assert commands.run(["mailroom", "import"]) == 2, "no file name should exit with 2"


def test_check_with_no_file_name_exits_with_2() -> None:
    assert commands.run(["mailroom", "check"]) == 2, "no file name should exit with 2"


def test_command_with_a_typing_mistake_exits_with_2() -> None:
    assert commands.run(["mailroom", "improt", "data/tom-signup.csv"]) == 2, "improt is not a command, so exit with 2"


def test_mailroom_with_no_command_exits_with_2() -> None:
    assert commands.run(["mailroom"]) == 2, "no command should exit with 2"


def test_import_with_no_date_after_run_date_exits_with_2() -> None:
    words = ["mailroom", "import", "data/tom-signup.csv", "--run-date"]
    assert commands.run(words) == 2, "no date after --run-date should exit with 2"


def find_import_mistake(words: list[str]) -> str:
    try:
        commands.find_import_path(words)
        return ""
    except ValueError as error:
        return str(error)


def test_import_with_a_run_date_but_no_file_name_asks_for_a_file_name() -> None:
    mistake = find_import_mistake(["mailroom", "import", "--run-date", "2026-11-20"])
    expected = "Type a file name after import, like: mailroom import data/new-signups.csv"
    assert mistake == expected, "it should ask for a file name"
    assert find_import_mistake(["mailroom", "import"]) == expected, "import on its own should say the same"


def read_plan() -> str:
    try:
        return Path("outbox/plan.json").read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def send_dry_run(issue_path: str) -> int:
    return commands.run(["mailroom", "send", issue_path, "--dry-run", "--run-date", "2026-12-07"])


def test_send_dry_run_plans_24_entries() -> None:
    assert send_dry_run("issues/issue-01.md") == 0, "a good issue should exit with 0"
    assert count_text(read_plan(), '"to": ') == 24, "there should be one entry per subscriber"


def test_send_dry_run_plans_the_first_entry_to_ayesha() -> None:
    assert send_dry_run("issues/issue-01.md") == 0, "a good issue should exit with 0"
    first_entry = read_plan().split('"to": ')[1]
    assert first_entry.split('"')[1] == "ayesha.khan@example.com", "the first entry should go to Ayesha"
    assert count_text(first_entry, "Hi Ayesha") == 1, "her text should say Hi Ayesha"


def test_send_dry_run_writes_no_plan_when_the_issue_fails_the_check() -> None:
    before = read_plan()
    assert send_dry_run("data/no-greeting.md") == 1, "an issue that fails the check should exit with 1"
    assert read_plan() == before, "no plan should be written"


def find_url_mistake(url: str) -> str:
    try:
        check_url(url)
        return ""
    except ValueError as error:
        return str(error)


def find_recipient_mistake(to: str) -> str:
    try:
        build_email(read_issue("issues/issue-01.md"), to)
        return ""
    except ValueError as error:
        return str(error)


def send_one(issue_path: str, to: str, url: str) -> int:
    os.environ["RESEND_API_URL"] = url
    return commands.run(["mailroom", "send-one", issue_path, "--to", to])


# Nothing listens on port 1, so these tests never need the practice server.
NO_SERVER = "http://localhost:1"


def test_localhost_address_is_allowed() -> None:
    assert find_url_mistake("http://localhost:4000") == "", "localhost should be allowed"


def test_real_resend_address_is_refused() -> None:
    url = "https://api.resend.com"
    assert find_url_mistake(url) != "", "the real Resend address should be refused"
    assert send_one("issues/issue-01.md", "delivered@resend.dev", url) == 2, "it should exit with 2"


def test_address_that_only_starts_with_localhost_is_refused() -> None:
    url = "http://localhost.example.com:4000"
    assert find_url_mistake(url) != "", "localhost.example.com is not localhost"
    assert send_one("issues/issue-01.md", "delivered@resend.dev", url) == 2, "it should exit with 2"


def test_address_with_localhost_before_an_at_sign_is_refused() -> None:
    assert find_url_mistake("http://localhost:4000@example.com") != "", "this address goes to example.com"


def test_recipient_at_resend_dev_is_allowed() -> None:
    assert find_recipient_mistake("delivered@resend.dev") == "", "@resend.dev should be allowed"


def test_recipient_at_example_com_is_allowed() -> None:
    assert find_recipient_mistake("ayesha.khan@example.com") == "", "@example.com should be allowed"


def test_recipient_at_gmail_is_refused() -> None:
    to = "someone@gmail.com"
    assert find_recipient_mistake(to) != "", "@gmail.com should be refused"
    assert send_one("issues/issue-01.md", to, NO_SERVER) == 2, "it should exit with 2"


def test_recipient_at_a_domain_that_only_ends_in_example_com_is_refused() -> None:
    to = "someone@notexample.com"
    assert find_recipient_mistake(to) != "", "notexample.com is not example.com"
    assert send_one("issues/issue-01.md", to, NO_SERVER) == 2, "it should exit with 2"


def test_send_one_email_says_hi_friend() -> None:
    email = build_email(read_issue("issues/issue-01.md"), "delivered@resend.dev")
    assert count_text(email.text, "Hi Friend") == 1, "the greeting should say Hi Friend"
    assert count_text(email.text, "{{") == 0, "no {{ }} should be left in the text"


def test_send_one_with_no_file_name_asks_for_a_file_name() -> None:
    words = ["mailroom", "send-one", "--to", "delivered@resend.dev"]
    try:
        commands.find_send_one_path(words)
        mistake = ""
    except ValueError as error:
        mistake = str(error)
    assert count_text(mistake, "Type a file name after send-one") == 1, "it should ask for a file name"
    assert commands.run(words) == 2, "it should exit with 2"


def test_send_one_with_no_recipient_asks_for_an_address() -> None:
    for words in [["mailroom", "send-one", "issues/issue-01.md"], ["mailroom", "send-one", "issues/issue-01.md", "--to"]]:
        try:
            commands.find_recipient(words)
            mistake = ""
        except ValueError as error:
            mistake = str(error)
        assert count_text(mistake, "Type an address after --to") == 1, "it should ask for an address"
        assert commands.run(words) == 2, "it should exit with 2"


def test_send_one_stops_before_sending_when_the_issue_fails_the_check() -> None:
    # If it tried to send, this address would be refused with 2.
    code = send_one("data/no-greeting.md", "delivered@resend.dev", "https://api.resend.com")
    assert code == 1, "an issue that fails the check should exit with 1"


def test_send_one_with_no_server_running_exits_with_1() -> None:
    assert send_one("issues/issue-01.md", "delivered@resend.dev", NO_SERVER) == 1, "no server should exit with 1"


def test_good_reply_gives_the_id() -> None:
    reply = read_reply(200, '{"id": "abc-123"}', "id")
    assert reply.value == "abc-123", "the id should come from the reply"
    assert reply.problem == "", "a good reply should have no problem"


def test_error_reply_is_a_problem() -> None:
    reply = read_reply(401, '{"message": "API key is invalid"}', "id")
    assert count_text(reply.problem, "401") == 1, "the problem should say the status code"


def test_reply_without_an_id_is_a_problem() -> None:
    assert read_reply(200, "{}", "id").problem != "", "a reply with no id should be a problem"
    assert read_reply(200, "not json", "id").problem != "", "a reply that is not JSON should be a problem"
