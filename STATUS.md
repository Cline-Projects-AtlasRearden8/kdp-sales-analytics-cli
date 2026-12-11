# KDP Sales Analytics CLI - STATUS

## What was built

A Python CLI tool that tracks KDP sales, royalties, and across-platform revenue trends. The tool:

- Loads and normalizes CSV reports from multiple retailers (Amazon KDP, Barnes & Noble, Kobo, Google Play)
- Automatically maps different retailer column names to a common schema
- Generates summary statistics (total units, revenue, royalty, transaction count, platforms, date range)
- Exports summaries to CSV or JSON format
- Generates visual graphs (monthly units line chart, revenue-by-platform bar chart) using matplotlib
- Supports optional OpenAI-powered sales forecasting via --forecast flag (requires OPENAI_API_KEY env var)
- Works offline for all core functionality - no API keys required for basic operation

## Project Structure

```kdp-sales-analytics-cli/
├── LICENSE              # MIT License (c) 2026 Asdale Dynamics, LLC
├── idea.md              # Project idea with VERDICT: BUILD
├── README.md            # Usage documentation
├── STATUS.md            # This file
├── requirements.txt     # Python dependencies (pandas, openai, matplotlib)
├── kdp_cli/
│   ├── __init__.py
│   ├── __main__.py
│   └── cli.py           # Main CLI module with all logic
├── tests/
│   └── test_cli.py      # 9 pytest tests, all passing
└── .git/
```

## How to run it

### Install dependencies

```bash
pip install --break-system-packages pandas openai matplotlib
```

### Basic usage - summarize KDP retailer CSV reports

Place retailer CSV reports in kdp_data directory (default)

```bash
kdp-sales-analytics
```

Or specify custom directories

```bash
kdp-sales-analytics --data-dir ./my_reports --output ./my_output
```

Output JSON format

```bash
kdp-sales-analytics --format json
```

### With OpenAI forecasting (optional)

```bash
export OPENAI_API_KEY=sk-...
kdp-sales-analytics --forecast
```

### Graphs are automatically generated as PNG files in the output directory

## Verification results

- All 9 pytest tests pass: `python3 -m pytest tests/ -v` ✅
- CLI end-to-end test: loading CSV data, generating summaries, exporting CSV/JSON, and generating graphs all work ✅
- MIT License verified with correct copyright line: `Copyright (c) 2026 Asdale Dynamics, LLC` ✅
- Asdale Dynamics, LLC credited in README ✅
- No required API keys for basic operation ✅
- Works offline for data loading, normalization, summarization, and export ✅

## Known gaps

- Graph generation requires matplotlib (`pip install matplotlib`)
- OpenAI forecasting requires `OPENAI_API_KEY` environment variable
- CSV column normalization currently maps unknown columns to themselves rather than raising errors
- No built-in way to load KDP data from Amazon API directly (requires manual CSV reports)
- The `retailer` column defaults to empty string for reports that dont include platform information
- Test data directory (kdp_data) and output directory contents are in the git repo; these should be added to .gitignore for production use
