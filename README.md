# uptime-sla-calc

Convert between SLA uptime percentages and allowed downtime budgets.
Zero-dependency Python CLI — handy when a VPS or cloud provider quotes
"99.9% uptime" and you want to know what that actually permits.

## Install

No dependencies. Requires Python 3.8+.

```bash
git clone https://github.com/heyzcx/uptime-sla-calc.git
cd uptime-sla-calc
```

## Usage

Downtime budget for an SLA percentage (all periods):

```bash
python3 uptime_sla.py budget 99.9
```

```text
SLA 99.9% uptime allows this much downtime:
  per day            1m 26s  (86.4 seconds)
  per week           10m 5s  (604.8 seconds)
  per month         43m 50s  (2,629.7 seconds)
  per quarter    2h 11m 29s  (7,889.2 seconds)
  per year       8h 45m 58s  (31,557.6 seconds)
```

One period only:

```bash
python3 uptime_sla.py budget 99.95 --period month
```

Reverse: uptime percentage from actual downtime. Durations accept
`s`, `m`, `h`, `d`, `w` units and combinations like `1h30m`:

```bash
python3 uptime_sla.py uptime 43m --period month
# 43m downtime per month = 99.9019% uptime

python3 uptime_sla.py uptime 2h15m --period year
```

Periods are `day`, `week`, `month` (365.25/12 days), `quarter`, and
`year` (365.25 days).

## Tests

```bash
python3 -m unittest -v
```
