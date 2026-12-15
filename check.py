"""Compute tolerance usage for one DTF film verification. Python 3.9+, standard library."""
import argparse
import csv
import sys
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("verification_date", "metric", "average", "maximum", "average_limit", "maximum_limit")
METRICS = ("K wΔL*", "CMY wΔL*", "CMY wΔCh")
OUTPUT = ("verification_date", "metric", "statistic", "weighted_error", "limit", "limit_used_pct",
          "margin_pct", "within_limit", "at_or_below_half_limit")


def number(value):
    if not value or len(value) > 18 or value.count(".") > 1 or not value.replace(".", "").isdecimal():
        raise ValueError("expected a nonnegative decimal")
    try:
        v = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc
    if not v.is_finite() or v < 0:
        raise ValueError("invalid value")
    return v


def percent(part, whole, *, margin=False):
    with localcontext() as ctx:
        ctx.prec = 64
        if margin:
            part = whole - part
        return str((100 * part / whole).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def evaluate(stream):
    table = csv.DictReader(stream, strict=True)
    if tuple(table.fieldnames or ()) != FIELDS:
        raise ValueError("check the CSV header against the example")
    rows = {}
    dates = set()
    for row in table:
        if None in row or None in row.values():
            raise ValueError("unexpected field count")
        name = row["metric"]
        if name not in METRICS or name in rows:
            raise ValueError("expected one row for each of the three measures")
        day = date.fromisoformat(row["verification_date"])
        if day.isoformat() != row["verification_date"]:
            raise ValueError("dates must use YYYY-MM-DD")
        dates.add(day)
        values = {key: number(row[key]) for key in FIELDS[2:]}
        if values["maximum"] < values["average"]:
            raise ValueError("maximum below average")
        if min(values["average_limit"], values["maximum_limit"]) <= 0:
            raise ValueError("limits must be positive")
        rows[name] = values
    if set(rows) != set(METRICS) or len(dates) != 1:
        raise ValueError("supply three unique measures for a single date")
    for name in METRICS:
        for statistic in ("average", "maximum"):
            value = rows[name][statistic]
            limit = rows[name][statistic + "_limit"]
            yield (day.isoformat(), name, statistic, str(value), str(limit), percent(value, limit),
                   percent(value, limit, margin=True), str(value <= limit).lower(),
                   str(2 * value <= limit).lower())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=HERE / "measurements.csv")
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(evaluate(stream))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(OUTPUT)
    writer.writerows(rows)


if __name__ == "__main__":
    main()

