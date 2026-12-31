import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def analyze_churn(data, churn_column="Churn", positive_label="Yes"):
    if churn_column not in data.columns:
        raise ValueError(f"Churn column {churn_column!r} was not found in the CSV.")
    if data.empty:
        raise ValueError("The CSV does not contain any customer rows.")

    churned = (
        data[churn_column]
        .astype("string")
        .str.strip()
        .str.casefold()
        .eq(str(positive_label).strip().casefold())
        .fillna(False)
    )
    rates = []
    for column in data.select_dtypes(include=["object", "string", "category"]).columns:
        if column == churn_column:
            continue
        grouped = pd.DataFrame(
            {"segment": data[column].fillna("Missing"), "churned": churned}
        ).groupby("segment", dropna=False)["churned"]
        for segment, values in grouped:
            rates.append(
                {
                    "feature": column,
                    "segment": str(segment),
                    "customers": int(values.size),
                    "churned": int(values.sum()),
                    "churn_rate": float(values.mean()),
                }
            )

    summary = {
        "customers": int(len(data)),
        "churned": int(churned.sum()),
        "retained": int((~churned).sum()),
        "churn_rate": float(churned.mean()),
    }
    return summary, pd.DataFrame(
        rates,
        columns=["feature", "segment", "customers", "churned", "churn_rate"],
    )


def create_visualizations(summary, rates, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(
        ["Retained", "Churned"],
        [summary["retained"], summary["churned"]],
        color=["#4c956c", "#e76f51"],
    )
    ax.set(title="Customer churn distribution", ylabel="Customers")
    fig.tight_layout()
    fig.savefig(output_dir / "churn_distribution.png", dpi=150)
    plt.close(fig)

    if not rates.empty:
        plotted = rates.nlargest(20, "customers").sort_values("churn_rate")
        labels = plotted["feature"] + ": " + plotted["segment"]
        fig, ax = plt.subplots(figsize=(9, max(4, len(plotted) * 0.35)))
        ax.barh(labels, plotted["churn_rate"], color="#457b9d")
        ax.set(
            title="Churn rate by customer segment",
            xlabel="Churn rate",
            xlim=(0, 1),
        )
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
        fig.tight_layout()
        fig.savefig(output_dir / "churn_by_segment.png", dpi=150)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(
        description="Summarize customer churn and create visualizations from a CSV."
    )
    parser.add_argument("csv_path", type=Path, help="Path to the customer CSV file.")
    parser.add_argument(
        "--churn-column", default="Churn", help="Name of the churn column (default: Churn)."
    )
    parser.add_argument(
        "--positive-label",
        default="Yes",
        help="Value that identifies churned customers (default: Yes).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("churn_output"),
        help="Directory for CSV summaries and charts (default: churn_output).",
    )
    args = parser.parse_args()

    data = pd.read_csv(args.csv_path)
    summary, rates = analyze_churn(data, args.churn_column, args.positive_label)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    pd.Series(summary, name="value").to_csv(args.output_dir / "churn_summary.csv")
    rates.to_csv(args.output_dir / "churn_rates.csv", index=False)
    create_visualizations(summary, rates, args.output_dir)

    print(f"Customers: {summary['customers']}")
    print(f"Churned: {summary['churned']} ({summary['churn_rate']:.1%})")
    print(f"Results saved to {args.output_dir}")


if __name__ == "__main__":
    main()
