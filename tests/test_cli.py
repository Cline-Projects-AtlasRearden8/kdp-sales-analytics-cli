"""Pytest tests for KDP Sales Analytics CLI."""

import csv
import json
from pathlib import Path

import pandas as pd

from kdp_cli.cli import combine_reports, export_summary, generate_summary, load_retailer_reports, normalize_retailer_data


def test_normalize_retailer_data_amazon():
    df = pd.DataFrame(
        {
            "ASIN": ["B07NFYLDWM"],
            "Title": ["Test Book"],
            "Date": ["2024-01-15"],
            "Units Sold": ["10"],
            "Sales": ["19.99"],
            "Royalty": ["4.00"],
            "Country": ["US"],
        }
    )
    result = normalize_retailer_data(df, "Amazon")
    assert "asin" in result.columns
    assert result["asin"].iloc[0] == "B07NFYLDWM"
    assert "title" in result.columns
    assert result["title"].iloc[0] == "Test Book"
    assert "date" in result.columns
    assert result["date"].iloc[0] == pd.Timestamp("2024-01-15")
    assert "units_sold" in result.columns
    assert result["units_sold"].iloc[0] == 10
    assert "revenue" in result.columns
    assert result["revenue"].iloc[0] == 19.99
    assert "royalty" in result.columns
    assert result["royalty"].iloc[0] == 4.00


def test_normalize_retailer_data_bn():
    df = pd.DataFrame(
        {
            "Item Title": ["Test Book"],
            "Report Date": ["2024-01-15"],
            "Units": ["5"],
            "Revenue": ["9.99"],
            "Royalty Amount": ["2.00"],
            "Marketplace": ["US"],
        }
    )
    result = normalize_retailer_data(df, "Barnes & Noble")
    assert "title" in result.columns
    assert result["title"].iloc[0] == "Test Book"
    assert "date" in result.columns
    assert result["date"].iloc[0] == pd.Timestamp("2024-01-15")
    assert "units_sold" in result.columns
    assert result["units_sold"].iloc[0] == 5
    assert "revenue" in result.columns
    assert result["revenue"].iloc[0] == 9.99
    assert "royalty" in result.columns
    assert result["royalty"].iloc[0] == 2.00


def test_load_retailer_reports_empty():
    """Test loading from empty directory."""
    reports = load_retailer_reports(Path("/tmp/nonexistent_dir_xyz"))
    assert reports == {}


def test_combine_reports_empty():
    """Test combining empty reports."""
    reports: dict[str, pd.DataFrame] = {}
    combined = combine_reports(reports)
    assert combined.columns.tolist() == [
        "date",
        "asin",
        "title",
        "units_sold",
        "revenue",
        "royalty",
        "retailer",
    ]


def test_combine_reports_with_data():
    """Test combining multiple retailer reports."""
    df1 = pd.DataFrame(
        {
            "date": [pd.Timestamp("2024-01-15")],
            "asin": ["B07NFYLDWM"],
            "title": ["Test Book"],
            "units_sold": [10],
            "revenue": [19.99],
            "royalty": [4.00],
            "retailer": ["Amazon"],
        }
    )
    df2 = pd.DataFrame(
        {
            "date": [pd.Timestamp("2024-01-15")],
            "asin": ["BN123"],
            "title": ["Test Book"],
            "units_sold": [5],
            "revenue": [9.99],
            "royalty": [2.00],
            "retailer": ["Barnes & Noble"],
        }
    )
    reports = {"Amazon": df1, "Barnes & Noble": df2}
    combined = combine_reports(reports)
    assert len(combined) == 2
    assert combined["retailer"].tolist() == ["Amazon", "Barnes & Noble"]
    assert combined["units_sold"].sum() == 15


def test_generate_summary_empty():
    """Test summary generation with no data."""
    summary = generate_summary(pd.DataFrame())
    assert summary["total_units"] == 0
    assert summary["total_revenue"] == 0.0
    assert summary["total_royalty"] == 0.0


def test_generate_summary_with_data():
    """Test summary generation with data."""
    df = pd.DataFrame(
        {
            "date": [pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-15")],
            "asin": ["B07NFYLDWM", "BN123"],
            "title": ["Test Book", "Another Book"],
            "units_sold": [10, 5],
            "revenue": [19.99, 9.99],
            "royalty": [4.00, 2.00],
            "retailer": ["Amazon", "Barnes & Noble"],
        }
    )
    summary = generate_summary(df)
    assert summary["total_units"] == 15
    assert abs(summary["total_revenue"] - 29.98) < 0.01
    assert abs(summary["total_royalty"] - 6.00) < 0.01
    assert summary["num_transactions"] == 2
    assert "Amazon" in summary["platforms"]
    assert "Barnes & Noble" in summary["platforms"]


def test_export_summary_csv(tmp_path):
    """Test CSV summary export."""
    summary = {"total_units": 100, "total_revenue": 199.99, "total_royalty": 40.0}
    export_summary(summary, tmp_path, fmt="csv")
    output_file = tmp_path / "summary.csv"
    assert output_file.exists()
    with open(output_file) as f:
        reader = csv.reader(f)
        rows = list(reader)
        assert rows[0] == ["total_units", "total_revenue", "total_royalty"]
        assert rows[1][0] == "100"
        assert rows[1][1] == "199.99"
        assert abs(float(rows[1][2]) - 40.0) < 0.01


def test_export_summary_json(tmp_path):
    """Test JSON summary export."""
    summary = {"total_units": 100, "total_revenue": 199.99, "total_royalty": 40.0}
    export_summary(summary, tmp_path, fmt="json")
    output_file = tmp_path / "summary.json"
    assert output_file.exists()
    with open(output_file) as f:
        data = json.load(f)
        assert data == summary