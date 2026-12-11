"""Allow running as python -m kdp_sales_analytics_cli.kdp_cli or python -m kdp_cli."""

from kdp_cli.cli import main

if __name__ == "__main__":
    main()