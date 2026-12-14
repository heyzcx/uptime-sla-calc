#!/usr/bin/env python3
"""Convert between SLA uptime percentages and allowed downtime budgets.

Zero dependencies, Python 3.8+.

Examples:
    python3 uptime_sla.py budget 99.9
    python3 uptime_sla.py budget 99.95 --period month
    python3 uptime_sla.py uptime 43m --period month
    python3 uptime_sla.py uptime 1h30m --period year
"""
import argparse
import re
import sys

# Period lengths in seconds. Month = 30.44 days (365.25/12), year = 365.25 days.
PERIODS = {
    "day": 86400,
    "week": 604800,
    "month": 2629746,      # 365.25 / 12 days
    "quarter": 7889238,    # 365.25 / 4 days
    "year": 31557600,      # 365.25 days
}

_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}
_DURATION_RE = re.compile(r"(\d+(?:\.\d+)?)\s*([smhdw])")


def parse_duration(text):
    """Parse '90s', '43m', '1h30m', '2d4h' into seconds (float)."""
    text = text.strip().lower()
    if not text:
        raise ValueError("empty duration")
    total = 0.0
    pos = 0
    for match in _DURATION_RE.finditer(text):
        if match.start() != pos:
            raise ValueError(f"cannot parse duration: {text!r}")
        total += float(match.group(1)) * _UNIT_SECONDS[match.group(2)]
        pos = match.end()
    if pos != len(text):
        raise ValueError(f"cannot parse duration: {text!r}")
    return total


def format_duration(seconds):
    """Human-readable duration, e.g. 2629.7 -> '43m 50s'."""
    if seconds < 60:
        return f"{seconds:.1f}s" if seconds != int(seconds) else f"{int(seconds)}s"
    parts = []
    remaining = int(round(seconds))
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        value, remaining = divmod(remaining, size)
        if value:
            parts.append(f"{value}{unit}")
    return " ".join(parts[:3]) if parts else "0s"


def downtime_budget(uptime_percent, period):
    """Allowed downtime in seconds for an SLA percentage over a period."""
    if not 0 < uptime_percent <= 100:
        raise ValueError("uptime percent must be in (0, 100]")
    return PERIODS[period] * (100 - uptime_percent) / 100


def uptime_from_downtime(downtime_seconds, period):
    """Uptime percentage given actual downtime over a period."""
    total = PERIODS[period]
    if downtime_seconds < 0 or downtime_seconds > total:
        raise ValueError("downtime must be between 0 and the period length")
    return 100 * (1 - downtime_seconds / total)


def cmd_budget(args):
    periods = [args.period] if args.period else list(PERIODS)
    print(f"SLA {args.percent:g}% uptime allows this much downtime:")
    for period in periods:
        budget = downtime_budget(args.percent, period)
        print(f"  per {period:<8} {format_duration(budget):>12}  ({budget:,.1f} seconds)")


def cmd_uptime(args):
    downtime = parse_duration(args.downtime)
    percent = uptime_from_downtime(downtime, args.period)
    print(f"{format_duration(downtime)} downtime per {args.period} "
          f"= {percent:.4f}% uptime")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert between SLA uptime % and allowed downtime.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_budget = sub.add_parser("budget", help="downtime budget for an SLA %")
    p_budget.add_argument("percent", type=float, help="uptime percent, e.g. 99.9")
    p_budget.add_argument("--period", choices=PERIODS,
                          help="only show this period (default: all)")
    p_budget.set_defaults(func=cmd_budget)

    p_uptime = sub.add_parser("uptime", help="uptime % from actual downtime")
    p_uptime.add_argument("downtime", help="duration like 43m, 1h30m, 2d")
    p_uptime.add_argument("--period", choices=PERIODS, default="month",
                          help="period the downtime occurred in (default: month)")
    p_uptime.set_defaults(func=cmd_uptime)

    args = parser.parse_args(argv)
    try:
        args.func(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
