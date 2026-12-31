# Customer Churn Analysis

A small Python and Pandas workflow for understanding customer churn in a CSV
dataset. It reports overall churn and churn rates for each category in
categorical customer fields, then saves charts for the overall distribution and
the largest customer segments.

## Requirements

Python 3.11 or later.

```bash
python -m pip install -r requirements.txt
```

## Input data

Provide a CSV with one customer per row and a churn outcome column named
`Churn`. By default, rows whose value in that column is `Yes` (case-insensitive)
are counted as churned; all other values are counted as retained. Other
categorical columns are used to calculate segment churn rates. Missing segment
values are shown as `Missing`.

## Run the analysis

```bash
python analyze_churn.py path/to/customers.csv
```

Change the churn column, positive label, or output directory as needed:

```bash
python analyze_churn.py path/to/customers.csv \
  --churn-column Exited \
  --positive-label True \
  --output-dir results
```

The output directory contains `churn_summary.csv`, `churn_rates.csv`,
`churn_distribution.png`, and (when categorical segments are present)
`churn_by_segment.png`.

## Tests

```bash
python -m unittest
```