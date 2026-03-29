#!/usr/bin/env python3
"""cron_eval - Cron expression parser and next-run calculator."""
import sys

def parse_field(field, lo, hi):
    if field == "*": return set(range(lo, hi+1))
    result = set()
    for part in field.split(","):
        if "/" in part:
            base, step = part.split("/")
            start = lo if base == "*" else int(base)
            result.update(range(start, hi+1, int(step)))
        elif "-" in part:
            a, b = part.split("-")
            result.update(range(int(a), int(b)+1))
        else:
            result.add(int(part))
    return result

def parse_cron(expr):
    parts = expr.split()
    assert len(parts) == 5
    return {
        "minute": parse_field(parts[0], 0, 59),
        "hour": parse_field(parts[1], 0, 23),
        "dom": parse_field(parts[2], 1, 31),
        "month": parse_field(parts[3], 1, 12),
        "dow": parse_field(parts[4], 0, 6),
    }

def matches(cron, minute, hour, dom, month, dow):
    return (minute in cron["minute"] and hour in cron["hour"] and
            dom in cron["dom"] and month in cron["month"] and dow in cron["dow"])

def test():
    # Every minute
    c = parse_cron("* * * * *")
    assert matches(c, 30, 12, 15, 6, 3)
    # Every 5 minutes
    c2 = parse_cron("*/5 * * * *")
    assert 0 in c2["minute"] and 5 in c2["minute"]
    assert 3 not in c2["minute"]
    # Specific time: 9:30 weekdays
    c3 = parse_cron("30 9 * * 1-5")
    assert matches(c3, 30, 9, 1, 1, 1)
    assert not matches(c3, 30, 9, 1, 1, 0)  # Sunday
    assert not matches(c3, 31, 9, 1, 1, 1)
    # Range + list
    c4 = parse_cron("0 8,12,18 * * *")
    assert 8 in c4["hour"] and 12 in c4["hour"] and 18 in c4["hour"]
    assert 9 not in c4["hour"]
    print("cron_eval: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: cron_eval.py --test")
