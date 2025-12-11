"""
Data fetching module using Yahoo Finance API with caching support.
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
import os
import pickle
import requests
from io import StringIO


class DataFetcher:
    """Fetches stock data from Yahoo Finance with caching."""

    CACHE_DIR = ".cache"
    CACHE_DURATION_HOURS = 1

    def __init__(self):
        """Initialize the data fetcher and create cache directory."""
        if not os.path.exists(self.CACHE_DIR):
            os.makedirs(self.CACHE_DIR)

    def _get_cache_path(self, ticker: str) -> str:
        """Get the cache file path for a ticker."""
        return os.path.join(self.CACHE_DIR, f"{ticker}.pkl")

    def _is_cache_valid(self, cache_path: str) -> bool:
        """Check if cached data is still valid."""
        if not os.path.exists(cache_path):
            return False

        cache_time = datetime.fromtimestamp(os.path.getmtime(cache_path))
        age = datetime.now() - cache_time
        return age < timedelta(hours=self.CACHE_DURATION_HOURS)

    def _load_from_cache(self, ticker: str) -> Optional[pd.DataFrame]:
        """Load data from cache if valid."""
        cache_path = self._get_cache_path(ticker)

        if self._is_cache_valid(cache_path):
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                return None

        return None

    def _save_to_cache(self, ticker: str, data: pd.DataFrame):
        """Save data to cache."""
        cache_path = self._get_cache_path(ticker)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception:
            pass

    def _fetch_yahoo_data(
        self,
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        interval: str = '1wk'
    ) -> pd.DataFrame:
        """
        Fetch data from Yahoo Finance using direct API.

        Args:
            ticker: Ticker symbol
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            interval: Data interval ('1d', '1wk', '1mo')

        Returns:
            DataFrame with price data
        """
        # Convert dates to timestamps
        if start_date:
            period1 = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp())
        else:
            period1 = 0  # Epoch start for maximum history

        if end_date:
            period2 = int(datetime.strptime(end_date, "%Y-%m-%d").timestamp())
        else:
            period2 = int(datetime.now().timestamp())

        # Map interval format
        interval_map = {
            '1d': '1d',
            '1wk': '1wk',
            '1mo': '1mo'
        }
        yf_interval = interval_map.get(interval, '1wk')

        # Build URL
        url = (
            f"https://query1.finance.yahoo.com/v7/finance/download/{ticker}"
            f"?period1={period1}&period2={period2}&interval={yf_interval}"
            f"&events=history&includeAdjustedClose=true"
        )

        # Fetch data
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()

        # Parse CSV response
        df = pd.read_csv(StringIO(response.text), parse_dates=['Date'], index_col='Date')

        # Return only Close column
        if 'Close' in df.columns:
            return df[['Close']]
        else:
            raise ValueError("No Close price data available")

    def fetch_data(
        self,
        tickers: List[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        interval: str = '1wk'
    ) -> Tuple[pd.DataFrame, List[str]]:
        """
        Fetch historical price data for multiple tickers.

        Args:
            tickers: List of ticker symbols
            start_date: Start date in YYYY-MM-DD format (None for max history)
            end_date: End date in YYYY-MM-DD format (None for today)
            interval: Data interval ('1d', '1wk', '1mo')

        Returns:
            Tuple of (DataFrame with price data, list of failed tickers)
        """
        all_data = {}
        failed_tickers = []

        for ticker in tickers:
            # Try to load from cache first
            cached_data = self._load_from_cache(ticker)

            if cached_data is not None:
                # Filter cached data by date range if specified
                if start_date:
                    cached_data = cached_data[cached_data.index >= start_date]
                if end_date:
                    cached_data = cached_data[cached_data.index <= end_date]

                all_data[ticker] = cached_data
                continue

            # Fetch from Yahoo Finance
            try:
                data = self._fetch_yahoo_data(ticker, start_date, end_date, interval)

                if data.empty:
                    failed_tickers.append(ticker)
                    continue

                # Rename column to ticker
                data.columns = [ticker]

                # Save to cache
                self._save_to_cache(ticker, data)

                all_data[ticker] = data

            except Exception as e:
                failed_tickers.append(ticker)
                continue

        if not all_data:
            return pd.DataFrame(), failed_tickers

        # Combine all ticker data into a single DataFrame
        combined_df = pd.concat(all_data.values(), axis=1)
        combined_df.columns = all_data.keys()

        # Forward fill missing values (for non-trading days)
        combined_df = combined_df.ffill()

        # Drop any remaining NaN rows
        combined_df = combined_df.dropna()

        return combined_df, failed_tickers

    def validate_tickers(self, tickers: List[str]) -> Tuple[List[str], List[str]]:
        """
        Validate that tickers exist and have data.

        Args:
            tickers: List of ticker symbols to validate

        Returns:
            Tuple of (valid tickers, invalid tickers)
        """
        valid = []
        invalid = []

        for ticker in tickers:
            try:
                # Try to fetch a small amount of data
                end_date = datetime.now()
                start_date = (end_date - timedelta(days=7)).strftime("%Y-%m-%d")
                end_date = end_date.strftime("%Y-%m-%d")

                data = self._fetch_yahoo_data(ticker, start_date, end_date, '1d')

                if not data.empty:
                    valid.append(ticker)
                else:
                    invalid.append(ticker)
            except Exception:
                invalid.append(ticker)

        return valid, invalid
