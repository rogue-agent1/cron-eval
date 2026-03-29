#!/usr/bin/env python3
"""Cron expression evaluator."""
from datetime import datetime, timedelta

def _parse_field(field, min_val, max_val):
    values = set()
    for part in field.split(","):
        if "/" in part:
            range_part, step = part.split("/")
            step = int(step)
            if range_part == "*": start, end = min_val, max_val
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

def parse(expr: str) -> dict:
    parts = expr.split()
    if len(parts) != 5:
        raise ValueError(f"Expected 5 fields, got {len(parts)}")
    return {
        "minute": _parse_field(parts[0], 0, 59),
        "hour": _parse_field(parts[1], 0, 23),
        "dom": _parse_field(parts[2], 1, 31),
        "month": _parse_field(parts[3], 1, 12),
        "dow": _parse_field(parts[4], 0, 6),
    }

def matches(expr: str, dt: datetime) -> bool:
    fields = parse(expr)
    return (dt.minute in fields["minute"] and dt.hour in fields["hour"] and
            dt.day in fields["dom"] and dt.month in fields["month"] and
            dt.weekday() in fields["dow"])  # 0=Monday

def next_run(expr: str, after: datetime = None, max_iter: int = 525960) -> datetime:
    if after is None:
        after = datetime.now()
    dt = after.replace(second=0, microsecond=0) + timedelta(minutes=1)
    for _ in range(max_iter):
        if matches(expr, dt):
            return dt
        dt += timedelta(minutes=1)
    raise ValueError("No match found within search range")

if __name__ == "__main__":
    import sys
    expr = sys.argv[1] if len(sys.argv) > 1 else "*/5 * * * *"
    nr = next_run(expr)
    print(f"Expression: {expr}")
    print(f"Next run: {nr}")

def test():
    # Parse
    f = parse("*/5 * * * *")
    assert 0 in f["minute"] and 5 in f["minute"] and 3 not in f["minute"]
    # Matches
    dt = datetime(2026, 3, 29, 12, 0)  # Saturday = weekday 5
    assert matches("0 12 * * *", dt)
    assert not matches("0 13 * * *", dt)
    # Next run
    after = datetime(2026, 3, 29, 12, 0)
    nr = next_run("30 12 * * *", after)
    assert nr.hour == 12 and nr.minute == 30
    # Every 5 minutes
    nr2 = next_run("*/5 * * * *", datetime(2026, 1, 1, 0, 3))
    assert nr2.minute == 5
    # Range
    f2 = parse("1-5 * * * *")
    assert f2["minute"] == {1, 2, 3, 4, 5}
    print("  cron_eval: ALL TESTS PASSED")
