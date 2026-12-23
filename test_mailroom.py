from mailroom import count_subscribers, count_by_group, count_since, next_send_date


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
