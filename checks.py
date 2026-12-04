from mailroom import count_subscribers, count_by_group

assert count_subscribers("data/subscribers.csv") == 24, "total should be 24"

groups = count_by_group("data/subscribers.csv")
assert groups["tea-curious"] == 8, "tea-curious should have 8"
assert groups["gift-buyers"] == 8, "gift-buyers should have 8"
assert groups["daily-drinkers"] == 8, "daily-drinkers should have 8"

print("All checks passed")
