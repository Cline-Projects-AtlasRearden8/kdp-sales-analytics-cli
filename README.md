# KDP Sales Analytics CLI

Track KDP sales, royalties, and across-platform revenue trends from the command line.

## Usage

### Install dependencies

```bash
pip install -r requirements.txt
```

### Basic operation — summarize your KDP retailer CSV reports

```bash
# Place your retailer CSV reports in the kdp_data directory
# (or override with --data-dir)

kdp-sales-analytics --data-dir ./my_kdp_reports

# Output CSV summary to ./output
kdp-sales-analytics --output ./output --format csv

# Output JSON summary
kdp-sales-analytics --output ./output --format json
```

### With OpenAI forecasting (optional)

```bash
# Set your OpenAI API key
export OPENAI_API_KEY=sk-...

# Enable forecasting
kdp-sales-analytics --forecast
```

### Graphs are automatically generated

Monthly units trend and revenue-by-platform bar charts are saved to the output directory.

## Features

- **Cross-platform tracking**: Load and normalize CSV reports from Amazon KDP, Barnes & Noble, Kobo, Google Play, and more
- **Automatic column normalization**: Maps different retailer column names to a common schema
- **Summary statistics**: Total units, revenue, royalty, transaction count, platforms, date range
- **Graphs**: Monthly units line chart and revenue-by-platform bar chart (PNG)
- **Configurable OpenAI forecasting**: Optional `--forecast` flag uses GPT-4o-mini for 30-day revenue forecasts
- **No required API keys**: Core functionality works offline without any API keys
- **MIT licensed**: Free for personal and commercial use

## Project Structure

```
kdp-sales-analytics-cli/
├── LICENSE            # MIT License (c) 2026 Asdale Dynamics, LLC
├── idea.md            # Project idea and verdict
├── README.md          # This file
├── kdp_cli/
│   ├── __init__.py
│   ├── __main__.py
│   └── cli.py         # Main CLI module
├── tests/
│   └── test_cli.py    # pytest tests
└── requirements.txt   # Python dependencies
```