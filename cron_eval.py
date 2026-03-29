#!/usr/bin/env python3
"""cron_eval: Cron expression evaluator and next-run calculator."""
import sys, time

def parse_field(field, min_val, max_val):
    values = set()
    for part in field.split(","):
        if "/" in part:
            range_part, step = part.split("/")
            step = int(step)
            if range_part == "*":
                start, end = min_val, max_val
            elif "-" in range_part:
                start, end = map(int, range_part.split("-"))
            else:
                start, end = int(range_part), max_val
            values.update(range(start, end + 1, step))
        elif "-" in part:
            start, end = map(int, part.split("-"))
            values.update(range(start, end + 1))
        elif part == "*":
            values.update(range(min_val, max_val + 1))
        else:
            values.add(int(part))
    return values

def parse_cron(expr):
    parts = expr.strip().split()
    if len(parts) != 5:
        raise ValueError(f"Expected 5 fields, got {len(parts)}")
    return {
        "minute": parse_field(parts[0], 0, 59),
        "hour": parse_field(parts[1], 0, 23),
        "day": parse_field(parts[2], 1, 31),
        "month": parse_field(parts[3], 1, 12),
        "weekday": parse_field(parts[4], 0, 6),
    }

def matches(cron, t):
    lt = time.localtime(t)
    return (lt.tm_min in cron["minute"] and lt.tm_hour in cron["hour"] and
            lt.tm_mday in cron["day"] and lt.tm_mon in cron["month"] and
            lt.tm_wday in cron["weekday"])

def next_run(expr, after=None):
    cron = parse_cron(expr)
    t = after or time.time()
    t = int(t) + 60 - (int(t) % 60)  # Next minute boundary
    for _ in range(525960):  # Max ~1 year
        if matches(cron, t):
            return t
        t += 60
    return None

def describe(expr):
    parts = expr.strip().split()
    desc = []
    if parts[0] != "*": desc.append(f"at minute {parts[0]}")
    if parts[1] != "*": desc.append(f"at hour {parts[1]}")
    if parts[2] != "*": desc.append(f"on day {parts[2]}")
    if parts[3] != "*": desc.append(f"in month {parts[3]}")
    if parts[4] != "*":
        days = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        desc.append(f"on {parts[4]}")
    return ", ".join(desc) if desc else "every minute"

def test():
    # Parse
    c = parse_cron("*/5 * * * *")
    assert 0 in c["minute"] and 5 in c["minute"] and 3 not in c["minute"]
    c2 = parse_cron("0 9 * * 1-5")
    assert c2["hour"] == {9}
    assert c2["minute"] == {0}
    assert c2["weekday"] == {1,2,3,4,5}
    # Ranges
    c3 = parse_cron("0 0 1,15 * *")
    assert c3["day"] == {1, 15}
    # Steps
    c4 = parse_cron("0 */2 * * *")
    assert 0 in c4["hour"] and 2 in c4["hour"] and 1 not in c4["hour"]
    # Next run
    nr = next_run("* * * * *")
    assert nr is not None
    # Describe
    assert "every minute" in describe("* * * * *")
    assert "minute" in describe("30 * * * *")
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test": test()
    elif len(sys.argv) > 1:
        print(describe(sys.argv[1]))
    else: print("Usage: cron_eval.py '<expr>' | cron_eval.py test")
