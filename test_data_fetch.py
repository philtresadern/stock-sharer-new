"""
Test script to verify data fetching works in your deployment environment.
Run this to diagnose issues with Yahoo Finance data access.
"""
from data_fetcher import DataFetcher
from datetime import datetime, timedelta
import sys

def test_data_fetcher():
    """Test the data fetcher with common stocks."""

    print("=" * 70)
    print("PORTFOLIO SIMULATOR - DATA FETCHER TEST")
    print("=" * 70)
    print()

    fetcher = DataFetcher()

    # Test tickers
    test_cases = [
        ("US Stocks", ["AAPL", "MSFT", "GOOGL"]),
        ("UK Stocks", ["BARC.L", "HSBA.L", "BP.L"]),
        ("ETFs", ["SPY", "QQQ", "VTI"])
    ]

    end = datetime.now()
    start = (end - timedelta(days=365)).strftime("%Y-%m-%d")
    end = end.strftime("%Y-%m-%d")

    print(f"Test period: {start} to {end}")
    print()

    for category, tickers in test_cases:
        print(f"\nTesting {category}: {', '.join(tickers)}")
        print("-" * 70)

        try:
            data, failed = fetcher.fetch_data(tickers, start, end, '1wk')

            if failed:
                print(f"❌ Failed to fetch: {', '.join(failed)}")

            if not data.empty:
                print(f"✓ Successfully fetched data")
                print(f"  Date range: {data.index[0].date()} to {data.index[-1].date()}")
                print(f"  Number of weeks: {len(data)}")
                print(f"  Columns: {', '.join(data.columns)}")
                print(f"\n  Sample prices:")
                for col in data.columns:
                    if col not in failed:
                        print(f"    {col}: ${data[col].iloc[0]:.2f} → ${data[col].iloc[-1]:.2f}")
            else:
                print(f"❌ No data returned")

        except Exception as e:
            print(f"❌ Error: {str(e)}")

    print()
    print("=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print()
    print("If all tests failed, your deployment environment may be blocking")
    print("external API requests to Yahoo Finance. You may need to:")
    print("  1. Check firewall/proxy settings")
    print("  2. Whitelist query1.finance.yahoo.com and query2.finance.yahoo.com")
    print("  3. Use a different deployment platform")
    print()

if __name__ == "__main__":
    test_data_fetcher()
