"""Command-line interface for KDP Sales Analytics."""

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd


def load_retailer_reports(data_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load all retailer CSV reports from the data directory."""
    reports: Dict[str, pd.DataFrame] = {}
    if not data_dir.exists():
        return reports

    for csv_file in sorted(data_dir.glob("*.csv")):
        retailer_name = csv_file.stem.replace("_report", "").replace("_", " ").title()
        try:
            df = pd.read_csv(csv_file)
            df = normalize_retailer_data(df, retailer_name)
            reports[retailer_name] = df
        except Exception as e:
            print(f"Warning: Could not parse {csv_file.name}: {e}", file=sys.stderr)

    return reports


def normalize_retailer_data(df: pd.DataFrame, retailer: str) -> pd.DataFrame:
    """Normalize column names and data across different retailer formats."""
    column_map: Dict[str, str] = {
        "ASIN": "asin",
        "ASINs": "asin",
        "Title": "title",
        "Item Title": "title",
        "Date": "date",
        "Report Date": "date",
        "Units Sold": "units_sold",
        "Units": "units_sold",
        "Sales": "revenue",
        "Revenue": "revenue",
        "Royalty": "royalty",
        "Royalty Amount": "royalty",
        "Country": "country",
        "Marketplace": "marketplace",
    }

    df.columns = [col.strip() for col in df.columns]
    renamed_cols = {}
    for col in df.columns:
        col_lower = col.lower()
        if col_lower in column_map:
            renamed_cols[col] = column_map[col_lower]
        else:
            matched = False
            for key, value in column_map.items():
                if key.lower() == col_lower:
                    renamed_cols[col] = value
                    matched = True
                    break
            if not matched:
                renamed_cols[col] = col

    df.rename(columns=renamed_cols, inplace=True)

    for num_col in ["units_sold", "revenue", "royalty"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0)

    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    else:
        df["date"] = pd.NaT

    for default_col in ["asin", "title", "country", "marketplace"]:
        if default_col not in df.columns:
            df[default_col] = ""

    df["retailer"] = retailer

    return df


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Track KDP sales, royalties, and across-platform revenue trends."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("./kdp_data"),
        help="Directory containing KDP retailer CSV reports (default: ./kdp_data)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("./output"),
        help="Output directory for summaries and graphs (default: ./output)",
    )
    parser.add_argument(
        "--forecast",
        action="store_true",
        help="Enable OpenAI-powered sales forecasting (requires OPENAI_API_KEY env var)",
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)",
    )
    return parser.parse_args(argv)


def combine_reports(reports: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine all retailer reports into a single DataFrame."""
    dfs = [df for df in reports.values() if not df.empty]
    if not dfs:
        return pd.DataFrame(columns=["date", "asin", "title", "units_sold", "revenue", "royalty", "retailer"])

    combined = pd.concat(dfs, ignore_index=True)
    required_cols = ["date", "asin", "title", "units_sold", "revenue", "royalty", "retailer"]
    for col in required_cols:
        if col not in combined.columns:
            combined[col] = ""
    combined = combined[required_cols]
    combined["retailer"] = combined["retailer"].astype(str)
    return combined


def generate_summary(combined: pd.DataFrame) -> Dict[str, Any]:
    """Generate summary statistics from combined sales data."""
    if combined.empty:
        return {
            "total_units": 0,
            "total_revenue": 0.0,
            "total_royalty": 0.0,
            "num_transactions": 0,
            "platforms": [],
            "date_range": "",
        }

    total_units = float(combined["units_sold"].sum())
    total_revenue = float(combined["revenue"].sum())
    total_royalty = float(combined["royalty"].sum())
    num_transactions = len(combined)
    platforms = combined["retailer"].unique().tolist()

    date_range = ""
    if combined["date"].notna().any():
        min_date = combined["date"].min()
        max_date = combined["date"].max()
        if pd.notna(min_date) and pd.notna(max_date):
            date_range = f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"

    return {
        "total_units": total_units,
        "total_revenue": total_revenue,
        "total_royalty": total_royalty,
        "num_transactions": num_transactions,
        "platforms": platforms,
        "date_range": date_range,
    }


def generate_graphs(combined: pd.DataFrame, output_dir: Path) -> List[str]:
    """Generate summary graphs and return list of saved file paths."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    saved_files: List[str] = []
    if combined.empty:
        return saved_files

    output_dir.mkdir(parents=True, exist_ok=True)

    # Monthly trend line chart
    monthly = combined.copy()
    if not monthly["date"].empty and monthly["date"].notna().any():
        monthly = monthly.set_index("date").resample("ME")["units_sold"].sum().reset_index()
        monthly["date"] = monthly["date"].dt.strftime("%Y-%m")

        plt.figure(figsize=(10, 6))
        plt.plot(monthly["date"], monthly["units_sold"], marker="o")
        plt.title("Monthly Units Sold Across Platforms")
        plt.xlabel("Month")
        plt.ylabel("Units Sold")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        monthly_chart_path = output_dir / "monthly_units.png"
        plt.savefig(monthly_chart_path)
        plt.close()
        saved_files.append(str(monthly_chart_path))

    # Revenue by platform bar chart
    if "retailer" in combined.columns and not combined["retailer"].empty:
        revenue_by_platform = combined.groupby("retailer")["revenue"].sum().sort_values(ascending=False)

        plt.figure(figsize=(10, 6))
        revenue_by_platform.plot(kind="bar")
        plt.title("Revenue by Platform")
        plt.xlabel("Platform")
        plt.ylabel("Revenue (USD)")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        revenue_chart_path = output_dir / "revenue_by_platform.png"
        plt.savefig(revenue_chart_path)
        plt.close()
        saved_files.append(str(revenue_chart_path))

    return saved_files


def export_summary(summary: Dict[str, Any], output_dir: Path, fmt: str = "csv") -> None:
    """Export summary to a file in the specified format."""
    output_dir.mkdir(parents=True, exist_ok=True)

    summary_path = output_dir / f"summary.{fmt}"
    if fmt == "csv":
        import io

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(summary.keys())
        writer.writerow(summary.values())
        with open(summary_path, "w") as f:
            f.write(output.getvalue())
    elif fmt == "json":
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=2)

    print(f"Summary exported to: {summary_path}")


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the KDP Sales Analytics CLI."""
    args = parse_args(argv)

    # Load and normalize retailer reports
    reports = load_retailer_reports(args.data_dir)
    combined = combine_reports(reports)

    # Generate summary
    summary = generate_summary(combined)
    print("=== KDP Sales Summary ===")
    print(f"Total Units Sold: {summary['total_units']}")
    print(f"Total Revenue: ${summary['total_revenue']:.2f}")
    print(f"Total Royalty: ${summary['total_royalty']:.2f}")
    print(f"Transactions: {summary['num_transactions']}")
    print(f"Platforms: {', '.join(summary['platforms']) if summary['platforms'] else 'None'}")
    print(f"Date Range: {summary['date_range']}")

    # Export summary
    export_summary(summary, args.output, args.format)

    # Generate graphs
    graph_files = generate_graphs(combined, args.output)
    if graph_files:
        print(f"\nGraphs generated ({len(graph_files)}):")
        for gf in graph_files:
            print(f"  - {gf}")

    # Forecasting option
    if args.forecast:
        forecast_openai(summary)

    return 0


def forecast_openai(summary: Dict[str, Any]) -> None:
    """Optionally request sales forecasting from OpenAI API."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Forecast requested but OPENAI_API_KEY not set — skipping forecasting.", file=sys.stderr)
        print("Set OPENAI_API_KEY env var to enable OpenAI-powered sales forecasting.", file=sys.stderr)
        return

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        prompt = f"""Based on the following KDP sales summary data, provide a brief sales forecast for the next 30 days:

Total units sold: {summary['total_units']}
Total revenue: ${summary['total_revenue']:.2f}
Total royalty: ${summary['total_royalty']:.2f}
Number of transactions: {summary['num_transactions']}
Platforms: {', '.join(summary['platforms']) if summary['platforms'] else 'None'}
Date range: {summary['date_range']}

Provide:
1. Expected revenue for next 30 days
2. Key trends observed
3. One recommendation for marketing spend adjustment

Keep the response concise (under 150 words)."""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )

        forecast_text = response.choices[0].message.content or ""
        print("\n=== OpenAI Sales Forecast ===")
        print(forecast_text)

    except ImportError:
        print("OpenAI package not installed — skipping forecasting. Install with: pip install openai", file=sys.stderr)
    except Exception as e:
        print(f"Forecasting error: {e}", file=sys.stderr)