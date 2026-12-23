from mailroom import count_subscribers, count_by_group, count_since, next_send_date, check_subject


def test_counts_all_subscribers():
    assert count_subscribers("data/subscribers.csv") == 24, "total should be 24"


def test_counts_subscribers_in_each_group():
    groups = count_by_group("data/subscribers.csv")
    assert groups["tea-curious"] == 8, "tea-curious should have 8"
    assert groups["gift-buyers"] == 8, "gift-buyers should have 8"
    assert groups["daily-drinkers"] == 8, "daily-drinkers should have 8"


def test_counts_subscribers_who_joined_in_the_last_30_days():
    recent = count_since("data/subscribers.csv", 30, "2026-11-20")
    assert recent == 7, "7 should have joined in the 30 days up to 2026-11-20, counting 2026-10-21"


def test_next_send_after_november_20_is_december_7():
    assert next_send_date("2026-11-20") == "2026-12-07", "next send after 2026-11-20 should be 2026-12-07"


def test_next_send_after_december_7_is_january_4():
    assert next_send_date("2026-12-07") == "2027-01-04", "next send after 2026-12-07 should be 2027-01-04"


def test_short_subject_has_no_problems():
    assert check_subject("Subject: The Steep Club opens Monday") == [], "a short subject should be fine"


def test_subject_of_50_characters_has_no_problems():
    issue_text = "Subject: Your Steep Club box ships on Monday with new teas."
    assert check_subject(issue_text) == [], "50 characters should be fine"


def test_subject_of_51_characters_is_too_long():
    issue_text = "Subject: Your Steep Club box ships on Monday with fresh teas"
    assert check_subject(issue_text) == ["Subject is too long"], "51 characters should be too long"


def test_empty_subject_is_empty():
    assert check_subject("Subject:") == ["Subject is empty"], "no text after Subject: should be empty"


def test_subject_of_only_spaces_is_empty():
    assert check_subject("Subject:     ") == ["Subject is empty"], "only spaces should be empty"


def test_no_subject_line_is_missing():
    issue_text = "Preview: Your monthly tea box\n\nHi {{first_name}},"
    assert check_subject(issue_text) == ["Subject is missing"], "no Subject line should be missing"
