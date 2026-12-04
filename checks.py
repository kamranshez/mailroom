from mailroom import count_subscribers, count_by_group, count_since, next_send_date

assert count_subscribers("data/subscribers.csv") == 24, "total should be 24"

groups = count_by_group("data/subscribers.csv")
assert groups["tea-curious"] == 8, "tea-curious should have 8"
assert groups["gift-buyers"] == 8, "gift-buyers should have 8"
assert groups["daily-drinkers"] == 8, "daily-drinkers should have 8"

recent = count_since("data/subscribers.csv", 30, "2026-11-20")
assert recent == 7, "7 should have joined in the 30 days up to 2026-11-20, counting 2026-10-21"

assert next_send_date("2026-11-20") == "2026-12-07", "next send after 2026-11-20 should be 2026-12-07"
assert next_send_date("2026-12-07") == "2027-01-04", "next send after 2026-12-07 should be 2027-01-04"

print("All checks passed")
