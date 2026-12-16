# oddity

A standard-library command-line tool that marks numeric outliers in CSV files and writes the annotated data to a new CSV.

## Features

- IQR fences or population-standard-deviation Z-scores
- Automatic numeric-column discovery or explicit column selection
- Per-column `outlier_<name>` flags in the exported CSV
- Configurable, validated thresholds

## Requirements

Python 3.9 or newer; no third-party packages.

## Installation

No installation is required. Download or clone this folder and run it with Python.

## Usage

```bash
python main.py measurements.csv -o annotated.csv
python main.py measurements.csv -o checked.csv --method zscore --threshold 2.5
python main.py measurements.csv -o checked.csv --columns height weight --method iqr
```

## Author

Astafofo — [GitHub](https://github.com/astafofo) · [Website](https://astafofo-site.vercel.app)
