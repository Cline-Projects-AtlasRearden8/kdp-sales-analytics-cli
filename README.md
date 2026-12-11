# KDP Sales Analytics CLI

Track KDP sales, royalties, and across-platform revenue trends from the command line.

## Overview

KDP Sales Analytics CLI helps independent authors who publish wide (Amazon KDP, Barnes & Noble Press, Kobo Writing Press, Google Play Books) track their sales data, generate summaries, and visualize revenue trends -- all from a single CLI command. No API keys are required for core functionality; optional OpenAI-powered forecasting is available as an add-on.

## Features
- **Cross-platform tracking**: Load and normalize CSV reports from multiple retailers (Amazon KDP, Barnes & Noble, Kobo, Google Play, and more)
- **Automatic column normalization**: Maps different retailer column names to a common schema
- **Summary statistics**: Total units, revenue, royalty, transaction count, platforms, date range
- **Graphs**: Monthly units line chart and revenue-by-platform bar chart (PNG), generated automatically
- **Configurable OpenAI forecasting**: Optional --forecast flag uses GPT-4o-mini for 30-day revenue forecasts
- **No required API keys**: Core functionality works completely offline without any API keys
- **MIT licensed**: Free for personal and commercial use (Copyright (c) 2026 Asdale Dynamics, LLC)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic operation -- summarize your KDP retailer CSV reports

Place your retailer CSV reports in the `kdp_data` directory (or override with --data-dir):

```bash
kdp-sales-analytics
```

Output CSV summary to `./output`:

```bash
kdp-sales-analytics --output ./output --format csv
```

Output JSON summary:

```bash
kdp-sales-analytics --output ./output --format json
```

### With OpenAI forecasting (optional)

Set your OpenAI API key and enable forecasting:

```bash
export OPENAI_API_KEY=sk-...
kdp-sales-analytics --forecast
```

### Graphs are automatically generated

Monthly units trend line chart and revenue-by-platform bar chart are saved as PNG files in the output directory.

### CLI argument reference

| Argument | Default | Description |
|---|---|---|
| --data-dir | ./kdp_data | Directory containing KDP retailer CSV reports |
| --output | ./output | Output directory for summaries and graphs |
| --format | csv | Output format: csv or json |
| --forecast | (off) | Enable OpenAI-powered sales forecasting |

### CSV report format

Each retailer CSV should have columns mapped by the built-in normalizer. Supported column name mappings include:

**Amazon KDP:**
- `ASIN`, `Title`, `Date`, `Units Sold`, `Sales`, `Royalty`, `Country`

**Barnes & Noble Press:**
- `Item Title`, `Report Date`, `Units`, `Revenue`, `Royalty Amount`, `Marketplace`

Column names are case-insensitive and alternative names are automatically mapped to the common schema.

## Project Structure

```
kdp-sales-analytics-cli/
├── LICENSE              # MIT License (c) 2026 Asdale Dynamics, LLC
├── idea.md              # Project idea and verdict
├── README.md            # This file
├── requirements.txt     # Python dependencies
├── kdp_cli/
│   ├── __init__.py
│   ├── __main__.py
│   └── cli.py           # Main CLI module with all logic
├── tests/
│   └── test_cli.py      # pytest tests
├── kdp_data/            # Place your retailer CSV reports here
└── output/              # Generated summaries and graphs
```

## License

This project is MIT licensed. See the LICENSE file for full terms.

Copyright (c) 2026 Asdale Dynamics, LLC

Author: Dylan Asdale, Asdale Dynamics, LLC (RN turned AI author, formed Oct 2026)
