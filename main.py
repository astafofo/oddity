"""Flag numeric CSV outliers using the IQR or Z-score method."""

import argparse
import csv
import math
import sys


def percentile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def detect(values, method, threshold):
    if method == "iqr":
        q1, q3 = percentile(values, 0.25), percentile(values, 0.75)
        spread = q3 - q1
        return [v < q1 - threshold * spread or v > q3 + threshold * spread for v in values]
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    deviation = math.sqrt(variance)
    if deviation == 0:
        return [False] * len(values)
    return [abs(v - mean) / deviation > threshold for v in values]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="input CSV file")
    parser.add_argument("-o", "--output", required=True, help="output CSV file")
    parser.add_argument("--method", choices=("iqr", "zscore"), default="iqr")
    parser.add_argument("--threshold", type=float, help="IQR multiplier (default 1.5) or Z-score cutoff (default 3)")
    parser.add_argument("--columns", nargs="+", help="numeric columns to inspect (default: all numeric columns)")
    args = parser.parse_args()
    threshold = args.threshold if args.threshold is not None else (1.5 if args.method == "iqr" else 3.0)
    if not math.isfinite(threshold) or threshold <= 0:
        parser.error("--threshold must be a positive finite number")

    try:
        with open(args.input, newline="", encoding="utf-8-sig") as source:
            reader = csv.DictReader(source)
            if not reader.fieldnames:
                raise ValueError("input CSV must have a header")
            if len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise ValueError("input CSV has duplicate column names")
            rows = list(reader)
            headers = reader.fieldnames
        if not rows:
            raise ValueError("input CSV contains no data rows")
        columns = args.columns or headers
        missing = [column for column in columns if column not in headers]
        if missing:
            raise ValueError(f"unknown column(s): {', '.join(missing)}")
        parsed = {}
        for column in columns:
            try:
                values = [float(row[column]) for row in rows]
                if any(not math.isfinite(value) for value in values):
                    raise ValueError(f"column {column!r} contains a non-finite numeric value")
                parsed[column] = values
            except (TypeError, ValueError) as error:
                if args.columns:
                    raise ValueError(f"column {column!r} contains invalid numeric data: {error}") from error
        if not parsed:
            raise ValueError("no numeric columns found")

        flagged = {column: detect(values, args.method, threshold) for column, values in parsed.items()}
        collisions = [f"outlier_{column}" for column in flagged if f"outlier_{column}" in headers]
        if collisions:
            raise ValueError(f"output flag column already exists: {', '.join(collisions)}")
        output_headers = headers + [f"outlier_{column}" for column in flagged]
        with open(args.output, "w", newline="", encoding="utf-8") as destination:
            writer = csv.DictWriter(destination, fieldnames=output_headers)
            writer.writeheader()
            for index, row in enumerate(rows):
                result = dict(row)
                for column, flags in flagged.items():
                    result[f"outlier_{column}"] = str(flags[index]).lower()
                writer.writerow(result)
        counts = {column: sum(flags) for column, flags in flagged.items()}
        print(f"Wrote {len(rows)} rows to {args.output}")
        for column, count in counts.items():
            print(f"{column}: {count} outlier(s)")
    except (OSError, csv.Error, ValueError) as error:
        print(f"oddity: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
